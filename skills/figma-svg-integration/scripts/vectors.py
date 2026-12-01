#!/usr/bin/env python3
"""List or extract the vector shapes lying entirely inside a region of a Figma SVG.

Usage: python3 vectors.py <mockup-light.svg> <x> <y> <w> <h> [--out icon.svg]

The output keeps Figma's absolute coordinates (viewBox on the shapes) and copies the
gradients they use. Shapes with a transform or relative path commands are skipped.
"""
import argparse
import re
import sys

SHAPE = re.compile(r"<(path|circle|rect|ellipse)\b([^>]*?)/?>", re.S)
NUM = re.compile(r"-?\d*\.?\d+(?:e-?\d+)?")
DROPPED_ATTRS = re.compile(r'\s(filter|mask|clip-path)="[^"]*"')


def bbox(tag, attrs):
    """Approximate bbox (x0, y0, x1, y1); None when it cannot be computed."""
    if "transform=" in attrs:
        return None
    if tag == "path":
        d_attr = re.search(r'\bd="([^"]+)"', attrs)
        if not d_attr:
            return None
        d = d_attr.group(1)
        xs, ys = [], []
        for cmd, args in re.findall(r"([MLHVCSQTAZmlhvcsqtaz])([^MLHVCSQTAZmlhvcsqtaz]*)", d):
            nums = [float(n) for n in NUM.findall(args)]
            if cmd == "H":
                xs += nums
            elif cmd == "V":
                ys += nums
            elif cmd == "A":  # end points only
                for i in range(0, len(nums) - 6, 7):
                    xs.append(nums[i + 5])
                    ys.append(nums[i + 6])
            elif cmd in "MLCSQT":
                xs += nums[0::2]
                ys += nums[1::2]
            elif cmd not in "zZ":
                return None  # relative commands
        return (min(xs), min(ys), max(xs), max(ys)) if xs and ys else None

    def get(name):
        match = re.search(rf'\b{name}="(-?[\d.]+)"', attrs)
        return float(match.group(1)) if match else 0.0

    if tag == "circle":
        return (get("cx") - get("r"), get("cy") - get("r"), get("cx") + get("r"), get("cy") + get("r"))
    if tag == "ellipse":
        return (get("cx") - get("rx"), get("cy") - get("ry"), get("cx") + get("rx"), get("cy") + get("ry"))
    return (get("x"), get("y"), get("x") + get("width"), get("y") + get("height"))


def referenced_defs(svg, attrs_list):
    """Returns the <linearGradient>/<radialGradient> definitions used by the kept shapes."""
    ids = {ref for attrs in attrs_list for ref in re.findall(r"url\(#([^)]+)\)", attrs)}
    defs = []
    for ref in sorted(ids):
        match = re.search(rf'<(linearGradient|radialGradient) id="{re.escape(ref)}".*?</\1>', svg, re.S)
        if match:
            defs.append(match.group(0))
    return defs


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("svg")
    for name in ("x", "y", "w", "h"):
        parser.add_argument(name, type=float)
    parser.add_argument("--out", help="write the shapes to a standalone SVG")
    args = parser.parse_args()

    svg = open(args.svg, encoding="utf-8").read()
    x0, y0, x1, y1 = args.x, args.y, args.x + args.w, args.y + args.h
    kept, skipped, box = [], 0, None
    for match in SHAPE.finditer(svg):
        tag, attrs = match.group(1), match.group(2)
        b = bbox(tag, attrs)
        if b is None:
            skipped += 1
            continue
        if b[0] < x0 or b[1] < y0 or b[2] > x1 or b[3] > y1:
            continue
        kept.append((tag, DROPPED_ATTRS.sub("", attrs), b))
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))

    if not args.out:
        for tag, attrs, b in kept:
            fill = (re.search(r'\bfill="([^"]+)"', attrs) or [None, "-"])[1]
            stroke = (re.search(r'\bstroke="([^"]+)"', attrs) or [None, ""])[1]
            print(f"{tag:7} {b[2] - b[0]:7.1f}×{b[3] - b[1]:<7.1f} @{b[0]:.1f},{b[1]:.1f}  fill={fill}{' stroke=' + stroke if stroke else ''}")
        print(f"{len(kept)} formes dans la zone ({skipped} formes ignorées dans le fichier : transform ou commandes relatives)")
        return
    if not kept:
        print("aucune forme entièrement dans la zone", file=sys.stderr)
        sys.exit(1)
    vx, vy, vw, vh = box[0], box[1], box[2] - box[0], box[3] - box[1]
    defs = referenced_defs(svg, [attrs for _, attrs, _ in kept])
    body = "\n".join(f"<{tag}{attrs}/>" for tag, attrs, _ in kept)
    defs_block = f"<defs>\n{chr(10).join(defs)}\n</defs>\n" if defs else ""
    with open(args.out, "w", encoding="utf-8") as out:
        out.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:g} {vy:g} {vw:g} {vh:g}" '
                  f'width="{vw:g}" height="{vh:g}" fill="none">\n{body}\n{defs_block}</svg>\n')
    print(f"{args.out} : {len(kept)} formes, {vw:g}×{vh:g} @{vx:g},{vy:g}" + (f", {len(defs)} dégradés" if defs else ""))


if __name__ == "__main__":
    main()
