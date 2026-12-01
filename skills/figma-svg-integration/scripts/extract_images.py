#!/usr/bin/env python3
"""Extract the base64 images of a Figma SVG export and convert them to WebP.

Usage: python3 extract_images.py <mockup.svg> <out_dir> [--quality 82] [--scale 2] [--max-width 1440]

Writes raw/ (decoded originals, duplicates once), <id>.webp (2x the displayed box, never
upscaled), mockup-light.svg (images pointing to raw/) and manifest.json (natural size,
displayed boxes with rotation and crop flags, weights, duplicates).
"""
import argparse
import base64
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pattern import is_cropped, painted_boxes  # noqa: E402

IMAGE_TAG = re.compile(r"<image\b[^>]*>", re.S)
DATA_HREF = re.compile(r'((?:xlink:)?href)="data:image/([\w+.-]+);base64,([^"]+)"')
ID_ATTR = re.compile(r'\bid="([^"]+)"')
EXTENSIONS = {"jpeg": "jpg", "svg+xml": "svg"}


def target_width(entry, scale, max_width):
    """Width covering every displayed box at <scale> in both dimensions (Figma crops like object-fit: cover)."""
    natural_w, natural_h = entry["natural"]
    if not entry["displayed"]:
        return max_width
    factor = max(max(box["w"] * scale / natural_w, box["h"] * scale / natural_h) for box in entry["displayed"])
    return round(natural_w * min(factor, 1))


def natural_size(path):
    """[width, height] of an image file, or None when ImageMagick cannot read it."""
    result = subprocess.run(["magick", "identify", "-format", "%w %h\n", str(path)],
                            capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip():
        return None
    return [int(float(v)) for v in result.stdout.split("\n")[0].split()]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("svg")
    parser.add_argument("out_dir")
    parser.add_argument("--quality", type=int, default=82)
    parser.add_argument("--scale", type=float, default=2, help="WebP width = scale x displayed width")
    parser.add_argument("--max-width", type=int, default=1440, help="cap when the displayed size is unknown")
    args = parser.parse_args()

    out = Path(args.out_dir)
    raw_dir = out / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    svg = Path(args.svg).read_text(encoding="utf-8")

    images, by_hash = [], {}

    def extract(tag_match):
        tag = tag_match.group(0)
        href = DATA_HREF.search(tag)
        if not href:
            return tag
        attr_name, fmt, b64 = href.groups()
        image_id = (ID_ATTR.search(tag) or [None, f"image{len(images)}"])[1]
        payload = base64.b64decode(b64)
        digest = hashlib.sha1(payload).hexdigest()
        if digest in by_hash:
            by_hash[digest]["duplicates"].append(image_id)
            source = by_hash[digest]["raw"]
        else:
            source = f"raw/{image_id}.{EXTENSIONS.get(fmt, fmt)}"
            (out / source).write_bytes(payload)
            entry = {"id": image_id, "raw": source, "format": fmt, "bytes_raw": len(payload), "duplicates": []}
            by_hash[digest] = entry
            images.append(entry)
        return tag.replace(href.group(0), f'{attr_name}="{source}"')

    light = IMAGE_TAG.sub(extract, svg)
    (out / "mockup-light.svg").write_text(light, encoding="utf-8")
    boxes = painted_boxes(light)

    for entry in images:
        entry["natural"] = natural_size(out / entry["raw"])
        if entry["natural"] is None:
            print(f"{entry['id']} : format illisible par ImageMagick, copié tel quel dans raw/", file=sys.stderr)
            entry["displayed"] = []
            continue
        entry["displayed"] = [
            {"x": round(box["x"]), "y": round(box["y"]), "w": round(box["w"]), "h": round(box["h"]),
             "rotate": box["rotate"], "cropped": is_cropped(box, *entry["natural"])}
            for image_id in [entry["id"], *entry["duplicates"]] for box in boxes.get(image_id, [])
        ]
        if entry["format"] == "svg+xml":
            continue
        target = target_width(entry, args.scale, args.max_width)
        webp = out / f"{entry['id']}.webp"
        subprocess.run(["magick", str(out / entry["raw"]), "-resize", f"{target}x>",
                        "-quality", str(args.quality), str(webp)], check=True)
        entry["webp"] = webp.name
        entry["webp_size"] = natural_size(webp)
        entry["bytes_webp"] = webp.stat().st_size

    (out / "manifest.json").write_text(json.dumps(images, indent=2), encoding="utf-8")

    total_raw = sum(e["bytes_raw"] for e in images)
    total_webp = sum(e.get("bytes_webp", 0) for e in images)
    for e in images:
        if e["natural"] is None:
            continue
        shown = ", ".join(
            f"{b['w']}×{b['h']}@{b['x']},{b['y']}"
            + (f" tournée {b['rotate']:g}°" if b["rotate"] is not None else "")
            + (" recadrée" if b["cropped"] else "")
            for b in e["displayed"]
        ) or "taille affichée inconnue"
        dup = f"  (+{len(e['duplicates'])} doublons)" if e["duplicates"] else ""
        webp = f"{e['webp']} {e['webp_size'][0]}×{e['webp_size'][1]} {e['bytes_webp'] // 1024} Ko" if "webp" in e else "vectoriel"
        print(f"{e['id']}: {e['natural'][0]}×{e['natural'][1]} {e['bytes_raw'] // 1024} Ko -> {webp} | affichée {shown}{dup}")
    flagged = [b for e in images for b in e["displayed"] if b["rotate"] is not None or b["cropped"]]
    if flagged:
        print("boîtes « recadrée » : crop_visible.py ; boîtes « tournée » : rotation CSS autour du coin haut-gauche")
    print(f"{len(images)} images uniques, {total_raw // 1024} Ko -> {total_webp // 1024} Ko en WebP q{args.quality}")
    print(f"SVG allégé : {out / 'mockup-light.svg'} ({(out / 'mockup-light.svg').stat().st_size // 1024} Ko)")
    if not images:
        print("aucune image base64 trouvée", file=sys.stderr)


if __name__ == "__main__":
    main()
