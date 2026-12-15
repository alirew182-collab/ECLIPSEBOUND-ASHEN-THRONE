"""Turn raw AI-generated images into game-ready assets.

Input:  tools/art/generated.tsv  (tab separated: asset_name, source_path, model, seed[, prompt])
        source_path is relative to the repository (raw generations live in tools/art/raw/)
        asset_name is "<kind>/<name>", kind is one of: portrait, sprite, bg, cg, ui
Output: assets/art/<kind>/<name>.png|.jpg and assets/art/manifest.json (provenance + license)

    python tools/art_pipeline.py            # process everything listed
    python tools/art_pipeline.py --check    # only report missing sources

Character images are generated on a plain white background; the background is removed by a
flood fill from the image border (so white areas enclosed by line art - eyes, clothes - stay).
"""
import csv
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "tools", "art", "generated.tsv")
OUT = os.path.join(ROOT, "assets", "art")

LICENSES = {
    "qwen-image": "Generated with Qwen-Image (Apache-2.0 model license); output owned by the project",
    "z-image-turbo": "Generated with Z-Image-Turbo (Apache-2.0 model license); output owned by the project",
    "animagine-xl-4.0": ("Generated locally with Animagine XL 4.0 (CreativeML Open RAIL++-M); output owned by the project, "
                         "used within the model's use restrictions"),
}
# target sizes (max height for cut-outs, exact size for backgrounds)
PORTRAIT_H = 680
SPRITE_H = 256
BG_SIZE = (1280, 720)


def remove_white_background(img, threshold=28):
    """Return RGBA image with the border-connected near-white region made transparent."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    marker = (255, 0, 255)
    work = rgb.copy()
    seeds = [(x, 0) for x in range(0, w, 16)] + [(x, h - 1) for x in range(0, w, 16)]
    seeds += [(0, y) for y in range(0, h, 16)] + [(w - 1, y) for y in range(0, h, 16)]
    for sx, sy in seeds:
        r, g, b = work.getpixel((sx, sy))
        if min(r, g, b) >= 255 - threshold:  # only start from white-ish pixels
            ImageDraw.floodfill(work, (sx, sy), marker, thresh=threshold)
    mask = Image.new("L", (w, h), 255)
    mpx, wpx = mask.load(), work.load()
    for y in range(h):
        for x in range(w):
            if wpx[x, y] == marker:
                mpx[x, y] = 0
    # soften the cut edge by one pixel to avoid a white halo
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out = rgb.convert("RGBA")
    out.putalpha(mask)
    return out


def trim(img):
    box = img.getbbox()
    return img.crop(box) if box else img


def fit_height(img, height):
    if img.height <= height:
        return img
    return img.resize((round(img.width * height / img.height), height), Image.LANCZOS)


def cover(img, size):
    tw, th = size
    scale = max(tw / img.width, th / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left, top = (img.width - tw) // 2, (img.height - th) // 2
    return img.crop((left, top, left + tw, top + th))


def read_manifest():
    rows = []
    if not os.path.exists(TSV):
        return rows
    with open(TSV, encoding="utf-8") as fh:
        for row in csv.reader(fh, delimiter="\t"):
            if row and not row[0].startswith("#"):
                rows.append({"name": row[0], "source": row[1], "model": row[2] if len(row) > 2 else "",
                             "seed": row[3] if len(row) > 3 else "", "prompt": row[4] if len(row) > 4 else ""})
    return rows


def _src(row):
    return row["source"] if os.path.isabs(row["source"]) else os.path.join(ROOT, row["source"])


def process(row):
    kind, name = row["name"].split("/", 1)
    img = Image.open(_src(row))
    os.makedirs(os.path.join(OUT, kind), exist_ok=True)
    if kind in ("bg", "cg"):
        path = os.path.join(OUT, kind, f"{name}.jpg")
        cover(img.convert("RGB"), BG_SIZE).save(path, quality=88, optimize=True)
    else:
        cut = trim(remove_white_background(img))
        cut = fit_height(cut, PORTRAIT_H if kind == "portrait" else SPRITE_H)
        path = os.path.join(OUT, kind, f"{name}.png")
        cut.save(path, optimize=True)
    return os.path.relpath(path, ROOT).replace("\\", "/")


def main():
    rows = read_manifest()
    missing = [r for r in rows if not os.path.exists(_src(r))]
    for r in missing:
        print("missing source:", r["name"], r["source"])
    if "--check" in sys.argv:
        sys.exit(1 if missing else 0)
    manifest = {}
    path = os.path.join(OUT, "manifest.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            manifest = json.load(fh)
    for r in rows:
        if r in missing:
            continue
        out = process(r)
        manifest[r["name"]] = {"file": out, "model": r["model"], "seed": r["seed"], "prompt": r["prompt"],
                               "license": LICENSES.get(r["model"], "UNKNOWN - review before release")}
        print("ok", r["name"], "->", out)
    os.makedirs(OUT, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(sorted(manifest.items())), fh, ensure_ascii=False, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    main()
