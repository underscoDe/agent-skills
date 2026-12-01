#!/usr/bin/env bash
# Phase 1 in one command. Usage: prepare.sh <mockup.svg> <work_dir> [width (default: SVG width)]
# Writes images/, maquette.png, maquette.bands.txt, tranches/, planche-images.png, couleurs.txt.
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage : prepare.sh <maquette.svg> <dossier_de_travail> [largeur]" >&2
  exit 2
fi
svg=$1
out=$2
here=$(cd "$(dirname "$0")" && pwd)
[ -f "$svg" ] || { echo "SVG introuvable : $svg" >&2; exit 2; }
mkdir -p "$out/tranches"

width=${3:-$(head -c 2000 "$svg" | grep -o '<svg[^>]*' | grep -o ' width="[0-9.]*"' | head -1 | grep -o '[0-9.]*' || true)}
width=${width%.*}
[ -n "$width" ] || { echo "largeur introuvable dans le SVG : passez-la en 3e argument" >&2; exit 2; }

echo "== images"
python3 "$here/extract_images.py" "$svg" "$out/images" | tail -n 40
light="$out/images/mockup-light.svg"

echo "== rendu ($width px)"
W=$width node "$here/cdp.mjs" "$light" "$out/maquette.png"
python3 "$here/bands.py" "$out/maquette.png" >"$out/maquette.bands.txt"
tail -1 "$out/maquette.bands.txt"

height=$(magick identify -format '%h' "$out/maquette.png")
rm -f "$out"/tranches/tranche-*.png
for ((y = 0; y < height; y += 1000)); do
  magick "$out/maquette.png" -crop "${width}x1000+0+$y" +repage "$out/tranches/tranche-$y.png"
done
echo "$(ls "$out"/tranches | wc -l | tr -d ' ') tranches de 1000 px dans $out/tranches"

if compgen -G "$out/images/raw/*" >/dev/null; then
  magick montage -label '%t' "$out"/images/raw/* -tile 8x -geometry 150x150+6+6 "$out/planche-images.png"
  echo "planche des images : $out/planche-images.png"
fi

grep -o 'fill="#[0-9A-Fa-f]\{6\}"' "$light" | grep -o '#[0-9A-Fa-f]*' | tr 'a-f' 'A-F' | sort | uniq -c | sort -rn | head -20 >"$out/couleurs.txt" || true
echo "couleurs les plus utilisées ($out/couleurs.txt) : $(head -8 "$out/couleurs.txt" | awk '{printf "%s ", $2}')"

texts=$(grep -c '<text' "$light" || true)
if [ "$texts" = 0 ]; then
  echo "textes vectorisés (aucun <text>) : lisez-les sur les tranches"
else
  echo "$texts éléments <text> ; polices : $(grep -o 'font-family="[^"]*"' "$light" | sort -u | tr '\n' ' ')"
fi
