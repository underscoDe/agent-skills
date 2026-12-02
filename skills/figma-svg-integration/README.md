# figma-svg-integration

A Claude Code skill that builds a Figma mockup page exported as SVG into the current front-end
project, whatever its stack, within 1–2 px. The scripts measure (render, images, spacing,
overflows); Claude reads the mockup, codes within the project's conventions and fixes the page
from the measurements.

## Install

**Claude Code (marketplace)** — the skill is then invoked as `/figma-svg-integration:figma-svg-integration`:

```text
/plugin marketplace add underscoDe/agent-skills
/plugin install figma-svg-integration@agent-skills
```

**Other agents (Codex, Cursor…)** with the `skills` CLI:

```bash
npx skills add underscoDe/agent-skills --skill figma-svg-integration
```

**Manual**: copy this folder to `.claude/skills/figma-svg-integration/` in a project, or to
`~/.claude/skills/` for all your projects (the zip is attached to each
[release](https://github.com/underscoDe/agent-skills/releases)).

Requirements on the machine: Chrome or Chromium, Node ≥ 22, Python 3, ImageMagick 7 (`magick`).
No npm or pip dependency.

```bash
bash scripts/check-env.sh
bash scripts/selftest.sh
```

## Usage

```text
/figma-svg-integration @path/mockup.svg /route
```

The skill also triggers on its own when a Figma SVG export comes with a request to build a
page. The full steps are in `SKILL.md`, known pitfalls in `reference/pitfalls.md`, sample
prompts in `reference/prompts.md`.

## Scripts

| Script | Purpose |
| --- | --- |
| `check-env.sh` | Checks the tools and, optionally, the dev server |
| `detect-stack.mjs` | Detects framework, router, styling, static folder, port and check commands |
| `prepare.sh` | Phase 1 in one command: images, render, bands, slices, contact sheet, colors |
| `extract_images.py` | Extracts base64 images as 2× WebP, flags crops and rotations |
| `crop_visible.py` | Crops an image to its visible part in the mockup |
| `vectors.py` | Lists or extracts the vector shapes of an area (icons, logos) |
| `render_region.py` | Renders an area of the mockup at 2× (complex visuals) |
| `cdp.mjs` | Full-page capture with headless Chrome, no dependency |
| `bands.py` | Detects the content bands of a capture |
| `compare.py` | Compares mockup / page bands, pairs, regions and zooms |
| `check.sh` | Phase 4 in one command: capture and comparison |
| `responsive.sh` | Captures at several widths, overflows, contact sheet |
| `selftest.sh` | Self-test of the scripts on synthetic data |

`pattern.py` and `overflow.js` are modules used by the scripts above.

## Limitations

- SVG export only (no direct Figma link).
- Outlined text: fonts have to be identified visually or asked for.
- Without a mobile mockup, responsive rules are proposed and need approval.
