#!/usr/bin/env node
// Detect the front-end stack of a project. Usage: node detect-stack.mjs [project dir] -> JSON.
// Every field is a best guess; null means unknown (ask the developer).
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';

const root = resolve(process.argv[2] ?? '.');
const has = (...parts) => existsSync(join(root, ...parts));
const read = (...parts) => {
  try { return readFileSync(join(root, ...parts), 'utf8'); } catch { return ''; }
};
const firstExisting = (paths) => paths.find((path) => has(path)) ?? null;

const LOCKFILES = [
  ['pnpm-lock.yaml', 'pnpm'],
  ['yarn.lock', 'yarn'],
  ['bun.lockb', 'bun'],
  ['bun.lock', 'bun'],
  ['package-lock.json', 'npm'],
];
// Ordered: the first matching dependency wins (meta-frameworks before their base library)
const FRAMEWORKS = [
  ['next', 'next', 3000, 'public'],
  ['@remix-run/react', 'remix', 5173, 'public'],
  ['@react-router/dev', 'react-router', 5173, 'public'],
  ['gatsby', 'gatsby', 8000, 'static'],
  ['astro', 'astro', 4321, 'public'],
  ['nuxt', 'nuxt', 3000, 'public'],
  ['@sveltejs/kit', 'sveltekit', 5173, 'static'],
  ['@angular/core', 'angular', 4200, 'public'],
  ['react-scripts', 'create-react-app', 3000, 'public'],
  ['vite', 'vite', 5173, 'public'],
];
const STYLING = [
  ['tailwindcss', 'tailwind'],
  ['styled-components', 'styled-components'],
  ['@emotion/react', 'emotion'],
  ['sass', 'sass'],
  ['@vanilla-extract/css', 'vanilla-extract'],
  ['unocss', 'unocss'],
];
const UI_LIBS = [
  ['@mui/material', 'mui'],
  ['@chakra-ui/react', 'chakra'],
  ['@mantine/core', 'mantine'],
  ['antd', 'antd'],
  ['@radix-ui/react-slot', 'radix'],
];
const PRETTIER_CONFIGS = ['.prettierrc', '.prettierrc.json', '.prettierrc.js', '.prettierrc.cjs', '.prettierrc.mjs',
  '.prettierrc.yaml', '.prettierrc.yml', 'prettier.config.js', 'prettier.config.cjs', 'prettier.config.mjs'];

function findFiles(dir, test, limit = 3, found = []) {
  let entries = [];
  try { entries = readdirSync(dir, { withFileTypes: true }); } catch { return found; }
  for (const entry of entries) {
    if (found.length >= limit) break;
    if (['node_modules', '.git', '.next', 'dist', 'build', '.figma-svg'].includes(entry.name)) continue;
    const path = join(dir, entry.name);
    if (entry.isDirectory()) findFiles(path, test, limit, found);
    else if (test(entry.name)) found.push(path.slice(root.length + 1));
  }
  return found;
}

const pkgText = read('package.json');
if (!pkgText) {
  console.log(JSON.stringify({ root, packageJson: false, note: 'pas de package.json : stack non JavaScript ou HTML statique, demander au développeur' }, null, 2));
  process.exit(0);
}
const pkg = JSON.parse(pkgText);
const deps = { ...pkg.dependencies, ...pkg.devDependencies };
const dep = (name) => deps[name] ?? null;
const scripts = pkg.scripts ?? {};

const packageManager = pkg.packageManager?.split('@')[0] ?? LOCKFILES.find(([file]) => has(file))?.[1] ?? 'npm';
const run = (script) => (packageManager === 'npm' ? `npm run ${script}` : `${packageManager} ${script}`);
const exec = (bin) => ({ npm: `npx ${bin}`, pnpm: `pnpm exec ${bin}`, yarn: `yarn ${bin}`, bun: `bunx ${bin}` })[packageManager];

const [, frameworkName, defaultPort, staticDir] = FRAMEWORKS.find(([name]) => dep(name)) ?? [null, null, null, null];
const ui = dep('react') ? 'react' : dep('vue') ? 'vue' : dep('svelte') ? 'svelte' : dep('solid-js') ? 'solid' : null;

let router = null;
if (frameworkName === 'next') {
  const appDir = firstExisting(['src/app', 'app']);
  const pagesDir = firstExisting(['src/pages', 'pages']);
  router = appDir && pagesDir ? `app (${appDir}) + pages (${pagesDir})` : appDir ? `app (${appDir})` : pagesDir ? `pages (${pagesDir})` : null;
} else if (dep('react-router-dom') || dep('react-router')) {
  router = 'react-router';
} else if (dep('@tanstack/react-router')) {
  router = '@tanstack/react-router';
} else if (dep('vue-router')) {
  router = 'vue-router';
}

const devScript = scripts.dev ?? scripts.start ?? scripts.serve ?? null;
const portFlag = devScript?.match(/(?:--port|-p)[ =](\d{2,5})/)?.[1];
const viteConfig = read(firstExisting(['vite.config.ts', 'vite.config.js', 'vite.config.mts', 'vite.config.mjs']) ?? '__none__');
const vitePort = viteConfig.match(/port\s*:\s*(\d{2,5})/)?.[1];
const port = Number(portFlag ?? vitePort ?? defaultPort) || null;

const tailwindVersion = dep('tailwindcss');
const tailwindConfig = firstExisting(['tailwind.config.ts', 'tailwind.config.js', 'tailwind.config.cjs', 'tailwind.config.mjs']);
const cssEntry = findFiles(root, (name) => /\.(css|scss)$/.test(name), 20)
  .find((file) => /@import\s+["']tailwindcss|@tailwind\s+base/.test(read(file))) ?? null;

const typecheck = Object.keys(scripts).find((name) => /^(typecheck|type-check|types|tsc|check-types)$/.test(name));

const result = {
  root,
  packageManager,
  monorepo: Boolean(pkg.workspaces) || has('pnpm-workspace.yaml') || has('turbo.json') || has('nx.json'),
  framework: frameworkName,
  frameworkVersion: frameworkName ? dep(FRAMEWORKS.find(([, name]) => name === frameworkName)[0]) : null,
  ui,
  typescript: has('tsconfig.json'),
  router,
  styling: STYLING.filter(([name]) => dep(name)).map(([, label]) => label)
    .concat(findFiles(root, (name) => /\.module\.(css|scss)$/.test(name), 1).length ? ['css-modules'] : []),
  tailwind: tailwindVersion ? { version: tailwindVersion, config: tailwindConfig, cssEntry } : null,
  uiLibraries: UI_LIBS.filter(([name]) => dep(name)).map(([, label]) => label).concat(has('components.json') ? ['shadcn'] : []),
  imageComponent: frameworkName === 'next' ? 'next/image' : frameworkName === 'astro' ? 'astro:assets' : dep('@nuxt/image') ? '@nuxt/image' : null,
  staticDir: staticDir && has(staticDir) ? staticDir : staticDir ? `${staticDir} (à créer)` : null,
  dev: devScript ? { command: run(scripts.dev ? 'dev' : scripts.start ? 'start' : 'serve'), port, url: port ? `http://localhost:${port}` : null } : null,
  checks: {
    lint: scripts.lint ? run('lint') : null,
    // With project references (files: [] + references), plain `tsc --noEmit` checks nothing
    typecheck: typecheck ? run(typecheck) : has('tsconfig.json')
      ? `${exec('tsc')} ${/"references"\s*:/.test(read('tsconfig.json')) ? '-b ' : ''}--noEmit`
      : null,
    // Without a config, prettier --write reformats everything with its defaults
    prettier: dep('prettier') || PRETTIER_CONFIGS.some((file) => has(file)) || pkg.prettier
      ? { config: PRETTIER_CONFIGS.find((file) => has(file)) ?? (pkg.prettier ? 'package.json' : null), command: `${exec('prettier')} --write <fichiers modifiés>` }
      : null,
  },
  // Never run by the skill: handed to the developer
  buildCommand: scripts.build ? run('build') : null,
  instructions: ['CLAUDE.md', 'AGENTS.md', '.claude/CLAUDE.md', 'CONTEXT.md'].filter((file) => has(file)),
};
console.log(JSON.stringify(result, null, 2));
