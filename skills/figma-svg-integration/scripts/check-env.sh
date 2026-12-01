#!/usr/bin/env bash
# Check the tools the skill needs. Usage: check-env.sh [dev server url]   (exit 1 if missing)
set -uo pipefail

here=$(cd "$(dirname "$0")" && pwd)
missing=()

if command -v node >/dev/null; then
  major=$(node -p 'process.versions.node.split(".")[0]')
  if [ "$major" -ge 22 ]; then echo "node $(node -v)"; else missing+=("Node >= 22 (trouvé $(node -v), WebSocket natif requis)"); fi
  if chrome=$(node "$here/cdp.mjs" --which 2>/dev/null); then echo "chrome $chrome"; else missing+=("Chrome/Chromium (ou CHROME=/chemin)"); fi
else
  missing+=("Node >= 22")
fi

if command -v python3 >/dev/null; then echo "$(python3 --version)"; else missing+=("Python 3"); fi

if command -v magick >/dev/null; then
  echo "$(magick -version | head -1 | cut -d' ' -f2-3)"
else
  missing+=("ImageMagick 7 (commande magick)")
fi

if [ $# -ge 1 ]; then
  if node -e 'fetch(process.argv[1], { signal: AbortSignal.timeout(10000) }).then(() => process.exit(0), () => process.exit(1))' "$1" 2>/dev/null; then
    echo "serveur de dev $1 : répond"
  else
    missing+=("serveur de dev joignable sur $1 (lancez-le)")
  fi
fi

if [ ${#missing[@]} -gt 0 ]; then
  printf 'MANQUANT : %s\n' "${missing[@]}" >&2
  exit 1
fi
echo "environnement OK"
