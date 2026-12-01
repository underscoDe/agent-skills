#!/usr/bin/env bash
# Self-test of the scripts on synthetic fixtures (no network, no project). Exit 0 if all pass.
set -uo pipefail

here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "${TMPDIR:-/tmp}/figma-svg-selftest-XXXXXX")
trap 'rm -rf "$work"' EXIT
pass=0
fail=0
check() { # check <label> <command...>
  local label=$1
  shift
  if "$@" >"$work/last.log" 2>&1; then
    echo "OK    $label"
    pass=$((pass + 1))
  else
    echo "ÉCHEC $label"
    sed 's/^/      /' "$work/last.log" | tail -15
    fail=$((fail + 1))
  fi
}

check "environnement (check-env.sh)" "$here/check-env.sh"

# --- Fixture: a Figma-like SVG, 800x500, three bands, one image embedded twice -----------
# Expected bands: y40-79 (header), y160-359 (image), y420-449 (text block)
magick -size 60x20 xc:'#d9480f' "$work/tile.png"
b64=$(base64 -w0 "$work/tile.png" 2>/dev/null || base64 -i "$work/tile.png" | tr -d '\n')
cat >"$work/mockup.svg" <<EOF
<svg width="800" height="500" viewBox="0 0 800 500" fill="none" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<rect width="800" height="500" fill="white"/>
<rect x="100" y="40" width="600" height="40" fill="#1E1E1E"/>
<rect x="100" y="160" width="600" height="200" fill="url(#pattern0_1_2)"/>
<rect x="100" y="420" width="300" height="30" fill="#3B82F6"/>
<defs>
<pattern id="pattern0_1_2" patternContentUnits="objectBoundingBox" width="1" height="1">
<use xlink:href="#image0_1_2" transform="scale(0.0166667 0.05)"/>
</pattern>
<image id="image0_1_2" width="60" height="20" preserveAspectRatio="none" xlink:href="data:image/png;base64,$b64"/>
<image id="image1_1_2" width="60" height="20" preserveAspectRatio="none" href="data:image/png;base64,$b64"/>
</defs>
</svg>
EOF

check "extraction : 1 image unique + 1 doublon, taille affichée 600×200" bash -c "
  python3 '$here/extract_images.py' '$work/mockup.svg' '$work/img' &&
  python3 -c '
import json, sys
m = json.load(open(\"$work/img/manifest.json\"))
assert len(m) == 1, m
assert m[0][\"duplicates\"] == [\"image1_1_2\"], m
assert m[0][\"displayed\"][0][\"w\"] == 600 and m[0][\"displayed\"][0][\"h\"] == 200, m
assert m[0][\"webp_size\"] == [60, 20], m  # never upscaled
' && test -s '$work/img/image0_1_2.webp' && ! grep -q 'base64' '$work/img/mockup-light.svg'"

check "capture du SVG allégé à 800 px (cdp.mjs)" bash -c "
  W=800 H=600 node '$here/cdp.mjs' '$work/img/mockup-light.svg' '$work/mockup.png' &&
  test \"\$(magick identify -format '%wx%h' '$work/mockup.png')\" = 800x500"

check "bandes attendues (bands.py)" bash -c "
  python3 '$here/bands.py' '$work/mockup.png' --json | python3 -c '
import json, sys
r = json.load(sys.stdin)
got = [(b[\"y0\"], b[\"y1\"]) for b in r[\"bands\"]]
assert got == [(40, 79), (160, 359), (420, 449)], got
assert r[\"height\"] == 500, r'"

# Page = mockup with 12 px inserted above the text block -> drift +12 from the 3rd band
magick "$work/mockup.png" -crop 800x400+0+0 +repage \( -size 800x12 xc:white \) \
  \( "$work/mockup.png" -crop 800x100+0+400 +repage \) -append "$work/page.png" 2>/dev/null
check "comparaison : écart +12 px localisé sur la 3ᵉ bande (compare.py)" bash -c "
  python3 '$here/compare.py' '$work/mockup.png' '$work/page.png' --json | python3 -c '
import json, sys
r = json.load(sys.stdin)
assert r[\"delta\"] == 12 and r[\"unmatched\"] == 0, r
drifts = [p[\"page\"][\"y0\"] - p[\"mockup\"][\"y0\"] for p in r[\"pairs\"]]
assert drifts == [0, 0, 12], drifts'"

check "comparaison : --brief, --region et --zoom (compare.py)" bash -c "
  out=\$(python3 '$here/compare.py' '$work/mockup.png' '$work/page.png' --brief) &&
  test \$(printf '%s\\n' \"\$out\" | grep -c '^y') -eq 1 &&
  python3 '$here/compare.py' '$work/mockup.png' '$work/page.png' --region 0 380 800 100 --json | python3 -c '
import json, sys
r = json.load(sys.stdin)
assert r[\"region\"] == [0, 380, 800, 100] and [p[\"page\"][\"y0\"] - p[\"mockup\"][\"y0\"] for p in r[\"pairs\"]] == [12], r' &&
  python3 '$here/compare.py' '$work/mockup.png' '$work/page.png' --zoom 100 400 300 80 >/dev/null &&
  test \"\$(magick identify -format '%wx%h' '$work/zoom-1.png')\" = 600x328"
check "paires : séparateur entre maquette et page, pas au milieu des images" bash -c "
  python3 '$here/compare.py' '$work/mockup.png' '$work/page.png' --pairs '$work/pairs' >/dev/null &&
  test \"\$(magick '$work/pairs/pair-00-y0.png' -format '%[hex:p{200,100}]' info:)\" != FF00FF &&
  test \"\$(magick '$work/pairs/pair-00-y0.png' -format '%[hex:p{403,100}]' info:)\" = FF00FF"

# --- Tall page: captured in chunks then stitched; a marker must land at the right y --------
cat >"$work/tall.html" <<'EOF'
<!doctype html><style>body{margin:0}</style>
<div style="height:16000px"></div><div style="height:20px;margin:0 100px;background:#111"></div><div style="height:980px"></div>
EOF
check "page de 17 000 px capturée par tranches, repère à y16000 (cdp.mjs + bands.py)" bash -c "
  W=800 node '$here/cdp.mjs' '$work/tall.html' '$work/tall.png' &&
  python3 '$here/bands.py' '$work/tall.png' --json | python3 -c '
import json, sys
r = json.load(sys.stdin)
assert r[\"height\"] == 17000, r[\"height\"]
assert [(b[\"y0\"], b[\"y1\"]) for b in r[\"bands\"]] == [(16000, 16019)], r[\"bands\"]'"

# --- Responsive: one page that overflows at 375 px, one that does not --------------------
cat >"$work/ok.html" <<'EOF'
<!doctype html><meta name="viewport" content="width=device-width"><style>body{margin:0}main{max-width:1280px;margin:auto;padding:16px}</style>
<main><h1>OK</h1><div style="overflow:hidden"><div style="width:2000px;height:20px;background:red"></div></div></main>
EOF
cat >"$work/ko.html" <<'EOF'
<!doctype html><meta name="viewport" content="width=device-width"><style>body{margin:0}</style>
<main><div id="trop-large" style="width:500px;height:20px;background:red"></div></main>
EOF
check "responsive : ok.html ne déborde pas, mais le contenu coupé par un overflow est signalé" bash -c "
  '$here/responsive.sh' '$work/ok.html' '$work/resp-ok' 375 1280 > '$work/ok.log' 2>&1 &&
  grep -q 'À VÉRIFIER' '$work/ok.log' && ! grep -q 'DÉBORDEMENT' '$work/ok.log'"
check "responsive : débordement détecté sur ko.html à 375 px" bash -c "
  ! '$here/responsive.sh' '$work/ko.html' '$work/resp-ko' 375 > '$work/ko.log' 2>&1 &&
  grep -q 'trop-large' '$work/ko.log' && test -s '$work/resp-ko/planche.png'"

# --- Figma image crops, rotations, vectors and region renders ------------------------------
# halves.png: left half red, right half blue. The pattern of rect A shows only the blue half
# (matrix tx = -1 with sx = 0.02); rect B is rotated 30°; the path uses a gradient.
magick -size 50x20 xc:'#ff0000' -size 50x20 xc:'#0000ff' +append "$work/halves.png"
magick -size 20x20 xc:'#00aa00' "$work/green.png"
halves=$(base64 -w0 "$work/halves.png" 2>/dev/null || base64 -i "$work/halves.png" | tr -d '\n')
green=$(base64 -w0 "$work/green.png" 2>/dev/null || base64 -i "$work/green.png" | tr -d '\n')
cat >"$work/figma.svg" <<EOF
<svg width="400" height="300" viewBox="0 0 400 300" fill="none" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
<rect width="400" height="300" fill="white"/>
<rect x="20" y="20" width="100" height="20" fill="url(#pattern0_9_9)"/>
<rect x="200" y="100" width="50" height="50" transform="rotate(30 200 100)" fill="url(#pattern1_9_9)"/>
<path d="M300 200H320V220H300Z" fill="url(#paint0_linear_9_9)"/>
<defs>
<pattern id="pattern0_9_9" patternContentUnits="objectBoundingBox" width="1" height="1">
<use xlink:href="#image0_9_9" transform="matrix(0.02 0 0 0.05 -1 0)"/>
</pattern>
<pattern id="pattern1_9_9" patternContentUnits="objectBoundingBox" width="1" height="1">
<use xlink:href="#image1_9_9" transform="scale(0.05)"/>
</pattern>
<linearGradient id="paint0_linear_9_9" x1="300" y1="200" x2="300" y2="220" gradientUnits="userSpaceOnUse">
<stop stop-color="#E7F9FD"/><stop offset="1" stop-color="#3897F0"/>
</linearGradient>
<image id="image0_9_9" width="100" height="20" xlink:href="data:image/png;base64,$halves"/>
<image id="image1_9_9" width="20" height="20" xlink:href="data:image/png;base64,$green"/>
</defs>
</svg>
EOF
python3 "$here/extract_images.py" "$work/figma.svg" "$work/fig" >"$work/fig.log" 2>&1
light="$work/fig/mockup-light.svg"

check "extraction : boîte recadrée et boîte tournée de 30° signalées" bash -c "
  python3 -c '
import json
m = {e[\"id\"]: e for e in json.load(open(\"$work/fig/manifest.json\"))}
assert m[\"image0_9_9\"][\"displayed\"][0][\"cropped\"] is True, m
assert m[\"image1_9_9\"][\"displayed\"][0][\"rotate\"] == 30.0, m
'"
check "crop_visible : seule la moitié bleue visible, en 2× (200×40)" bash -c "
  python3 '$here/crop_visible.py' '$light' image0_9_9 '$work/crop.png' &&
  test \"\$(magick identify -format '%wx%h' '$work/crop.png')\" = 200x40 &&
  test \"\$(magick '$work/crop.png' -scale 1x1\\! -format '%[fx:round(255*b)]' info:)\" -gt 240 &&
  python3 '$here/crop_visible.py' '$light' image0_9_9 '$work/crop-clip.png' --clip 20 20 50 20 &&
  test \"\$(magick identify -format '%wx%h' '$work/crop-clip.png')\" = 100x40"
check "crop_visible : refus explicite sur une boîte tournée" bash -c "
  ! python3 '$here/crop_visible.py' '$light' image1_9_9 '$work/rot.png' 2>'$work/rot.log' && grep -q 'tournée' '$work/rot.log'"
check "vectors : icône extraite avec son dégradé" bash -c "
  python3 '$here/vectors.py' '$light' 295 195 30 30 --out '$work/icon.svg' &&
  grep -q 'viewBox=\"300 200 20 20\"' '$work/icon.svg' && grep -q 'linearGradient id=\"paint0_linear_9_9\"' '$work/icon.svg'"
check "render_region : zone rendue en 2× (200×40, bleue)" bash -c "
  python3 '$here/render_region.py' '$light' 20 20 100 20 '$work/region.png' &&
  test \"\$(magick identify -format '%wx%h' '$work/region.png')\" = 200x40 &&
  test \"\$(magick '$work/region.png' -scale 1x1\\! -format '%[fx:round(255*b)]' info:)\" -gt 240"

# --- One-command phases: prepare.sh (phase 1) and check.sh (phase 4) ----------------------
check "prepare.sh : images, rendu, bandes, tranches, planche et couleurs" bash -c "
  '$here/prepare.sh' '$work/mockup.svg' '$work/prep' > '$work/prep.log' &&
  test \"\$(magick identify -format '%wx%h' '$work/prep/maquette.png')\" = 800x500 &&
  test -s '$work/prep/tranches/tranche-0.png' && test -s '$work/prep/planche-images.png' &&
  grep -q '1E1E1E' '$work/prep/couleurs.txt' && grep -q 'vectorisés' '$work/prep.log'"
check "check.sh : capture à la largeur de la maquette et comparaison sans écart" bash -c "
  cp '$work/mockup.png' '$work/prep/same.png' &&
  '$here/check.sh' '$work/prep/images/mockup-light.svg' '$work/prep' > '$work/check.log' &&
  grep -q 'écart total +0 px' '$work/check.log' && test -s '$work/prep/paires/pair-00-y0.png'"

# --- Stack detection ---------------------------------------------------------------------
mkdir -p "$work/app/public" "$work/app/src"
echo '{"scripts":{"dev":"vite --port 4000","lint":"eslint ."},"dependencies":{"react":"19.0.0"},"devDependencies":{"vite":"7.0.0","tailwindcss":"4.0.0","typescript":"5.8.0"}}' >"$work/app/package.json"
touch "$work/app/pnpm-lock.yaml" "$work/app/tsconfig.json"
echo '@import "tailwindcss";' >"$work/app/src/index.css"
check "détection de stack : vite + react + tailwind 4, pnpm, port 4000" bash -c "
  node '$here/detect-stack.mjs' '$work/app' | python3 -c '
import json, sys
r = json.load(sys.stdin)
assert (r[\"framework\"], r[\"ui\"], r[\"packageManager\"]) == (\"vite\", \"react\", \"pnpm\"), r
assert r[\"dev\"][\"port\"] == 4000 and r[\"staticDir\"] == \"public\", r
assert r[\"tailwind\"][\"cssEntry\"] == \"src/index.css\" and r[\"checks\"][\"prettier\"] is None, r
assert r[\"checks\"][\"typecheck\"] == \"pnpm exec tsc --noEmit\", r'"
echo '{"files":[],"references":[{"path":"./tsconfig.app.json"}]}' >"$work/app/tsconfig.json"
check "détection de stack : références TypeScript -> tsc -b --noEmit" bash -c "
  node '$here/detect-stack.mjs' '$work/app' | grep -q '\"typecheck\": \"pnpm exec tsc -b --noEmit\"'"

echo "$pass réussis, $fail échoués"
[ "$fail" -eq 0 ]
