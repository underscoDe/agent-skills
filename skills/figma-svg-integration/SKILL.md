---
name: figma-svg-integration
description: Intègre une page de maquette Figma exportée en SVG dans le projet front courant, quelle que soit sa stack (React, Next.js, Vite, Vue, Astro, Angular, etc.), à 1–2 px près. Rend le SVG avec Chrome headless, extrait les images base64 en WebP, mesure les espacements par bandes, compare la page codée à la maquette et vérifie le responsive. À utiliser quand l'utilisateur fournit un fichier .svg exporté de Figma (souvent avec @chemin/page.svg) en demandant d'intégrer, reproduire, coder ou comparer une page ou une maquette, ou quand il invoque /figma-svg-integration.
argument-hint: "@maquette.svg [route] [largeur]"
---

# Intégration d'une maquette Figma exportée en SVG

Les scripts sont dans le dossier `scripts/` de ce skill. Le dossier de base du skill est
indiqué au chargement ; on le note `$SKILL` ci-dessous et on utilise toujours son chemin absolu.
Les scripts sont testés (`bash $SKILL/scripts/selftest.sh`) : **exécute-les, ne les réécris pas**.
Si l'un d'eux échoue, montre l'erreur au développeur au lieu de le contourner.

Arguments attendus : le SVG (obligatoire), la route de la page à comparer (par exemple `/`
ou `/recettes`), la largeur de la maquette (sinon l'attribut `width` du SVG, souvent 1440).

## Règles d'équipe (non négociables)

- **Jamais de commit ni de push.** Le développeur relit le diff et commite lui-même.
- **Jamais de build** (`next build`, `vite build`, `pnpm build`…) : il écrase souvent le
  dossier du serveur de dev. Donne la commande au développeur s'il faut vérifier un build.
- **Pas de nouvelle dépendance** (routeur, police, librairie d'icônes, carrousel…) sans accord explicite.
- **Prettier seulement s'il a une configuration**, et seulement sur les fichiers modifiés.
- **Coquilles évidentes de la maquette corrigées et listées** (apostrophes, accords,
  espaces). Une tournure maladroite n'est pas une coquille : ne réécris pas le texte.
- **Médias ou liens non livrés** : placeholder de la bonne taille + `TODO` explicite, listés à la fin.
- Les instructions du projet (`CLAUDE.md`, `AGENTS.md`) priment sur ce skill pour tout ce qui
  touche au code : conventions, dossiers, nommage, langue des commentaires.

## Aller vite

- **Regroupe les appels** : une seule commande shell pour la phase 0, toutes les tranches de la
  maquette lues dans le même message, tous les fichiers du projet utiles lus d'un coup.
- **Ne bloque pas sur la question** : lance `prepare.sh` en arrière-plan, puis pose la question
  groupée de la phase 0 pendant qu'il tourne.
- **Ne calcule pas les marges au pixel avant de coder.** Pose des valeurs plausibles tirées des
  bandes, puis laisse `check.sh` dire où corriger : trois à cinq boucles suffisent en général.
- **Réutilise avant de créer** : en-tête, pied de page, sections et cartes déjà intégrées dans
  le projet se retrouvent souvent d'une page à l'autre (même rendu = même composant).
- **Utilise les options des scripts** (`--region`, `--zoom`, `--brief`) plutôt que des
  commandes `magick` écrites à la main.

## Phase 0 — Vérifier l'environnement et comprendre le projet

1. En une commande : `bash $SKILL/scripts/check-env.sh <url du dev> ; node $SKILL/scripts/detect-stack.mjs <racine> ; git status --short | head`
   - `check-env.sh` : Chrome, Node ≥ 22, Python 3, ImageMagick 7, et le serveur de dev si
     l'URL est donnée. Outil manquant : **arrête-toi** et dis quoi installer. Serveur absent :
     demande au développeur de le lancer (commande donnée par `detect-stack`) et continue.
   - `detect-stack.mjs` : framework, routeur, styles (Tailwind 3 ou 4, CSS modules…), dossier
     statique, port, commandes de lint / typecheck / prettier, fichiers d'instructions.
2. Dossier de travail `D` = `<racine>/.figma-svg/<slug-de-la-page>/`. Ajoute `.figma-svg/` à
   `.git/info/exclude` (exclusion locale, rien à commiter) s'il n'est pas déjà ignoré.
3. Lance la phase 1 **en arrière-plan** : `bash $SKILL/scripts/prepare.sh <maquette.svg> $D`.
4. Pendant ce temps, lis les fichiers d'instructions listés, puis repère dans le code :
   - où vit le contenu (données séparées, CMS, i18n, ou textes dans les composants) ;
   - les composants réutilisables (header, footer, sections, cartes, boutons, conteneur) ;
   - les tokens existants (thème Tailwind, `@theme`, variables CSS) et les polices chargées.
5. S'il manque une information indispensable, pose **une seule question groupée** : route de
   la page, routeur absent alors qu'une deuxième page arrive (`router: null`), emplacement des
   données ou des images, convention de nommage. Projet sans `package.json` ou stack non
   détectée : demande comment la page est servie.

## Phase 1 — Lire la maquette

`prepare.sh` (10 à 30 s pour un export de 100 Mo) produit dans `$D` :

| Fichier | Contenu |
| --- | --- |
| `images/` | images extraites, `mockup-light.svg` (SVG sans base64), `manifest.json` |
| `maquette.png` | rendu de la maquette à sa largeur |
| `maquette.bands.txt` | bandes de contenu : `y`, hauteur, étendue horizontale, espace au-dessus |
| `tranches/tranche-<y>.png` | la maquette par tranches de 1000 px |
| `planche-images.png` | planche des images d'origine, étiquetées par leur id |
| `couleurs.txt` | couleurs pleines, les plus utilisées d'abord |

- Ne lis jamais le SVG d'origine avec Read : il peut faire plus de 100 Mo. Travaille sur
  `images/mockup-light.svg` (avec `grep`, `sed -n`) : il se rend au pixel près comme l'original.
- **Textes** : `prepare.sh` dit s'ils sont vectorisés. Si oui, lis-les sur les tranches, toutes
  dans le même message.
- **Bandes** : on en tire les marges verticales, la largeur du conteneur (souvent la valeur de
  `x` la plus fréquente) et les hauteurs des blocs.
- **Intérieur d'un bloc coloré** (carte, hero, encart) : sur la page entière, il forme une seule
  bande. Mesure-le à part (y relatifs à la zone) :
  `magick $D/maquette.png -crop <w>x<h>+<x>+<y> +repage $D/zone.png && python3 $SKILL/scripts/bands.py $D/zone.png`
- **Taille de police** (Inter et la plupart des sans-serif) : une ligne avec jambage mesure
  environ 0,94 × S, une ligne de capitales sans jambage environ 0,73 × S ; deux lignes
  successives sont espacées de l'interligne. Pour trancher entre deux tailles, compare la
  largeur d'un même texte : S_maquette ≈ S_page × largeur_maquette / largeur_page.
- **Couleurs, rayons, dégradés, ombres** : `couleurs.txt`, puis dans `mockup-light.svg`
  (`rx`, `<linearGradient>` et ses `<stop>`, `<filter>` avec `feOffset` / `feGaussianBlur`).
  Fais-les correspondre aux tokens existants du projet plutôt que de coder des valeurs en dur.
- **Polices** : identifie-les (noms dans le SVG s'il y a des `<text>`, sinon demande ou compare
  visuellement). Une police absente fausse toute la comparaison : vérifie qu'elle est chargée
  par le projet, sinon demande comment l'ajouter (dépendance ou fichiers).

## Phase 2 — Préparer les images

`$D/images/manifest.json` liste chaque image avec sa taille d'origine, sa ou ses boîtes
affichées (`w×h@x,y`) et ses doublons. Les WebP (qualité 82) sont déjà redimensionnés à 2× la
boîte affichée, en couvrant largeur et hauteur (recadrage « cover ») et sans jamais agrandir.
Deux mentions de la sortie demandent une action :

- **« recadrée »** : Figma n'affiche qu'une partie de l'image (matrice du `<pattern>`), et la
  boîte est souvent elle-même coupée par son conteneur (zone image d'une carte). Produis
  exactement les pixels visibles, en 2×, puis utilise-les en `object-cover` sans
  `object-position` :
  `python3 $SKILL/scripts/crop_visible.py $D/images/mockup-light.svg <id> <sortie.webp> [--clip x y w h] [--box N]`
  (`--clip` = la zone visible dans la page, lue sur le rendu ou avec les bandes ; sans
  `--clip`, la boîte entière ; `--box` choisit la boîte quand l'image est peinte plusieurs fois).
- **« tournée N° »** : la boîte est tournée autour de son coin haut-gauche. Garde l'image
  entière et reproduis la rotation en CSS (`origin-top-left` + `rotate`), au `x,y` indiqué.

1. Identifie les images sur `planche-images.png` et donne à chacune un nom parlant en
   kebab-case (`hero.webp`, `categorie-vegan.webp`) en t'aidant de sa position `y`. Une image
   déjà présente dans le projet (même rendu sur une autre page) est réutilisée, pas recopiée.
   Une image sans taille affichée (avatar dans un cercle, en général) se redimensionne à la
   main à 2× sa taille visible.
2. Copie les WebP renommés dans le dossier statique du projet, selon sa convention (par défaut
   `<staticDir>/images/<page>/`). Une image en doublon n'est copiée qu'une fois.
3. Utilise le composant d'image du projet s'il y en a un (`next/image`, `astro:assets`…) avec
   les dimensions de la boîte affichée.
4. **Icônes et logos vectoriels** (des `<path>`) : réutilise la librairie d'icônes du projet si
   elle a l'équivalent ; sinon, liste les formes d'une zone serrée autour de l'icône, puis
   extrais-les (coordonnées absolues conservées dans le `viewBox`, dégradés copiés) :
   `python3 $SKILL/scripts/vectors.py $D/images/mockup-light.svg <x> <y> <w> <h> [--out icone.svg]`
   Pour un composant d'icône, remplace les couleurs uniques par `currentColor`.
5. **Visuel complexe** (bannière avec masques, rayons et texte vectorisé en police de script,
   illustration) : ne le reconstruis pas en HTML ; rends la zone en 2× et utilise-la comme une
   image avec un `alt` explicite. Signale-le dans le rapport.
   `python3 $SKILL/scripts/render_region.py $D/images/mockup-light.svg <x> <y> <w> <h> $D/visuel.png`

## Phase 3 — Coder la page

- Respecte la stack détectée et les conventions du projet. Ne change pas de librairie de styles.
- Réutilise les composants existants. Crée-en un seulement pour un motif inédit et dis-le.
  Un motif présent sur deux pages devient un composant partagé.
- Sépare le contenu de la mise en page si le projet le fait déjà (fichier de données, i18n).
- Reproduis la structure de la maquette avec des mises en page fluides (flex/grid, `gap`, un
  conteneur max-width), pas des positions absolues copiées depuis le SVG. Une grille en
  colonnes fixes (`840px 400px`) déborde sous la largeur de la maquette : préfère
  `minmax(0, 1fr) 400px`.
- Voir `reference/pieges.md` pour les pièges connus par stack (Tailwind, Next, Vite…).

## Phase 4 — Comparer et corriger (boucle)

```bash
bash $SKILL/scripts/check.sh <url de la page> $D [--zoom x y w h] [--region x y w h] [--full]
```

`check.sh` capture la page à la largeur de la maquette (`$D/page.png`), régénère les paires
`maquette | page` dans `$D/paires/` et n'affiche que les lignes marquées et le bilan
(`--full` : tableau complet).

- La **première ligne marquée** est l'endroit à corriger : `<-- espace au-dessus +N` signale
  une marge, `<-- hauteur` une taille de police, une hauteur de ligne, un padding ou une image.
  Une bande « absente » ou « en trop » signale un élément manquant ou ajouté.
- Les lignes suivantes se décalent avec la première erreur de marge : ne les corrige pas une
  par une. Une ligne marquée seulement en hauteur, sans dérive, est indépendante : corrige-la
  dans la même boucle.
- **Bandes fusionnées** : deux colonnes côte à côte (contenu + barre latérale) forment une
  seule bande, et un décalage dans l'une se voit mal. Compare la colonne seule :
  `--region <x> <y> <w> <h>` (une bande étroite de 40 px à gauche suffit souvent).
- Regarde **toutes** les paires `$D/paires/` pour ce que les bandes ne voient pas : couleurs,
  alignements horizontaux, graisses, cadrage des images, retours à la ligne différents
  (interlettrage, taille ou largeur de paragraphe, saut de ligne explicite), éléments tournés.
  Un écart total à 0 px ne suffit pas.
- Pour un détail, `--zoom x y w h` (répétable) écrit `$D/zoom-<n>.png` : la maquette au-dessus,
  la page en dessous, en 2×.
- **Cible** : écart total de quelques px et aucune bande non appariée. Au-delà de 1 %, il
  reste une erreur de structure. Arrête la boucle quand les écarts restants sont dus au rendu
  du texte (± 1 px par bloc), et dis-le.

## Phase 5 — Responsive

```bash
bash $SKILL/scripts/responsive.sh <url de la page> $D/responsive
```

- Largeurs testées par défaut : 375, 768, 1024 et 1280 (d'autres en argument).
  - `OK` : rien ne déborde.
  - `À VÉRIFIER` : la page ne défile pas de côté, mais un contenu est **coupé** par un parent
    en `overflow-x: hidden/clip` (élément nommé). C'est souvent une grille trop large.
  - `DÉBORDEMENT` : la page défile de côté ; le script sort en code 1 et nomme les fautifs.
- Regarde `$D/responsive/planche.png` (et les captures `w<largeur>.png` en tranches si
  besoin) : textes coupés, images écrasées, grilles qui ne passent pas en colonne.
- Les compositions en positions absolues (image détourée et éléments flottants) ont une largeur
  minimale : sous cette largeur, passe l'image en flux normal et masque les décorations.
- Si une maquette mobile existe, refais les phases 1 et 4 avec elle (`prepare.sh … 375`).
- Sans maquette mobile, choisis des règles simples (empilement, tailles de titre réduites) et
  liste-les dans le rapport pour validation par le designer.

## Phase 6 — Vérifications du projet

Lance les commandes données par `detect-stack` : lint, typecheck, puis prettier uniquement sur
les fichiers modifiés et seulement s'il existe une configuration. Si tu as modifié un composant
partagé, relance `check.sh` sur les autres pages qui l'utilisent (pas de régression). Relis ton
diff (`git diff` et fichiers non suivis). Rapporte des résultats vérifiés, pas supposés.

## Phase 7 — Rapport de fin

Un rapport court, en prose, par sujet :

- **Résultat** : hauteur maquette / page, écart final en px et en %, bandes encore marquées
  et leur cause.
- **Fichiers** : créés et modifiés.
- **Images** : nombre, dossier, poids total (originaux → WebP), images réutilisées.
- **Responsive** : largeurs vérifiées, débordements corrigés, règles choisies sans maquette.
- **Coquilles corrigées** : texte de la maquette → texte intégré. Incohérences de la maquette
  normalisées (espacement isolé, alignement) : listées aussi.
- **TODO restants** : médias, liens, polices ou icônes manquants.
- **Checks** : lint, typecheck, prettier avec leurs résultats.
- **Commit** : propose un message sur une ligne avec un préfixe conventionnel ; ne commite pas.

`reference/prompts.md` contient des prompts types pour les cas courants (page similaire à une
page existante, correction d'un écart précis, contrôle responsive seul).
