# figma-svg-integration

Skill Claude Code qui intègre une page de maquette Figma exportée en SVG dans le projet front
courant, quelle que soit sa stack, à 1–2 px près. Les scripts mesurent (rendu, images,
espacements, débordements) ; Claude lit la maquette, code dans les conventions du projet et
corrige d'après les mesures.

## Installation

**Claude Code (marketplace)** — le skill s'invoque alors `/figma-svg-integration:figma-svg-integration` :

```text
/plugin marketplace add underscoDe/agent-skills
/plugin install figma-svg-integration@agent-skills
```

**Autres agents (Codex, Cursor…)** avec la CLI `skills` :

```bash
npx skills add underscoDe/agent-skills --skill figma-svg-integration
```

**À la main** : copier ce dossier dans `.claude/skills/figma-svg-integration/` d'un projet, ou
dans `~/.claude/skills/` pour tous ses projets (le zip est joint à chaque
[release](https://github.com/underscoDe/agent-skills/releases)).

Prérequis sur le poste : Chrome ou Chromium, Node ≥ 22, Python 3, ImageMagick 7 (`magick`).
Aucune dépendance npm ou pip.

```bash
bash scripts/check-env.sh
bash scripts/selftest.sh
```

## Utilisation

```text
/figma-svg-integration @chemin/maquette.svg /route
```

Le skill se déclenche aussi tout seul quand un SVG exporté de Figma est fourni avec une
demande d'intégration. Le déroulé complet est dans `SKILL.md`, les pièges connus dans
`reference/pieges.md`, des prompts types dans `reference/prompts.md`.

## Scripts

| Script | Rôle |
| --- | --- |
| `check-env.sh` | Vérifie les outils et, en option, le serveur de dev |
| `detect-stack.mjs` | Détecte framework, routeur, styles, dossier statique, port et commandes de vérification |
| `prepare.sh` | Phase 1 en une commande : images, rendu, bandes, tranches, planche, couleurs |
| `extract_images.py` | Extrait les images base64 en WebP 2×, signale recadrages et rotations |
| `crop_visible.py` | Recadre une image sur sa partie visible dans la maquette |
| `vectors.py` | Liste ou extrait les formes vectorielles d'une zone (icônes, logos) |
| `render_region.py` | Rend une zone de la maquette en 2× (visuels complexes) |
| `cdp.mjs` | Capture pleine page avec Chrome headless, sans dépendance |
| `bands.py` | Détecte les bandes de contenu d'une capture |
| `compare.py` | Compare les bandes maquette / page, paires, zones et zooms |
| `check.sh` | Phase 4 en une commande : capture et comparaison |
| `responsive.sh` | Captures à plusieurs largeurs, débordements, planche-contact |
| `selftest.sh` | Auto-test des scripts sur des données synthétiques |

`pattern.py` et `overflow.js` sont des modules utilisés par les scripts ci-dessus.

## Limites

- Export SVG uniquement (pas de lien Figma direct).
- Textes vectorisés : les polices sont à identifier visuellement ou à demander.
- Sans maquette mobile, les règles responsives sont proposées et à faire valider.
