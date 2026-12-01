#!/usr/bin/env python3
"""Render one region of the mockup to a PNG at 2x, for visuals not worth rebuilding in HTML.

Usage: python3 render_region.py <mockup-light.svg> <x> <y> <w> <h> <out.png> [--scale 2]
"""
import argparse
import os
import re
import subprocess
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("svg")
    for name in ("x", "y", "w", "h"):
        parser.add_argument(name, type=float)
    parser.add_argument("out")
    parser.add_argument("--scale", type=float, default=2)
    args = parser.parse_args()

    svg_path = Path(args.svg).resolve()
    svg = svg_path.read_text(encoding="utf-8")
    width, height = round(args.w * args.scale), round(args.h * args.scale)
    root = re.search(r"<svg\b[^>]*>", svg).group(0)
    new_root = re.sub(r'\s(width|height|viewBox)="[^"]*"', "", root)
    new_root = new_root.replace("<svg", f'<svg width="{width}" height="{height}" viewBox="{args.x:g} {args.y:g} {args.w:g} {args.h:g}"', 1)

    # Written next to the light SVG so its relative raw/ image paths still resolve
    fd, region = tempfile.mkstemp(suffix=".svg", dir=svg_path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            out.write(svg.replace(root, new_root, 1))
        env = {**os.environ, "W": str(width), "H": str(height)}
        subprocess.run(["node", str(Path(__file__).resolve().parent / "cdp.mjs"), region, args.out], check=True, env=env)
    finally:
        os.unlink(region)


if __name__ == "__main__":
    main()
