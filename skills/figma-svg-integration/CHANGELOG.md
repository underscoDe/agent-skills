# Changelog

## 1.2.0 — 2026-12-02

### Changed

- The skill is now entirely in English: `SKILL.md`, README, changelog, references, and the
  scripts' comments, help texts and messages.
- `reference/pieges.md` is renamed `reference/pitfalls.md`.
- Output names in the work folder are now in English: `mockup.png`, `mockup.bands.txt`,
  `slices/slice-<y>.png`, `image-sheet.png`, `colors.txt`, `pairs/` and, for `responsive.sh`,
  `contact-sheet.png`.
- Verdicts and flags are now in English: `TO CHECK`, `OVERFLOW`, "cropped", "rotated",
  `<-- space above`, `<-- height`. The JSON keys returned by `overflow.js` are now `width`,
  `offenders` and `clipped`.

## 1.1.0 — 2026-11-28

### Added

- `prepare.sh`: phase 1 in one command (images, render, bands, slices, image contact sheet,
  colors, outlined-text detection).
- `check.sh`: the phase 4 loop in one command (capture at the mockup width, comparison reduced
  to flagged lines, pairs).
- `compare.py`: `--brief`, `--region` (compare one area or column alone) and `--zoom` (mockup
  above the page, at 2×) options.
- `responsive.sh`: a "to check" verdict when content is cut off by a parent with
  `overflow-x: hidden/clip` (an over-wide grid used to pass as "OK").
- `SKILL.md`: "Go fast" section, phase 0 in one command, `prepare.sh` started in the background
  during the grouped question, font size estimation from text width.
- `README.md`, `CHANGELOG.md`.

### Fixed

- `mockup | page` pairs and the responsive contact sheet: the separator was inserted in the
  middle of each image instead of between the two.
- `cdp.mjs`: false "content wider than the window" warning on SVGs; Chrome stopped cleanly on
  Ctrl+C.
- `extract_images.py`: an embedded image ImageMagick cannot read no longer makes the extraction
  fail.
- `vectors.py`: a `<path>` without a `d` attribute no longer makes the search fail.
- `check-env.sh`: dev server check without depending on `curl`.

## 1.0.0 — 2026-11-09

First version: image extraction, headless Chrome render, bands, comparison, image cropping,
icon extraction, area rendering, responsive, stack detection, self-test.
