# Changelog

## 1.1.0 — 2026-11-28

### Ajouté

- `prepare.sh` : la phase 1 en une commande (images, rendu, bandes, tranches, planche des
  images, couleurs, détection des textes vectorisés).
- `check.sh` : la boucle de la phase 4 en une commande (capture à la largeur de la maquette,
  comparaison réduite aux lignes marquées, paires).
- `compare.py` : options `--brief`, `--region` (comparer une zone ou une colonne seule) et
  `--zoom` (maquette au-dessus de la page, en 2×).
- `responsive.sh` : verdict « À VÉRIFIER » quand un contenu est coupé par un parent en
  `overflow-x: hidden/clip` (une grille trop large passait pour « OK »).
- `SKILL.md` : section « Aller vite », phase 0 en une commande, `prepare.sh` lancé en
  arrière-plan pendant la question groupée, estimation des tailles de police par la largeur.
- `README.md`, `CHANGELOG.md`.

### Corrigé

- Paires `maquette | page` et planche responsive : le séparateur était inséré au milieu de
  chaque image au lieu d'entre les deux.
- `cdp.mjs` : faux avertissement « contenu plus large que la fenêtre » sur les SVG ; Chrome
  arrêté proprement sur Ctrl+C.
- `extract_images.py` : une image intégrée illisible par ImageMagick ne fait plus échouer
  l'extraction.
- `vectors.py` : un `<path>` sans attribut `d` ne fait plus échouer la recherche.
- `check-env.sh` : test du serveur de dev sans dépendre de `curl`.

## 1.0.0 — 2026-11-09

Première version : extraction des images, rendu Chrome headless, bandes, comparaison,
recadrage des images, extraction d'icônes, rendu de zone, responsive, détection de stack,
auto-test.
