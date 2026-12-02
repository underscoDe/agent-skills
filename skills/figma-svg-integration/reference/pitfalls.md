# Known pitfalls

## All stacks

- **Very heavy SVG** (Figma exports often exceed 100 MB because of base64): never read it
  whole. Extract the images first, then work on `mockup-light.svg`.
- **Outlined text**: if the SVG has no `<text>`, the texts are outlines. Read them on the PNG
  render, cut into slices.
- **Missing fonts**: the coded page cannot match the mockup. Check that the font is loaded
  (network tab or `document.fonts`) before looking for a gap elsewhere.
- **Line height**: Figma often sets `line-height` in px or %. A band height gap proportional to
  the number of lines almost always comes from there.
- **`100vh` hero**: the capture uses a 900 px high window. If the mockup's hero is not 900 px
  high, do not code it as `100vh` without approval.
- **Sticky or fixed header**: in the full-page capture, it only shows at the top. This is
  expected.
- **Reveal animations**: `cdp.mjs` disables them and scrolls the page to trigger lazy loading.
  If a block stays invisible, it probably depends on an IntersectionObserver triggered some
  other way: run again with `ANIM=1 SETTLE=2000`.
- **Prettier without a config**: `prettier --write` reformats the whole repository with its
  defaults. Only run it if `detect-stack` finds a config, and only on the changed files.
- **Several sessions in parallel**: possible (one page per session), but never two sessions on
  the same files.
- **Images cropped or rotated by Figma**: a `<rect>`'s box does not tell everything. The
  `<pattern>` matrix crops the image, and a `transform="rotate(...)"` on the rect rotates it
  around its top-left corner. `extract_images.py` flags both ("cropped", "rotated");
  `crop_visible.py` produces the visible pixels. A thumb, an ingredient or a decoration can be
  rotated by 15 to 30° without it being obvious on a reduced contact sheet.
- **Heading letter spacing**: Figma often applies a negative letter-spacing (−2 to −4 %) to
  headings, cards included. Without it, headings are wider and wrap differently, while the
  height gap stays at zero.
- **Explicit line breaks**: when a heading line is wider than the one before it although the
  next first word would have fit, the mockup contains an intended line break. Put it in the
  data (`\n` + `white-space: pre-line` from the desktop breakpoint up).
- **Image in a flex container**: an `<img>` with `flex: 1` keeps its intrinsic width as its
  minimum width and can overflow, which zooms it under `object-cover`. Add `min-width: 0`.
- **Ad visual or complex illustration**: rebuilding it in HTML is costly for a less faithful
  result. `render_region.py` renders it at 2× as a single image; put the text it contains in
  the `alt`.
- **Discreet third font**: a copyright line or a notice can use a font that appears nowhere
  else. Compare by zooming; do not add it without approval, flag it.
- **Block-specific sizes and letter spacing**: one project often mixes headings with negative
  letter spacing and headings with normal letter spacing, or a tight 16 px paragraph next to a
  normal 16 px one. If line breaks differ while heights match, zoom (`--zoom`) and compare the
  width of the same line.
- **Mockup inconsistencies**: an isolated spacing (one row 4 px shorter than the others), an
  extra space after a number… Normalize them and list them in the report.
- **Fixed-column grid**: `grid-cols-[840px_400px]` matches the mockup at 1440 px but overflows
  as soon as the container is narrower, and a parent `overflow-x: clip` hides it.
  `responsive.sh` reports it as `TO CHECK`; use `minmax(0,1fr)` for the flexible column.

## Tailwind CSS

- **`[&+&]:mt-…`** only works if the previous element has **exactly** the same arbitrary
  class: `&` is replaced by the utility class selector, not the component's. Prefer
  `space-y-*` or `gap-*` on the parent, or `[&:not(:first-child)]:mt-*`.
- **Tailwind 4**: usually no `tailwind.config.*`. Tokens are declared in the CSS
  (`@theme { … }`) of the entry file reported by `detect-stack` (`tailwind.cssEntry`).
- **Tailwind 3**: tokens in `tailwind.config.*` (`theme.extend`).
- **Arbitrary values** (`mt-[37px]`): acceptable to match the mockup, but if a value comes
  back often, propose a token.

## Next.js

- **Do not run `next build` while `next dev` is running**: both write to `.next`, and the dev
  server then answers with 500 errors. Check with `tsc --noEmit` and the linter instead.
- **`next/image`** requires `width`/`height`, or `fill` inside a positioned parent, with
  `sizes`. Images served from `public/` are referenced as `/images/...`.
- **App Router**: server components by default. Add `'use client'` only for interactivity.
- **Fonts**: `next/font` loads them without an extra dependency. It is better than a Google
  Fonts `<link>`.

## Vite / Create React App

- Files in `public/` are referenced by an absolute path (`/images/...`), without an import.
  Images imported from `src/` go through the bundler (hash in the name).
- The port comes from the `dev` script (`--port`) or `vite.config` (`server.port`), otherwise
  5173.

## Other frameworks

- **Astro**: `public/` for files served as is, `src/assets/` + `<Image />` for optimized
  images.
- **SvelteKit** and **Gatsby**: static folder `static/`.
- **Angular**: assets are declared in `angular.json`. Check the configured folder before
  copying images.
- **Nuxt**: `public/`; `@nuxt/image` if the project uses it.
