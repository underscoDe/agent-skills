#!/usr/bin/env python3
"""Crop an extracted image to exactly what the mockup shows, at 2x.

Usage: python3 crop_visible.py <mockup-light.svg> <image id> <out.webp>
                               [--clip X Y W H] [--box N] [--scale 2] [--quality 82]

The raw file is read from raw/<id>.* next to the light SVG. Without --clip the crop is the
painted box; with it, the part of the box visible inside its container.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pattern import painted_boxes  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("svg")
    parser.add_argument("image_id")
    parser.add_argument("out")
    parser.add_argument("--clip", nargs=4, type=float, metavar=("X", "Y", "W", "H"), help="visible area in page px")
    parser.add_argument("--box", type=int, default=0, help="box index when the image is painted several times")
    parser.add_argument("--scale", type=float, default=2)
    parser.add_argument("--quality", type=int, default=82)
    args = parser.parse_args()

    svg_path = Path(args.svg)
    raws = sorted((svg_path.parent / "raw").glob(f"{args.image_id}.*"))
    if not raws:
        sys.exit(f"image brute introuvable : {svg_path.parent / 'raw' / args.image_id}.*")
    boxes = painted_boxes(svg_path.read_text(encoding="utf-8")).get(args.image_id, [])
    if len(boxes) <= args.box:
        sys.exit(f"{args.image_id} : {len(boxes)} boîte(s) peinte(s), --box {args.box} impossible")
    box = boxes[args.box]
    if box["rotate"] is not None:
        sys.exit(f"{args.image_id} : boîte tournée de {box['rotate']}° autour de son coin haut-gauche ; "
                 "garde l'image entière et reproduis la rotation en CSS (origin-top-left)")

    cx, cy, cw, ch = args.clip or (box["x"], box["y"], box["w"], box["h"])
    to_px = lambda x: ((x - box["x"]) / box["w"] - box["tx"]) / box["sx"]  # noqa: E731
    to_py = lambda y: ((y - box["y"]) / box["h"] - box["ty"]) / box["sy"]  # noqa: E731
    x0, x1, y0, y1 = to_px(cx), to_px(cx + cw), to_py(cy), to_py(cy + ch)
    geometry = f"{x1 - x0:.2f}x{y1 - y0:.2f}+{x0:.2f}+{y0:.2f}"
    size = f"{round(cw * args.scale)}x{round(ch * args.scale)}"
    subprocess.run(["magick", str(raws[0]), "-crop", geometry, "+repage", "-resize", f"{size}!",
                    "-quality", str(args.quality), args.out], check=True)
    print(f"{args.out} : {size} (zone {cw:g}×{ch:g}@{cx:g},{cy:g}, boîte {box['w']:g}×{box['h']:g}@{box['x']:g},{box['y']:g})")


if __name__ == "__main__":
    main()
