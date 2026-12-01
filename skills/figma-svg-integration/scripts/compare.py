#!/usr/bin/env python3
"""Compare the content bands of the mockup render with those of the coded page.

Usage: python3 compare.py <mockup.png> <page.png> [--brief] [--pairs DIR] [--slice 1200]
                          [--region X Y W H] [--zoom X Y W H ...] [--json]

Bands are aligned on their heights (Needleman-Wunsch), so a missing or extra band does
not shift the whole table. Drift = page y0 - mockup y0.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bands import detect_bands  # noqa: E402

GAP_COST = 40  # cost of leaving a band unmatched, in px of height difference
TOLERANCE = 2  # px; differences above this are flagged
SEPARATOR = "#ff00ff"  # column between mockup and page in the pairs


def align(a, b):
    """Needleman-Wunsch on band heights; returns a list of (band_a | None, band_b | None)."""
    n, m = len(a), len(b)
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0] = i * GAP_COST
    for j in range(1, m + 1):
        cost[0][j] = j * GAP_COST
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            match = cost[i - 1][j - 1] + min(abs(a[i - 1]["h"] - b[j - 1]["h"]), 2 * GAP_COST)
            cost[i][j] = min(match, cost[i - 1][j] + GAP_COST, cost[i][j - 1] + GAP_COST)
    pairs, i, j = [], n, m
    while i or j:
        if i and j and cost[i][j] == cost[i - 1][j - 1] + min(abs(a[i - 1]["h"] - b[j - 1]["h"]), 2 * GAP_COST):
            pairs.append((a[i - 1], b[j - 1]))
            i, j = i - 1, j - 1
        elif i and cost[i][j] == cost[i - 1][j] + GAP_COST:
            pairs.append((a[i - 1], None))
            i -= 1
        else:
            pairs.append((None, b[j - 1]))
            j -= 1
    return pairs[::-1]


def annotate(pairs):
    """Returns one row per pair: (mockup band, page band, dh, drift, flag text)."""
    rows, previous_drift = [], 0
    for a, b in pairs:
        if not (a and b):
            rows.append((a, b, None, None, f"bande {'absente de la page' if a else 'en trop dans la page'}"))
            continue
        drift, dh = b["y0"] - a["y0"], b["h"] - a["h"]
        flag = "<-- hauteur" if abs(dh) > TOLERANCE else ""
        if abs(drift - previous_drift) > TOLERANCE:
            flag += f"{'  ' if flag else ''}<-- espace au-dessus {drift - previous_drift:+d}"
        previous_drift = drift
        rows.append((a, b, dh, drift, flag))
    return rows


def fmt(band):
    return f"y{band['y0']:>5}  h{band['h']:>4}  x{band['x0']}-{band['x1']}" if band else "—"


def image_size(path):
    out = subprocess.run(["magick", "identify", "-format", "%w %h\n", path],
                         check=True, capture_output=True, text=True).stdout.split("\n")[0]
    return tuple(int(v) for v in out.split())


def crop(image, x, y, w, h, out):
    subprocess.run(["magick", image, "-crop", f"{w}x{h}+{x}+{y}", "+repage", out], check=True)


def write_pairs(mockup, page, out_dir, slice_height, width, height):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("pair-*.png"):
        old.unlink()  # slices of a previous, longer page would otherwise linger
    written = []
    for index, y in enumerate(range(0, height, slice_height)):
        target = out / f"pair-{index:02d}-y{y}.png"
        subprocess.run([
            "magick",
            "(", mockup, "-crop", f"{width}x{slice_height}+0+{y}", "+repage", ")",
            "(", "-size", f"16x{slice_height}", f"xc:{SEPARATOR}", ")",
            "(", page, "-crop", f"{width}x{slice_height}+0+{y}", "+repage", ")",
            "-background", "white", "-gravity", "North", "+append", "-resize", "50%", "-depth", "8", str(target),
        ], check=True)
        written.append(str(target))
    return written


def write_zooms(mockup, page, zooms, out_dir):
    written = []
    for index, (x, y, w, h) in enumerate(zooms, start=1):
        target = Path(out_dir) / f"zoom-{index}.png"
        subprocess.run([
            "magick",
            "(", mockup, "-crop", f"{w}x{h}+{x}+{y}", "+repage", ")",
            "(", "-size", f"{w}x4", f"xc:{SEPARATOR}", ")",
            "(", page, "-crop", f"{w}x{h}+{x}+{y}", "+repage", ")",
            "-append", "-scale", "200%", "-depth", "8", str(target),
        ], check=True)
        written.append(str(target))
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mockup")
    parser.add_argument("page")
    parser.add_argument("--brief", action="store_true", help="only flagged rows and the summary")
    parser.add_argument("--pairs", metavar="DIR", help="write mockup | page slices to DIR")
    parser.add_argument("--slice", type=int, default=1200)
    parser.add_argument("--region", nargs=4, type=int, metavar=("X", "Y", "W", "H"),
                        help="compare only this rectangle (y relative to it)")
    parser.add_argument("--zoom", nargs=4, type=int, action="append", metavar=("X", "Y", "W", "H"), default=[],
                        help="write zoom-N.png next to the page: mockup above page, 2x (repeatable)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        mockup, page = args.mockup, args.page
        if args.region:
            mockup, page = f"{tmp}/mockup-region.png", f"{tmp}/page-region.png"
            crop(args.mockup, *args.region, mockup)
            crop(args.page, *args.region, page)
        bands_a, width_a, height_a = detect_bands(mockup)
        bands_b, width_b, height_b = detect_bands(page)

    rows = annotate(align(bands_a, bands_b))
    delta = height_b - height_a
    summary = {
        "mockup_height": height_a, "page_height": height_b, "delta": delta,
        "delta_percent": round(100 * delta / height_a, 2) if height_a else None,
        "bands_mockup": len(bands_a), "bands_page": len(bands_b),
        "unmatched": sum(1 for a, b, *_ in rows if not a or not b),
        "flagged": sum(1 for _, _, dh, _, _ in rows if dh is not None and abs(dh) > TOLERANCE),
    }
    if args.region:
        summary["region"] = args.region

    if args.json:
        summary["pairs"] = [{"mockup": a, "page": b} for a, b, *_ in rows]
    else:
        if width_a != width_b:
            print(f"attention : largeurs différentes (maquette {width_a}, page {width_b})")
        if args.region:
            print("zone {2}×{3}@{0},{1} : y relatifs à la zone".format(*args.region))
        print(f"{'maquette':<32}| {'page':<32}| Δh    dérive")
        for a, b, dh, drift, flag in rows:
            if args.brief and not flag:
                continue
            if dh is None:
                print(f"{fmt(a):<32}| {fmt(b):<32}|  {flag}")
            else:
                print(f"{fmt(a):<32}| {fmt(b):<32}| {dh:+5d} {drift:+6d}{'  ' + flag if flag else ''}")
        if not args.region:
            print(f"hauteur maquette {height_a}, page {height_b} : écart total {delta:+d} px ({summary['delta_percent']} %)")
        print(f"{summary['flagged']} bandes de hauteur différente, {summary['unmatched']} bandes non appariées")
        if not args.region and summary["delta_percent"] is not None and abs(summary["delta_percent"]) > 1:
            print("écart > 1 % : erreur de structure probable (section manquante, image mal dimensionnée, police)")

    if args.pairs:
        (wa, ha), (wb, hb) = image_size(args.mockup), image_size(args.page)
        summary["pair_files"] = write_pairs(args.mockup, args.page, args.pairs, args.slice, max(wa, wb), max(ha, hb))
        if not args.json:
            print(f"{len(summary['pair_files'])} paires maquette | page dans {args.pairs}")
    if args.zoom:
        summary["zoom_files"] = write_zooms(args.mockup, args.page, args.zoom, Path(args.page).parent)
        if not args.json:
            print("zooms (maquette au-dessus, page en dessous) : " + ", ".join(summary["zoom_files"]))
    if args.json:
        json.dump(summary, sys.stdout)
        print()


if __name__ == "__main__":
    main()
