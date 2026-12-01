#!/usr/bin/env bash
# Capture a page at several widths, check horizontal overflow, build a contact sheet.
# Usage: responsive.sh <url> <out_dir> [width ...]   (default: 375 768 1024 1280)
# One line per width: OK, À VÉRIFIER (content cut by an overflow-x ancestor) or DÉBORDEMENT
# (exit code 1).
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage : responsive.sh <url> <dossier_sortie> [largeur ...]" >&2
  exit 2
fi
url=$1
out=$2
shift 2
widths=("$@")
[ ${#widths[@]} -eq 0 ] && widths=(375 768 1024 1280)

here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$out"
status=0
shots=()
for w in "${widths[@]}"; do
  if ! result=$(W=$w H=900 node "$here/cdp.mjs" "$url" "$out/w$w.png" "$here/overflow.js" 2>"$out/w$w.log"); then
    echo "$w px : capture impossible ($(tail -1 "$out/w$w.log"))" >&2
    status=1
    continue
  fi
  shots+=("$out/w$w.png")
  verdict=$(node -e '
    const r = JSON.parse(process.argv[1]);
    const overflows = r.scrollWidth > r.largeur || r.fautifs.length > 0;
    const label = overflows ? "DÉBORDEMENT" : r.masques.length ? "À VÉRIFIER" : "OK";
    const details = [];
    if (r.fautifs.length) details.push(`fautifs : ${r.fautifs.join(", ")}`);
    if (r.masques.length) details.push(`coupés par un overflow : ${r.masques.join(", ")}`);
    if (r.scrollWidth > r.largeur) details.push(`scrollWidth ${r.scrollWidth}`);
    console.log(label + (details.length ? ` (${details.join(" ; ")})` : ""));
    process.exit(overflows ? 1 : 0);
  ' "$result") || status=1
  echo "$w px : $verdict"
done

if [ ${#shots[@]} -gt 0 ]; then
  # West gravity: with North, -splice inserts the gutter in the middle of each image
  magick -background '#d4d4d4' "${shots[@]}" -resize 400x -gravity West -splice 16x0 -gravity North +append "$out/planche.png"
  echo "planche-contact : $out/planche.png ($(magick identify -format '%wx%h' "$out/planche.png"))"
fi
exit $status
