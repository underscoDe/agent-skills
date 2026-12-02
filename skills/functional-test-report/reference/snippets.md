# Snippets pour `javascript_tool`

Tous s'exécutent dans la page de l'application, avec l'utilisateur connecté. Aucun ne renvoie le jeton : ne jamais les modifier pour qu'ils le fassent.

Les valeurs entre chevrons viennent de la config du projet :
- `<API_BASE>` : URL de base de l'API ;
- `<SCHEMA_URL>` : URL du schéma OpenAPI ;
- `<TOKEN_KEY>` : clé du jeton dans le `localStorage` ;
- `<AUTH_SCHEME>` : schéma de l'en-tête `Authorization`, en général `Bearer`.

Si l'application s'authentifie par cookie, retirer l'en-tête `Authorization` et ajouter `credentials: 'include'` aux `fetch`.

## schema

Charge le schéma OpenAPI et ne renvoie que la partie utile. Adapter `needle` et `pick`.

```js
const res = await fetch('<SCHEMA_URL>');
const text = await res.text();
let schema;
try { schema = JSON.parse(text); } catch { schema = null; }
// The schema may be served as YAML: fall back to a text search.
const needle = '<nom d’un schéma ou d’un champ>';
if (!schema) {
  const i = text.indexOf(needle);
  ({ status: res.status, format: 'text', excerpt: i < 0 ? null : text.slice(i, i + 1500) });
} else {
  const pick = {
    paths: Object.keys(schema.paths).filter((p) => p.includes('<fragment de chemin>')),
    component: schema.components?.schemas?.[needle],
  };
  ({ status: res.status, format: 'json', ...pick });
}
```

Si la réponse est du YAML, essayer d'ajouter `?format=json` à l'URL (accepté par certains backends, dont Django REST Framework avec drf-spectacular).

## api

Appel authentifié. `path` est relatif à `<API_BASE>` et doit venir du schéma ou de la config, jamais d'une supposition. Le snippet renvoie le statut HTTP et uniquement les champs listés dans `fields` (chemins séparés par des points).

En cas de `401` : le client HTTP de l'application rafraîchit souvent le jeton lui-même, mais pas ce snippet. Recharger la page ou naviguer dans l'application pour que le jeton soit renouvelé, puis relancer.

```js
const path = '<endpoint>';
const method = 'GET'; // Any other method requires the user's explicit approval first.
const body = undefined;
const fields = ['<champ>', '<objet.champ>'];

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

Pour une liste, mettre `fields` à `[]`, puis réduire le résultat avant de le renvoyer (par exemple `data.results.map(({ id, name, status }) => ({ id, name, status }))`), pour ne pas ramener de données inutiles.

## wait-dom

Attend qu'un texte attendu apparaisse dans la page (fin des squelettes), dans la limite de 15 s.

```js
const text = '<texte attendu, par exemple un libellé qui n’apparaît qu’une fois les données chargées>';
const timeoutMs = 15000;
const start = Date.now();
const isPresent = () => document.body.innerText.includes(text);
while (!isPresent() && Date.now() - start < timeoutMs) {
  await new Promise((resolve) => setTimeout(resolve, 300));
}
({ found: isPresent(), waitedMs: Date.now() - start });
```

## wait-status

Interroge un champ jusqu'à la valeur attendue, en moins de 40 s par appel, car `javascript_tool` s'arrête à 45 s. Si `done` vaut `false`, relancer le snippet.

```js
const path = '<endpoint de la ressource>';
const field = '<champ de statut>';
const expected = ['<valeur attendue>'];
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

À lancer juste avant de cliquer sur un lien qui ouvre une URL `blob:`. Le snippet intercepte `window.open` et les clics sur `a[href^="blob:"]` pour qu'aucune fenêtre ne s'ouvre, et ne garde que le début de l'URL. Après le clic, lire `window.__openCalls`, puis recharger la page pour rétablir `window.open`.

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

Après le clic :

```js
window.__openCalls;
```

Le résultat attendu est un appel dont `url` commence par `blob:`. Si la liste est vide, l'ouverture passe par un autre mécanisme : le noter, sans conclure à une anomalie.

## cursor-overlay

Pour les vidéos seulement. Les clics du navigateur intégré sont des événements envoyés à la page, et un enregistreur d'écran ne filme que le vrai pointeur du système. Ce snippet dessine donc un faux pointeur qui suit les événements de souris, un cercle à chaque clic, un bandeau d'étape (`window.__caption(texte)`, avec `''` pour le masquer) et un contour temporaire (`window.__flash(element)`). `window.__overlay(false)` masque tout le dispositif, par exemple avant une capture fixe, et `window.__overlay(true)` le réaffiche.

À injecter juste avant chaque parcours filmé, puis après chaque navigation ou rechargement, car l'overlay vit dans la page. Rien n'est modifié dans le dépôt.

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

Vérifié en conditions réelles avec l'enregistreur GNOME : le navigateur intégré envoie des `mousemove` avant les clics, donc le pointeur se déplace ; le cercle, le contour `__flash` et le bandeau `__caption` sont visibles dans la vidéo ; l'enchaînement `__overlay(false)`, capture, `__overlay(true)` fonctionne. Si le bandeau (`bottom: 72px`) masque un pied de page de l'application, ajuster `bottom`.

## upload

Place un fichier généré dans un `input[type=file]`. `selector` doit cibler l'input visé. `rowSelector` (repères DOM de la config, facultatif) désigne l'élément à entourer pendant une vidéo. Type `pdf` (PDF minimal valide d'une page) ou `txt`.

```js
const selector = '<sélecteur de l’input>';
const rowSelector = '<sélecteur de la ligne, ou chaîne vide>';
const fileName = '<nom-de-fichier-realiste>.pdf';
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
    : new File(['<contenu texte réaliste>\n'], fileName, { type: 'text/plain' });
  const dt = new DataTransfer();
  dt.items.add(file);
  input.files = dt.files;
  input.dispatchEvent(new Event('change', { bubbles: true }));
  // No mouse event is produced here: outline the row so the upload is visible on video.
  window.__flash?.((rowSelector && input.closest(rowSelector)) || input.parentElement);
  ({ ok: true, name: file.name, size: file.size });
}
```
