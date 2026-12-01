# Pièges connus

## Communs à toutes les stacks

- **SVG très lourd** (les exports Figma dépassent souvent 100 Mo à cause du base64) : ne le
  lis jamais en entier. Extrais d'abord les images, puis travaille sur `mockup-light.svg`.
- **Textes vectorisés** : si le SVG n'a aucun `<text>`, les textes sont des contours. Lis-les
  sur le rendu PNG, découpé en tranches.
- **Polices absentes** : la page codée ne peut pas correspondre à la maquette. Vérifie que
  la police est chargée (onglet réseau ou `document.fonts`) avant de chercher un écart ailleurs.
- **Hauteur de ligne** : Figma met souvent `line-height` en px ou en %. Un écart de hauteur de
  bande proportionnel au nombre de lignes vient presque toujours de là.
- **Héros en `100vh`** : la capture se fait avec une fenêtre de 900 px de haut. Si le héros de
  la maquette ne fait pas 900 px, ne le code pas en `100vh` sans l'avoir validé.
- **En-tête sticky ou fixe** : dans la capture pleine page, il n'apparaît qu'en haut. C'est voulu.
- **Animations d'apparition** : `cdp.mjs` les neutralise et fait défiler la page pour
  déclencher le lazy-loading. Si un bloc reste invisible, il dépend sans doute d'un
  IntersectionObserver déclenché autrement : relance avec `ANIM=1 SETTLE=2000`.
- **Prettier sans configuration** : `prettier --write` reformate tout le dépôt avec ses valeurs
  par défaut. Ne le lance que si `detect-stack` trouve une configuration, et seulement sur les
  fichiers modifiés.
- **Plusieurs sessions en parallèle** : possible (une page par session), mais jamais deux
  sessions sur les mêmes fichiers.
- **Images recadrées ou tournées par Figma** : la boîte d'un `<rect>` ne dit pas tout. La
  matrice du `<pattern>` recadre l'image, et un `transform="rotate(...)"` sur le rect la fait
  tourner autour de son coin haut-gauche. `extract_images.py` signale les deux (« recadrée »,
  « tournée ») ; `crop_visible.py` produit les pixels visibles. Un pouce, un ingrédient ou une
  décoration peuvent être tournés de 15 à 30° sans que ça saute aux yeux sur une planche réduite.
- **Interlettrage des titres** : Figma applique souvent un letter-spacing négatif (−2 à −4 %)
  aux titres, cartes comprises. S'il manque, les titres sont plus larges et leurs retours à la
  ligne changent, alors que l'écart de hauteur reste nul.
- **Sauts de ligne explicites** : quand une ligne de titre est plus large que celle qui la
  précède alors que le premier mot suivant y aurait tenu, la maquette contient un saut de ligne
  voulu. Mets-le dans les données (`\n` + `white-space: pre-line` à partir du breakpoint bureau).
- **Image dans un conteneur flex** : un `<img>` en `flex: 1` garde sa largeur intrinsèque
  comme largeur minimale et peut déborder, ce qui la zoome en `object-cover`. Ajoute `min-width: 0`.
- **Visuel publicitaire ou illustration complexe** : le reconstruire en HTML coûte cher pour un
  rendu moins fidèle. `render_region.py` le rend en 2× comme une seule image ; mets le texte
  qu'il contient dans le `alt`.
- **Troisième police discrète** : un copyright ou une mention peut utiliser une police qui
  n'apparaît nulle part ailleurs. Compare en zoomant ; ne l'ajoute pas sans accord, signale-la.
- **Tailles et interlettrages propres à un bloc** : un même projet mélange souvent des titres à
  interlettrage négatif et des titres à interlettrage normal, ou un paragraphe en 16 px serré
  à côté d'un autre en 16 px normal. Si les retours à la ligne diffèrent alors que les
  hauteurs collent, zoome (`--zoom`) et compare la largeur d'une même ligne.
- **Incohérences de la maquette** : un espacement isolé (une rangée 4 px plus courte que les
  autres), un espace en trop après un numéro… Normalise-les et liste-les dans le rapport.
- **Grille en colonnes fixes** : `grid-cols-[840px_400px]` colle à la maquette à 1440 px mais
  déborde dès que le conteneur est plus étroit, et un `overflow-x: clip` parent le masque.
  `responsive.sh` le signale en « À VÉRIFIER » ; utilise `minmax(0,1fr)` pour la colonne souple.

## Tailwind CSS

- **`[&+&]:mt-…`** ne fonctionne que si l'élément précédent porte **exactement** la même classe
  arbitraire : le `&` est remplacé par le sélecteur de la classe utilitaire, pas par celui du
  composant. Préfère `space-y-*` ou `gap-*` sur le parent, ou `[&:not(:first-child)]:mt-*`.
- **Tailwind 4** : pas de `tailwind.config.*` en général. Les tokens sont déclarés dans le CSS
  (`@theme { … }`) du fichier d'entrée indiqué par `detect-stack` (`tailwind.cssEntry`).
- **Tailwind 3** : tokens dans `tailwind.config.*` (`theme.extend`).
- **Valeurs arbitraires** (`mt-[37px]`) : acceptables pour coller à la maquette, mais si une
  valeur revient souvent, propose un token.

## Next.js

- **Ne lance pas `next build` pendant que `next dev` tourne** : les deux écrivent dans `.next`,
  et le serveur de dev répond ensuite par des erreurs 500. Vérifie avec `tsc --noEmit` et le lint.
- **`next/image`** exige `width`/`height`, ou `fill` dans un parent positionné, avec `sizes`.
  Les images servies depuis `public/` se référencent par `/images/...`.
- **App Router** : composants serveur par défaut. Ajoute `'use client'` seulement pour
  l'interactivité.
- **Polices** : `next/font` charge sans dépendance supplémentaire. C'est préférable à un `<link>`
  Google Fonts.

## Vite / Create React App

- Les fichiers de `public/` se référencent par un chemin absolu (`/images/...`), sans import.
  Les images importées depuis `src/` passent par le bundler (hash dans le nom).
- Le port vient du script `dev` (`--port`) ou de `vite.config` (`server.port`), sinon 5173.

## Autres frameworks

- **Astro** : `public/` pour les fichiers servis tels quels, `src/assets/` + `<Image />` pour
  les images optimisées.
- **SvelteKit** et **Gatsby** : dossier statique `static/`.
- **Angular** : les assets sont déclarés dans `angular.json`. Vérifie le dossier configuré avant
  de copier les images.
- **Nuxt** : `public/` ; `@nuxt/image` si le projet l'utilise.
