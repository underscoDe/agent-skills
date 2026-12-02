#!/usr/bin/env bash
# Phase 1 in one command. Usage: prepare.sh <mockup.svg> <work_dir> [width (default: SVG width)]
# Writes images/, mockup.png, mockup.bands.txt, slices/, image-sheet.png, colors.txt.
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: prepare.sh <mockup.svg> <work_dir> [width]" >&2
  exit 2
fi
svg=$1
out=$2
here=$(cd "$(dirname "$0")" && pwd)
[ -f "$svg" ] || { echo "SVG not found: $svg" >&2; exit 2; }
mkdir -p "$out/slices"

width=${3:-$(head -c 2000 "$svg" | grep -o '<svg[^>]*' | grep -o ' width="[0-9.]*"' | head -1 | grep -o '[0-9.]*' || true)}
width=${width%.*}
[ -n "$width" ] || { echo "width not found in the SVG: pass it as the 3rd argument" >&2; exit 2; }

echo "== images"
python3 "$here/extract_images.py" "$svg" "$out/images" | tail -n 40
light="$out/images/mockup-light.svg"

echo "== render ($width px)"
W=$width node "$here/cdp.mjs" "$light" "$out/mockup.png"
python3 "$here/bands.py" "$out/mockup.png" >"$out/mockup.bands.txt"
tail -1 "$out/mockup.bands.txt"

height=$(magick identify -format '%h' "$out/mockup.png")
rm -f "$out"/slices/slice-*.png
for ((y = 0; y < height; y += 1000)); do
  magick "$out/mockup.png" -crop "${width}x1000+0+$y" +repage "$out/slices/slice-$y.png"
done
echo "$(ls "$out"/slices | wc -l | tr -d ' ') slices of 1000 px in $out/slices"

if compgen -G "$out/images/raw/*" >/dev/null; then
  magick montage -label '%t' "$out"/images/raw/* -tile 8x -geometry 150x150+6+6 "$out/image-sheet.png"
  echo "image sheet: $out/image-sheet.png"
fi

grep -o 'fill="#[0-9A-Fa-f]\{6\}"' "$light" | grep -o '#[0-9A-Fa-f]*' | tr 'a-f' 'A-F' | sort | uniq -c | sort -rn | head -20 >"$out/colors.txt" || true
echo "most used colors ($out/colors.txt): $(head -8 "$out/colors.txt" | awk '{printf "%s ", $2}')"

texts=$(grep -c '<text' "$light" || true)
if [ "$texts" = 0 ]; then
  echo "texts converted to outlines (no <text>): read them on the slices"
else
  echo "$texts <text> elements; fonts: $(grep -o 'font-family="[^"]*"' "$light" | sort -u | tr '\n' ' ')"
fi
