#!/usr/bin/env python3
"""Detect horizontal content bands in a full-page capture.

Usage: python3 bands.py <image> [--json] [--threshold 30] [--merge 3]

A band is a run of rows differing from the row background (pixel at x=2), so a
full-width image forms a single band.
"""
import argparse
import json
import subprocess
import sys

DEFAULT_THRESHOLD = 30  # summed RGB difference for a pixel to count as content
DEFAULT_MERGE = 3  # content rows separated by <= this many px belong to the same band
BG_X = 2  # background is sampled here
MARGIN = 4  # ignore the outermost columns (scrollbars, 1 px borders of the export)


def read_rgb(path):
    """Returns (width, height, raw RGB bytes) using ImageMagick."""
    size = subprocess.run(
        ["magick", "identify", "-format", "%w %h\n", path],
        check=True, capture_output=True, text=True,
    ).stdout.split("\n")[0]
    width, height = (int(v) for v in size.split())
    data = subprocess.run(
        ["magick", path, "-alpha", "remove", "-depth", "8", "rgb:-"],
        check=True, capture_output=True,
    ).stdout
    return width, height, data


def detect_bands(path, threshold=DEFAULT_THRESHOLD, merge=DEFAULT_MERGE):
    """Returns (bands, width, height); each band is a dict y0, y1, h, x0, x1."""
    width, height, data = read_rgb(path)
    stride = width * 3

    def differs(row, x, bg):
        i = x * 3
        return abs(row[i] - bg[0]) + abs(row[i + 1] - bg[1]) + abs(row[i + 2] - bg[2]) >= threshold

    bands, current = [], None
    for y in range(height):
        row = data[y * stride:(y + 1) * stride]
        bg = row[BG_X * 3:BG_X * 3 + 3]
        if row == bg * width:  # uniform row: fast path, no per-pixel scan
            continue
        x0 = next((x for x in range(MARGIN, width - MARGIN) if differs(row, x, bg)), None)
        if x0 is None:
            continue
        x1 = next(x for x in range(width - MARGIN - 1, x0 - 1, -1) if differs(row, x, bg))
        if current and y - current["y1"] <= merge:
            current.update(y1=y, x0=min(current["x0"], x0), x1=max(current["x1"], x1))
        else:
            if current:
                bands.append(current)
            current = {"y0": y, "y1": y, "x0": x0, "x1": x1}
    if current:
        bands.append(current)
    for band in bands:
        band["h"] = band["y1"] - band["y0"] + 1
    return bands, width, height


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("image")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--threshold", type=int, default=DEFAULT_THRESHOLD)
    parser.add_argument("--merge", type=int, default=DEFAULT_MERGE)
    args = parser.parse_args()

    bands, width, height = detect_bands(args.image, args.threshold, args.merge)
    if args.json:
        json.dump({"width": width, "height": height, "bands": bands}, sys.stdout)
        print()
        return
    previous_end = -1
    for band in bands:
        gap = band["y0"] - previous_end - 1
        print(f"y{band['y0']}-{band['y1']}  h{band['h']}  x{band['x0']}-{band['x1']}  (espace au-dessus {gap})")
        previous_end = band["y1"]
    print(f"{len(bands)} bandes, largeur {width}, hauteur totale {height}")


if __name__ == "__main__":
    main()
