#!/usr/bin/env bash
# Phase 4 in one command: capture the page at the mockup width, compare, write the pairs.
# Usage: check.sh <page url> <work_dir> [--full] [compare.py options: --region, --zoom...]
# Prints only the flagged rows unless --full. Needs <work_dir>/mockup.png (prepare.sh).
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: check.sh <page url> <work_dir> [compare.py options]" >&2
  exit 2
fi
url=$1
out=$2
shift 2
here=$(cd "$(dirname "$0")" && pwd)
[ -f "$out/mockup.png" ] || { echo "$out/mockup.png missing: run prepare.sh first" >&2; exit 2; }

brief=--brief
options=()
for arg in "$@"; do
  if [ "$arg" = --full ]; then brief=; else options+=("$arg"); fi
done

width=$(magick identify -format '%w' "$out/mockup.png")
W=$width node "$here/cdp.mjs" "$url" "$out/page.png"
python3 "$here/compare.py" "$out/mockup.png" "$out/page.png" --pairs "$out/pairs" $brief ${options[@]+"${options[@]}"}
