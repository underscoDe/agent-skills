---
name: figma-svg-integration
description: Builds a Figma mockup page exported as SVG into the current front-end project, whatever its stack (React, Next.js, Vite, Vue, Astro, Angular, etc.), within 1–2 px. Renders the SVG with headless Chrome, extracts base64 images as WebP, measures spacing by bands, compares the coded page with the mockup and checks the responsive layout. Use when the user provides a .svg file exported from Figma (often as @path/page.svg) and asks to build, integrate, reproduce, code or compare a page or a mockup, or invokes /figma-svg-integration.
argument-hint: "@mockup.svg [route] [width]"
---

# Building a Figma mockup exported as SVG

The scripts are in this skill's `scripts/` folder. The skill's base folder is given when it
loads; it is written `$SKILL` below, and its absolute path is always used.
The scripts are tested (`bash $SKILL/scripts/selftest.sh`): **run them, do not rewrite them**.
If one fails, show the error to the developer instead of working around it.

Expected arguments: the SVG (required), the route of the page to compare (for example `/` or
`/recipes`), the mockup width (otherwise the SVG's `width` attribute, often 1440).

## Team rules (non-negotiable)

- **Never commit or push.** The developer reviews the diff and commits themselves.
- **Never build** (`next build`, `vite build`, `pnpm build`…): it often overwrites the dev
  server's folder. Give the command to the developer if a build needs checking.
- **No new dependency** (router, font, icon library, carousel…) without explicit approval.
- **Prettier only if it has a config**, and only on the changed files.
- **Obvious typos in the mockup are fixed and listed** (apostrophes, agreement, spaces). Clumsy
  wording is not a typo: do not rewrite the text.
- **Media or links not delivered**: a placeholder of the right size + an explicit `TODO`,
  listed at the end.
- The project's instructions (`CLAUDE.md`, `AGENTS.md`) take precedence over this skill for
  everything about code: conventions, folders, naming, comment language.

## Go fast

- **Batch the calls**: a single shell command for phase 0, all mockup slices read in the same
  message, all useful project files read at once.
- **Do not block on the question**: start `prepare.sh` in the background, then ask phase 0's
  grouped question while it runs.
- **Do not compute margins to the pixel before coding.** Set plausible values taken from the
  bands, then let `check.sh` tell you where to fix: three to five loops are usually enough.
- **Reuse before creating**: header, footer, sections and cards already built in the project
  often recur from one page to the next (same render = same component).
- **Use the scripts' options** (`--region`, `--zoom`, `--brief`) rather than hand-written
  `magick` commands.

## Phase 0 — Check the environment and understand the project

1. In one command: `bash $SKILL/scripts/check-env.sh <dev url> ; node $SKILL/scripts/detect-stack.mjs <root> ; git status --short | head`
   - `check-env.sh`: Chrome, Node ≥ 22, Python 3, ImageMagick 7, and the dev server if the URL
     is given. Missing tool: **stop** and say what to install. Server not running: ask the
     developer to start it (command given by `detect-stack`) and go on.
   - `detect-stack.mjs`: framework, router, styling (Tailwind 3 or 4, CSS modules…), static
     folder, port, lint / typecheck / prettier commands, instruction files.
2. Work folder `D` = `<root>/.figma-svg/<page-slug>/`. Add `.figma-svg/` to `.git/info/exclude`
   (local exclusion, nothing to commit) if it is not already ignored.
3. Start phase 1 **in the background**: `bash $SKILL/scripts/prepare.sh <mockup.svg> $D`.
4. Meanwhile, read the listed instruction files, then find in the code:
   - where the content lives (separate data, CMS, i18n, or texts in the components);
   - the reusable components (header, footer, sections, cards, buttons, container);
   - the existing tokens (Tailwind theme, `@theme`, CSS variables) and the loaded fonts.
5. If essential information is missing, ask **a single grouped question**: page route, no
   router while a second page is coming (`router: null`), location of data or images, naming
   convention. Project without `package.json` or undetected stack: ask how the page is served.

## Phase 1 — Read the mockup

`prepare.sh` (10 to 30 s for a 100 MB export) produces in `$D`:

| File | Content |
| --- | --- |
| `images/` | extracted images, `mockup-light.svg` (SVG without base64), `manifest.json` |
| `mockup.png` | render of the mockup at its width |
| `mockup.bands.txt` | content bands: `y`, height, horizontal extent, space above |
| `slices/slice-<y>.png` | the mockup in 1000 px slices |
| `image-sheet.png` | contact sheet of the original images, labelled with their id |
| `colors.txt` | solid colors, most used first |

- Never read the original SVG with Read: it can exceed 100 MB. Work on
  `images/mockup-light.svg` (with `grep`, `sed -n`): it renders pixel for pixel like the
  original.
- **Texts**: `prepare.sh` says whether they are converted to outlines. If so, read them on the
  slices, all in the same message.
- **Bands**: they give the vertical margins, the container width (often the most frequent `x`
  value) and the block heights.
- **Inside a colored block** (card, hero, inset): on the whole page, it forms a single band.
  Measure it separately (y relative to the area):
  `magick $D/mockup.png -crop <w>x<h>+<x>+<y> +repage $D/area.png && python3 $SKILL/scripts/bands.py $D/area.png`
- **Font size** (Inter and most sans-serifs): a line with descenders is about 0.94 × S high, a
  line of capitals without descenders about 0.73 × S; two consecutive lines are spaced by the
  line height. To choose between two sizes, compare the width of the same text:
  S_mockup ≈ S_page × width_mockup / width_page.
- **Colors, radii, gradients, shadows**: `colors.txt`, then in `mockup-light.svg` (`rx`,
  `<linearGradient>` and its `<stop>`s, `<filter>` with `feOffset` / `feGaussianBlur`). Map
  them to the project's existing tokens rather than hard-coding values.
- **Fonts**: identify them (names in the SVG if there are `<text>` elements, otherwise ask or
  compare visually). A missing font skews the whole comparison: check that the project loads
  it, otherwise ask how to add it (dependency or files).

## Phase 2 — Prepare the images

`$D/images/manifest.json` lists each image with its original size, its displayed box or boxes
(`w×h@x,y`) and its duplicates. The WebP files (quality 82) are already resized to 2× the
displayed box, covering width and height ("cover" crop) and never upscaled. Two flags in the
output call for action:

- **"cropped"**: Figma only shows part of the image (`<pattern>` matrix), and the box itself is
  often clipped by its container (image area of a card). Produce exactly the visible pixels,
  at 2×, then use them with `object-cover` and no `object-position`:
  `python3 $SKILL/scripts/crop_visible.py $D/images/mockup-light.svg <id> <out.webp> [--clip x y w h] [--box N]`
  (`--clip` = the visible area in the page, read on the render or from the bands; without
  `--clip`, the whole box; `--box` picks the box when the image is painted several times).
- **"rotated N°"**: the box is rotated around its top-left corner. Keep the whole image and
  reproduce the rotation in CSS (`origin-top-left` + `rotate`), at the given `x,y`.

1. Identify the images on `image-sheet.png` and give each one a meaningful kebab-case name
   (`hero.webp`, `vegan-category.webp`), using its `y` position. An image already in the
   project (same render on another page) is reused, not copied again. An image with no
   displayed size (usually an avatar in a circle) is resized by hand to 2× its visible size.
2. Copy the renamed WebP files to the project's static folder, following its convention (by
   default `<staticDir>/images/<page>/`). A duplicate image is copied only once.
3. Use the project's image component if there is one (`next/image`, `astro:assets`…) with the
   dimensions of the displayed box.
4. **Vector icons and logos** (`<path>` elements): reuse the project's icon library if it has
   the equivalent; otherwise, list the shapes of a tight area around the icon, then extract
   them (absolute coordinates kept in the `viewBox`, gradients copied):
   `python3 $SKILL/scripts/vectors.py $D/images/mockup-light.svg <x> <y> <w> <h> [--out icon.svg]`
   For an icon component, replace single colors with `currentColor`.
5. **Complex visual** (banner with masks, radii and outlined script-font text, illustration):
   do not rebuild it in HTML; render the area at 2× and use it as an image with an explicit
   `alt`. Mention it in the report.
   `python3 $SKILL/scripts/render_region.py $D/images/mockup-light.svg <x> <y> <w> <h> $D/visual.png`

## Phase 3 — Code the page

- Follow the detected stack and the project's conventions. Do not switch styling library.
- Reuse existing components. Only create one for a new pattern, and say so. A pattern present
  on two pages becomes a shared component.
- Separate content from layout if the project already does (data file, i18n).
- Reproduce the mockup's structure with fluid layouts (flex/grid, `gap`, a max-width
  container), not absolute positions copied from the SVG. A fixed-column grid
  (`840px 400px`) overflows below the mockup width: prefer `minmax(0, 1fr) 400px`.
- See `reference/pitfalls.md` for known pitfalls per stack (Tailwind, Next, Vite…).

## Phase 4 — Compare and fix (loop)

```bash
bash $SKILL/scripts/check.sh <page url> $D [--zoom x y w h] [--region x y w h] [--full]
```

`check.sh` captures the page at the mockup width (`$D/page.png`), regenerates the
`mockup | page` pairs in `$D/pairs/` and only shows the flagged lines and the summary
(`--full`: full table).

- The **first flagged line** is where to fix: `<-- space above +N` points to a margin,
  `<-- height` to a font size, a line height, a padding or an image. A band "missing from the
  page" or "extra in the page" points to a missing or added element.
- The following lines shift along with the first margin error: do not fix them one by one. A
  line flagged only for height, with no drift, is independent: fix it in the same loop.
- **Merged bands**: two side-by-side columns (content + sidebar) form a single band, and a
  shift in one of them is hard to see. Compare the column alone: `--region <x> <y> <w> <h>`
  (a narrow 40 px band on the left is often enough).
- Look at **all** the pairs in `$D/pairs/` for what bands cannot see: colors, horizontal
  alignment, font weights, image framing, different line breaks (letter spacing, paragraph
  size or width, explicit line break), rotated elements. A total difference of 0 px is not
  enough.
- For a detail, `--zoom x y w h` (repeatable) writes `$D/zoom-<n>.png`: the mockup above, the
  page below, at 2×.
- **Target**: a total difference of a few px and no unmatched band. Above 1 %, a structural
  error remains. Stop the loop when the remaining differences come from text rendering
  (± 1 px per block), and say so.

## Phase 5 — Responsive

```bash
bash $SKILL/scripts/responsive.sh <page url> $D/responsive
```

- Widths tested by default: 375, 768, 1024 and 1280 (others as arguments).
  - `OK`: nothing overflows.
  - `TO CHECK`: the page does not scroll sideways, but some content is **clipped** by a parent
    with `overflow-x: hidden/clip` (element named). It is often an over-wide grid.
  - `OVERFLOW`: the page scrolls sideways; the script exits with code 1 and names the
    offenders.
- Look at `$D/responsive/contact-sheet.png` (and the `w<width>.png` captures, in slices if
  needed): cut-off texts, squashed images, grids that do not stack.
- Compositions in absolute positions (cut-out image and floating elements) have a minimum
  width: below it, put the image back in normal flow and hide the decorations.
- If a mobile mockup exists, run phases 1 and 4 again with it (`prepare.sh … 375`).
- Without a mobile mockup, choose simple rules (stacking, smaller heading sizes) and list them
  in the report for the designer's approval.

## Phase 6 — Project checks

Run the commands given by `detect-stack`: lint, typecheck, then prettier only on the changed
files and only if a config exists. If you changed a shared component, run `check.sh` again on
the other pages that use it (no regression). Review your diff (`git diff` and untracked
files). Report verified results, not assumed ones.

## Phase 7 — Final report

A short report, in prose, by topic:

- **Result**: mockup / page height, final difference in px and %, bands still flagged and
  their cause.
- **Files**: created and changed.
- **Images**: count, folder, total weight (originals → WebP), reused images.
- **Responsive**: widths checked, overflows fixed, rules chosen without a mockup.
- **Typos fixed**: mockup text → built text. Mockup inconsistencies normalized (isolated
  spacing, alignment): listed too.
- **Remaining TODOs**: missing media, links, fonts or icons.
- **Checks**: lint, typecheck, prettier with their results.
- **Commit**: propose a one-line message with a conventional prefix; do not commit.

`reference/prompts.md` holds sample prompts for common cases (page similar to an existing one,
fixing a specific gap, responsive check only).
