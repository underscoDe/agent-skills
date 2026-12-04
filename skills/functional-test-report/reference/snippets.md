# Snippets for `javascript_tool`

They all run in the app's page, with the user signed in. None of them returns the token: never change them so they do.

Values in angle brackets come from the project config:
- `<API_BASE>`: the API base URL;
- `<SCHEMA_URL>`: the OpenAPI schema URL;
- `<TOKEN_KEY>`: the token key in `localStorage`;
- `<AUTH_SCHEME>`: the `Authorization` header scheme, usually `Bearer`.

If the app authenticates with a cookie, remove the `Authorization` header and add `credentials: 'include'` to the `fetch` calls.

## discover

Finds candidates for a missing config, from a signed-in page that has loaded data. Returns names and URLs only: never the value of a storage key. Every result is to be confirmed by the user.

```js
const deadline = Date.now() + 38000;
// Unlike the network tab, resource timing also lists calls to an API on another domain.
const apiBases = [...new Set(performance.getEntriesByType('resource')
  .filter((e) => e.initiatorType === 'fetch' || e.initiatorType === 'xmlhttprequest')
  .map((e) => {
    const url = new URL(e.name);
    return url.origin + url.pathname.split('/').slice(0, 2).join('/');
  }))];
const looksLikeToken = (k) => /token|auth|jwt|session|bearer/i.test(k);
const tokenKeys = {
  localStorage: Object.keys(localStorage).filter(looksLikeToken),
  sessionStorage: Object.keys(sessionStorage).filter(looksLikeToken),
};
const suffixes = ['/schema/?format=json', '/schema/', '/openapi.json', '/swagger.json', '/v3/api-docs', '/docs/openapi.json'];
const roots = [...new Set(apiBases.flatMap((b) => [b, new URL(b).origin]))];
const schemaUrls = [];
let truncated = false;
for (const r of roots) for (const s of suffixes) {
  if (Date.now() > deadline) { truncated = true; break; }
  try {
    const res = await fetch(r + s, { signal: AbortSignal.timeout(4000) });
    const head = (await res.text()).slice(0, 2000);
    if (res.ok && /("(openapi|swagger)"\s*:|^\s*(openapi|swagger)\s*:)/m.test(head)) schemaUrls.push(r + s);
  } catch {}
}
({ apiBases, tokenKeys, schemaUrls, truncated, cookieAuthLikely: !tokenKeys.localStorage.length && !tokenKeys.sessionStorage.length });
```

If `apiBases` is empty, open a page that loads data and run it again. If `truncated` is `true`, rerun it on the remaining roots. The authorization scheme (`Bearer` in most cases) is confirmed in the front end's code or with the user.

## schema

Loads the OpenAPI schema and returns only the useful part. Adapt `needle` and `pick`.

```js
const res = await fetch('<SCHEMA_URL>');
const text = await res.text();
let schema;
try { schema = JSON.parse(text); } catch { schema = null; }
// The schema may be served as YAML: fall back to a text search.
const needle = '<schema or field name>';
if (!schema) {
  const i = text.indexOf(needle);
  ({ status: res.status, format: 'text', excerpt: i < 0 ? null : text.slice(i, i + 1500) });
} else {
  const pick = {
    paths: Object.keys(schema.paths).filter((p) => p.includes('<path fragment>')),
    component: schema.components?.schemas?.[needle],
  };
  ({ status: res.status, format: 'json', ...pick });
}
```

If the response is YAML, try adding `?format=json` to the URL (accepted by some backends, including Django REST Framework with drf-spectacular).

## api

Authenticated call. `path` is relative to `<API_BASE>` and must come from the schema or the config, never from a guess. The snippet returns the HTTP status and only the fields listed in `fields` (dot-separated paths).

On a `401`: the app's HTTP client often refreshes the token itself, but this snippet does not. Reload the page or navigate in the app so the token is renewed, then run it again.

```js
const path = '<endpoint>';
const method = 'GET'; // Any other method requires the user's explicit approval first.
const body = undefined;
const fields = ['<field>', '<object.field>'];

const token = localStorage.getItem('<TOKEN_KEY>');
const res = await fetch(`<API_BASE>${path}`, {
  method,
  headers: {
    Authorization: `<AUTH_SCHEME> ${token}`,
    ...(body ? { 'Content-Type': 'application/json' } : {}),
  },
  body: body ? JSON.stringify(body) : undefined,
});
const text = await res.text();
let data;
try { data = JSON.parse(text); } catch { data = text.slice(0, 500); }
const get = (obj, p) => p.split('.').reduce((o, k) => (o == null ? o : o[k]), obj);
const out = typeof data === 'object' && data !== null && fields.length
  ? Object.fromEntries(fields.map((f) => [f, get(data, f)]))
  : data;
({ status: res.status, data: out });
```

For a list, set `fields` to `[]`, then reduce the result before returning it (for example `data.results.map(({ id, name, status }) => ({ id, name, status }))`), so no needless data comes back.

## wait-dom

Waits for an expected text to appear in the page (end of skeletons), for up to 15 s.

```js
const text = '<expected text, for example a label that only shows once the data is loaded>';
const timeoutMs = 15000;
const start = Date.now();
const isPresent = () => document.body.innerText.includes(text);
while (!isPresent() && Date.now() - start < timeoutMs) {
  await new Promise((resolve) => setTimeout(resolve, 300));
}
({ found: isPresent(), waitedMs: Date.now() - start });
```

## wait-status

Polls a field until it has the expected value, in under 40 s per call, because `javascript_tool` stops after 45 s. If `done` is `false`, run the snippet again.

```js
const path = '<resource endpoint>';
const field = '<status field>';
const expected = ['<expected value>'];
const attempts = 7;
const delayMs = 5000;

const token = localStorage.getItem('<TOKEN_KEY>');
const seen = [];
for (let i = 0; i < attempts; i++) {
  const res = await fetch(`<API_BASE>${path}`, {
    headers: { Authorization: `<AUTH_SCHEME> ${token}` },
  });
  const value = res.ok ? (await res.json())[field] : `HTTP ${res.status}`;
  seen.push(value);
  if (expected.includes(value)) break;
  await new Promise((resolve) => setTimeout(resolve, delayMs));
}
({ done: expected.includes(seen.at(-1)), last: seen.at(-1), attempts: seen.length });
```

## blob-intercept

Run it just before clicking a link that opens a `blob:` URL. The snippet intercepts `window.open` and clicks on `a[href^="blob:"]` so no window opens, and keeps only the start of the URL. After the click, read `window.__openCalls`, then reload the page to restore `window.open`.

```js
window.__openCalls = [];
window.open = (url, target) => {
  window.__openCalls.push({ via: 'window.open', url: String(url).slice(0, 12), target: target ?? null });
  return null;
};
document.addEventListener('click', (event) => {
  const link = event.target.closest?.('a[href^="blob:"]');
  if (!link) return;
  event.preventDefault();
  window.__openCalls.push({ via: 'link', url: link.href.slice(0, 12), target: link.target || null, download: link.download || null });
}, { capture: true });
({ ok: true });
```

After the click:

```js
window.__openCalls;
```

The expected result is a call whose `url` starts with `blob:`. If the list is empty, the file opens through another mechanism: note it, without concluding there is a defect.

## cursor-overlay

For videos only. The built-in browser's clicks are events sent to the page, and a screen recorder only films the real system pointer. So this snippet draws a fake pointer that follows mouse events, a ring on each click, a step caption (`window.__caption(text)`, with `''` to hide it) and a temporary outline (`window.__flash(element)`). `window.__overlay(false)` hides all of it, for example before a still screenshot, and `window.__overlay(true)` shows it again.

Inject it just before each recorded flow, then after each navigation or reload, because the overlay lives in the page. Nothing is changed in the repository.

```js
if (!window.__cursorOverlay) {
  window.__cursorOverlay = true;
  const style = document.createElement('style');
  style.id = '__overlay-style';
  style.textContent = `
    #__cursor { position: fixed; z-index: 2147483647; pointer-events: none; width: 20px; height: 20px; margin: -2px 0 0 -2px;
      background: no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M2 2l6 16 2-7 7-2z' fill='%23111' stroke='%23fff' stroke-width='1.5'/%3E%3C/svg%3E"); transition: left .15s, top .15s; }
    .__ripple { position: fixed; z-index: 2147483646; pointer-events: none; width: 36px; height: 36px; margin: -18px 0 0 -18px;
      border: 3px solid #e11d48; border-radius: 50%; animation: __ripple .6s ease-out forwards; }
    @keyframes __ripple { from { transform: scale(.3); opacity: 1 } to { transform: scale(1.6); opacity: 0 } }
    .__flash { outline: 3px solid #e11d48 !important; outline-offset: 2px; transition: outline-color .8s; }
    #__caption { position: fixed; z-index: 2147483647; pointer-events: none; left: 50%; bottom: 72px; transform: translateX(-50%);
      background: rgba(17,17,17,.85); color: #fff; font: 600 15px/1.4 system-ui; padding: 8px 14px; border-radius: 8px; max-width: 80vw; }
    html.__overlay-off #__cursor, html.__overlay-off .__ripple, html.__overlay-off #__caption { display: none !important; }`;
  document.head.appendChild(style);
  const cursor = Object.assign(document.createElement('div'), { id: '__cursor' });
  document.body.appendChild(cursor);
  const move = (e) => { cursor.style.left = `${e.clientX}px`; cursor.style.top = `${e.clientY}px`; };
  document.addEventListener('mousemove', move, true);
  document.addEventListener('mousedown', (e) => {
    move(e);
    const ripple = Object.assign(document.createElement('div'), { className: '__ripple' });
    ripple.style.left = `${e.clientX}px`;
    ripple.style.top = `${e.clientY}px`;
    document.body.appendChild(ripple);
    setTimeout(() => ripple.remove(), 700);
  }, true);
  window.__flash = (el) => {
    if (!el) return;
    el.scrollIntoView({ block: 'center' });
    el.classList.add('__flash');
    setTimeout(() => el.classList.remove('__flash'), 1200);
  };
  window.__caption = (text) => {
    let box = document.getElementById('__caption');
    if (!box) {
      box = Object.assign(document.createElement('div'), { id: '__caption' });
      document.body.appendChild(box);
    }
    box.textContent = text;
    box.hidden = !text;
  };
  window.__overlay = (visible) => document.documentElement.classList.toggle('__overlay-off', !visible);
}
({ ok: true });
```

Checked in real conditions with the GNOME recorder: the built-in browser sends `mousemove` events before clicks, so the pointer moves; the ring, the `__flash` outline and the `__caption` banner show in the video; the `__overlay(false)`, screenshot, `__overlay(true)` sequence works. If the caption (`bottom: 72px`) hides a footer of the app, adjust `bottom`.

## upload

Puts a generated file into an `input[type=file]`. `selector` must target the input. `rowSelector` (DOM landmarks from the config, optional) is the element to outline during a video. Type `pdf` (a valid one-page minimal PDF) or `txt`.

```js
const selector = '<input selector>';
const rowSelector = '<row selector, or empty string>';
const fileName = '<realistic-file-name>.pdf';
const kind = 'pdf';

function buildPdf() {
  const objects = [
    '<< /Type /Catalog /Pages 2 0 R >>',
    '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>',
  ];
  let out = '%PDF-1.4\n';
  const offsets = [];
  objects.forEach((o, i) => {
    offsets.push(out.length);
    out += `${i + 1} 0 obj\n${o}\nendobj\n`;
  });
  const xref = out.length;
  out += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
  offsets.forEach((off) => { out += `${String(off).padStart(10, '0')} 00000 n \n`; });
  out += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
  return out;
}

const input = document.querySelector(selector);
if (!input) {
  ({ ok: false, reason: 'input not found' });
} else {
  const file = kind === 'pdf'
    ? new File([buildPdf()], fileName, { type: 'application/pdf' })
    : new File(['<realistic text content>\n'], fileName, { type: 'text/plain' });
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  input.dispatchEvent(new Event('change', { bubbles: true }));
  // No mouse event is produced here: outline the row so the upload is visible on video.
  window.__flash?.((rowSelector && input.closest(rowSelector)) || input.parentElement);
  ({ ok: true, name: file.name, size: file.size });
}
```
