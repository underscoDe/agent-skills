#!/usr/bin/env node
// Full-page capture with headless Chrome over the DevTools protocol (Node >= 22, no dependency).
//
// Usage: W=1440 H=900 node cdp.mjs <url|file> <out.png> [eval.js]   (eval.js result printed as JSON)
//        node cdp.mjs --which                                       (Chrome executable used)
// Env: CHROME (executable), TIMEOUT (load, ms, default 180000), SETTLE (ms, default 500),
//      ANIM=1 to keep CSS animations (disabled by default for deterministic captures).
import { spawn, execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const MAX_CHUNK_HEIGHT = 8000; // Chrome corrupts single captures taller than ~16k px
const MAC_CANDIDATES = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
];
const PATH_CANDIDATES = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'];
const KILL_ANIMATIONS_CSS = `*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}`;

function findChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const bundled = MAC_CANDIDATES.find((path) => existsSync(path));
  if (bundled) return bundled;
  for (const name of PATH_CANDIDATES) {
    try {
      return execFileSync('which', [name], { encoding: 'utf8' }).trim();
    } catch {
      // next candidate
    }
  }
  return null;
}

function toUrl(target) {
  if (/^[a-z]+:\/\//i.test(target)) return target;
  return pathToFileURL(resolve(target)).href;
}

const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

if (process.argv[2] === '--which') {
  const chrome = findChrome();
  if (!chrome) {
    console.error('Chrome introuvable : installez Chrome/Chromium ou définissez CHROME=/chemin/vers/chrome');
    process.exit(1);
  }
  console.log(chrome);
  process.exit(0);
}

const [target, out, evalFile] = process.argv.slice(2);
if (!target || !out) {
  console.error('Usage : W=1440 H=900 node cdp.mjs <url|fichier> <sortie.png> [eval.js]');
  process.exit(2);
}
const chromePath = findChrome();
if (!chromePath) {
  console.error('Chrome introuvable : installez Chrome/Chromium ou définissez CHROME=/chemin/vers/chrome');
  process.exit(1);
}

const W = Number(process.env.W || 1440);
const H = Number(process.env.H || 900);
const TIMEOUT = Number(process.env.TIMEOUT || 180000);
const SETTLE = Number(process.env.SETTLE || 500);
const url = toUrl(target);
const profile = mkdtempSync(join(tmpdir(), 'cdp-'));

const chrome = spawn(
  chromePath,
  [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    '--no-first-run',
    '--no-default-browser-check',
    '--allow-file-access-from-files',
    '--remote-debugging-port=0', // Chrome picks a free port and writes it to DevToolsActivePort
    `--user-data-dir=${profile}`,
    'about:blank',
  ],
  { stdio: 'ignore' },
);

let ws;
const chromeExited = new Promise((done) => chrome.once('exit', done));
// Chrome writes to its profile until it exits: wait for it, and never fail on cleanup.
const cleanup = async () => {
  try { ws?.close(); } catch { /* already closed */ }
  chrome.kill();
  await Promise.race([chromeExited, sleep(5000)]);
  try { rmSync(profile, { recursive: true, force: true, maxRetries: 3 }); } catch { /* temp dir, harmless */ }
};

// Do not leave a headless Chrome behind on Ctrl+C
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => cleanup().finally(() => process.exit(130)));
}

try {
  let port;
  for (let i = 0; i < 100 && !port; i++) {
    try { port = readFileSync(join(profile, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch { await sleep(100); }
  }
  if (!port) throw new Error('Chrome ne répond pas (DevToolsActivePort absent)');

  const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  const pageTarget = targets.find((t) => t.type === 'page');
  if (!pageTarget) throw new Error('aucun onglet Chrome disponible');
  ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
  await new Promise((done, fail) => { ws.onopen = done; ws.onerror = fail; });

  let lastId = 0;
  const pending = new Map();
  const listeners = new Map();
  ws.onmessage = (message) => {
    const data = JSON.parse(message.data);
    if (data.id && pending.has(data.id)) {
      const { done, fail } = pending.get(data.id);
      pending.delete(data.id);
      if (data.error) fail(new Error(`${data.error.message} ${data.error.data ?? ''}`));
      else done(data.result);
    } else if (data.method && listeners.has(data.method)) {
      listeners.get(data.method)(data.params);
    }
  };
  const send = (method, params = {}) =>
    new Promise((done, fail) => {
      const id = ++lastId;
      pending.set(id, { done, fail });
      ws.send(JSON.stringify({ id, method, params }));
    });
  const once = (method, ms) =>
    new Promise((done, fail) => {
      const timer = setTimeout(() => fail(new Error(`${method} non reçu après ${ms} ms`)), ms);
      listeners.set(method, (params) => { clearTimeout(timer); listeners.delete(method); done(params); });
    });
  const evaluate = async (expression) => {
    const { result, exceptionDetails } = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (exceptionDetails) throw new Error(`Erreur JS : ${exceptionDetails.exception?.description ?? exceptionDetails.text}`);
    return result.value;
  };

  await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: W < 768 });
  const loaded = once('Page.loadEventFired', TIMEOUT);
  const { errorText } = await send('Page.navigate', { url });
  if (errorText) throw new Error(`Navigation impossible vers ${url} : ${errorText}`);
  await loaded;

  const isHtml = await evaluate('document.documentElement instanceof HTMLElement');
  if (isHtml && process.env.ANIM !== '1') {
    await evaluate(`(() => { const s = document.createElement('style'); s.textContent = ${JSON.stringify(KILL_ANIMATIONS_CSS)}; document.head.append(s); })()`);
  }
  if (isHtml) {
    // Scroll once so lazy images and scroll-triggered reveals load
    await evaluate(`(async () => {
      const wait = (ms) => new Promise((r) => setTimeout(r, ms));
      for (let y = 0; y < document.documentElement.scrollHeight; y += ${H}) { window.scrollTo(0, y); await wait(80); }
      window.scrollTo(0, 0); await wait(80);
      await Promise.all([...document.images].map((img) => img.complete ? null : new Promise((r) => { img.onload = img.onerror = r; setTimeout(r, 10000); })));
    })()`);
  }
  await evaluate('document.fonts ? document.fonts.ready.then(() => true) : true');
  await sleep(SETTLE);

  if (evalFile) console.log(JSON.stringify(await evaluate(readFileSync(evalFile, 'utf8'))));

  const { cssContentSize } = await send('Page.getLayoutMetrics');
  // An SVG document reports at least the viewport height: use the <svg> box instead
  const svgBox = isHtml ? null : await evaluate('(() => { const r = document.documentElement.getBoundingClientRect(); return { w: r.width, h: r.height }; })()');
  if (svgBox && Math.round(svgBox.w) !== W) {
    console.error(`attention : le SVG fait ${Math.round(svgBox.w)} px de large, la fenêtre ${W} px (relancez avec W=${Math.round(svgBox.w)})`);
  }
  const height = Math.ceil(svgBox ? svgBox.h : cssContentSize.height);
  const chunks = [];
  for (let y = 0; y < height; y += MAX_CHUNK_HEIGHT) {
    const { data } = await send('Page.captureScreenshot', {
      format: 'png',
      captureBeyondViewport: true,
      clip: { x: 0, y, width: W, height: Math.min(MAX_CHUNK_HEIGHT, height - y), scale: 1 },
    });
    chunks.push(Buffer.from(data, 'base64'));
  }
  if (chunks.length === 1) {
    writeFileSync(out, chunks[0]);
  } else {
    const parts = chunks.map((chunk, index) => {
      const part = join(profile, `part-${index}.png`);
      writeFileSync(part, chunk);
      return part;
    });
    execFileSync('magick', [...parts, '-append', out]);
  }
  if (isHtml && Math.round(cssContentSize.width) > W) {
    console.error(`attention : contenu plus large que la fenêtre (${Math.round(cssContentSize.width)} px > ${W} px)`);
  }
  console.error(`${out} : ${W}×${height}`);
  await cleanup();
} catch (error) {
  console.error(`cdp.mjs : ${error.message}`);
  await cleanup();
  process.exit(1);
}
