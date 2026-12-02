#!/usr/bin/env bash
# Capture a page at several widths, check horizontal overflow, build a contact sheet.
# Usage: responsive.sh <url> <out_dir> [width ...]   (default: 375 768 1024 1280)
# One line per width: OK, TO CHECK (content cut by an overflow-x ancestor) or OVERFLOW
# (exit code 1).
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: responsive.sh <url> <out_dir> [width ...]" >&2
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
    echo "$w px: capture failed ($(tail -1 "$out/w$w.log"))" >&2
    status=1
    continue
  fi
  shots+=("$out/w$w.png")
  verdict=$(node -e '
    const r = JSON.parse(process.argv[1]);
    const overflows = r.scrollWidth > r.width || r.offenders.length > 0;
    const label = overflows ? "OVERFLOW" : r.clipped.length ? "TO CHECK" : "OK";
    const details = [];
    if (r.offenders.length) details.push(`offenders: ${r.offenders.join(", ")}`);
    if (r.clipped.length) details.push(`clipped by an overflow: ${r.clipped.join(", ")}`);
    if (r.scrollWidth > r.width) details.push(`scrollWidth ${r.scrollWidth}`);
    console.log(label + (details.length ? ` (${details.join("; ")})` : ""));
    process.exit(overflows ? 1 : 0);
  ' "$result") || status=1
  echo "$w px: $verdict"
done

if [ ${#shots[@]} -gt 0 ]; then
  # West gravity: with North, -splice inserts the gutter in the middle of each image
  magick -background '#d4d4d4' "${shots[@]}" -resize 400x -gravity West -splice 16x0 -gravity North +append "$out/contact-sheet.png"
  echo "contact sheet: $out/contact-sheet.png ($(magick identify -format '%wx%h' "$out/contact-sheet.png"))"
fi
exit $status
