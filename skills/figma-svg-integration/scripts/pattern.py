"""How Figma paints raster images, shared by extract_images.py and crop_visible.py.

    <pattern patternContentUnits="objectBoundingBox"><use href="#image" transform="matrix(sx 0 0 sy tx ty)"/></pattern>
    <rect x y width height [transform="rotate(deg x y)"] fill="url(#pattern)"/>

maps an image pixel px to page_x = x + width * (sx * px + tx), and likewise for y.
"""
import re

PATTERN_USE = re.compile(r'<pattern\b[^>]*\bid="([^"]+)"[^>]*>\s*<use\b[^>]*?href="#([^"]+)"([^>]*)>', re.S)
PAINTED_RECT = re.compile(r'<rect\b([^>]*\bfill="url\(#([^)]+)\)"[^>]*)>', re.S)


def parse_transform(transform):
    """Returns (sx, sy, tx, ty) for matrix(...), translate(...) scale(...) or scale(...)."""
    if not transform:
        return 1.0, 1.0, 0.0, 0.0
    matrix = re.match(r"\s*matrix\(([^)]*)\)", transform)
    if matrix:
        a, _, _, d, e, f = (float(n) for n in matrix.group(1).replace(",", " ").split())
        return a, d, e, f
    translate = re.search(r"translate\(([^)]*)\)", transform)
    scale = re.search(r"scale\(([^)]*)\)", transform)
    t = [float(n) for n in translate.group(1).replace(",", " ").split()] if translate else [0.0]
    s = [float(n) for n in scale.group(1).replace(",", " ").split()] if scale else [1.0]
    return s[0], s[1] if len(s) > 1 else s[0], t[0], t[1] if len(t) > 1 else 0.0


def attr(tag, name):
    match = re.search(rf'\b{name}="(-?[\d.]+)"', tag)
    return float(match.group(1)) if match else None


def painted_boxes(svg):
    """Maps image id -> list of boxes painted with it, in document order.

    Each box: x, y, w, h (page px), rotate (degrees around x,y, or None) and the pattern
    matrix sx, sy, tx, ty (objectBoundingBox units).
    """
    patterns = {pattern: (image, parse_transform((re.search(r'transform="([^"]+)"', rest) or [None, None])[1]))
                for pattern, image, rest in PATTERN_USE.findall(svg)}
    boxes = {}
    for attrs, pattern in PAINTED_RECT.findall(svg):
        if pattern not in patterns:
            continue
        image, (sx, sy, tx, ty) = patterns[pattern]
        width, height = attr(attrs, "width"), attr(attrs, "height")
        if not width or not height:
            continue
        rotate = re.search(r'transform="rotate\((-?[\d.]+)', attrs)
        boxes.setdefault(image, []).append({
            "x": attr(attrs, "x") or 0.0, "y": attr(attrs, "y") or 0.0, "w": width, "h": height,
            "rotate": float(rotate.group(1)) if rotate else None,
            "sx": sx, "sy": sy, "tx": tx, "ty": ty,
        })
    return boxes


def is_cropped(box, natural_w, natural_h, tolerance=0.01):
    """True when the pattern shows only part of the image in the box (Figma "fill" crop)."""
    covered_w = box["sx"] * natural_w
    covered_h = box["sy"] * natural_h
    return (abs(box["tx"]) > tolerance or abs(box["ty"]) > tolerance
            or abs(covered_w - 1) > tolerance or abs(covered_h - 1) > tolerance)
