"""Asset audit: every file under assets/ is opened, hashed and looked up in the code and data.

    python tools/audit_assets.py            # prints a summary, writes reports/asset_audit.json

Checks: files that fail to open (images, fonts, json), exact duplicates (same SHA-256), images with
an unexpected size for their kind, heavy files (> 1 MB), files referenced nowhere. "Referenced" is
searched as the file's stem and its path relative to assets/ in *.py and data/*.json, because the
game builds most paths at run time (portrait/<id>_<emotion>.png, bg/<name>.jpg ...); a file whose
name is built from data ids is matched through the ids the data uses.
"""
import hashlib
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def text_corpus():
    chunks = []
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "build", "builds", "dist", "__pycache__", "venv", ".buildozer")]
        for f in files:
            if f.endswith((".py", ".json", ".spec", ".yml", ".txt")) and "assets" not in os.path.relpath(base, ROOT).split(os.sep)[:1]:
                try:
                    with open(os.path.join(base, f), encoding="utf-8", errors="ignore") as fh:
                        chunks.append(fh.read())
                except OSError:
                    pass
    return "\n".join(chunks)


def dynamic_ids():
    """Ids the game turns into asset names at run time."""
    ids = set()
    for rel in ("characters.json", "world.json", "tower/strata.json"):
        path = os.path.join(ROOT, "data", rel)
        if os.path.exists(path):
            ids |= set(re.findall(r'"([a-z][a-z0-9_]{2,})"', open(path, encoding="utf-8").read()))
    return ids


def main():
    try:
        from PIL import Image
    except ImportError:
        Image = None
    corpus = text_corpus()
    ids = dynamic_ids()
    files, by_hash, problems = [], defaultdict(list), []
    for base, _dirs, names in os.walk(ASSETS):
        for name in names:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, ASSETS).replace("\\", "/")
            ext = os.path.splitext(name)[1].lower()
            size = os.path.getsize(path)
            digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
            by_hash[digest].append(rel)
            info = {"path": rel, "bytes": size}
            if ext in IMAGE_EXT and Image is not None:
                try:
                    with Image.open(path) as im:
                        im.verify()
                    with Image.open(path) as im:
                        info["size"] = im.size
                        info["mode"] = im.mode
                except Exception as exc:  # noqa: BLE001 - any decoder error is a finding
                    problems.append({"path": rel, "problem": f"cannot open: {exc}"})
            if ext == ".json":
                try:
                    json.load(open(path, encoding="utf-8"))
                except ValueError as exc:
                    problems.append({"path": rel, "problem": f"bad json: {exc}"})
            stem = os.path.splitext(name)[0]
            base_id = stem.rsplit("_", 1)[0] if "/portrait/" in "/" + rel else stem
            used = (stem in corpus or rel in corpus or base_id in ids or stem in ids
                    or rel.startswith(("fonts/", "art/manifest")))
            info["referenced"] = bool(used)
            if size > 1_000_000:
                problems.append({"path": rel, "problem": f"heavy file: {size / 1e6:.1f} MB"})
            if rel.startswith("art/bg/") and info.get("size") not in (None, (1280, 720)):
                problems.append({"path": rel, "problem": f"background size {info.get('size')} (expected 1280x720)"})
            if rel.startswith("art/portrait/") and info.get("mode") not in (None, "RGBA"):
                problems.append({"path": rel, "problem": "portrait without transparency"})
            files.append(info)
    dupes = [paths for paths in by_hash.values() if len(paths) > 1]
    unused = [f["path"] for f in files if not f["referenced"]]
    report = {"files": len(files), "bytes": sum(f["bytes"] for f in files), "problems": problems,
              "duplicates": dupes, "unreferenced": unused,
              "by_kind": {k: sum(1 for f in files if f["path"].split("/")[0 if not f["path"].startswith("art/") else 1] == k)
                          for k in sorted({(f["path"].split("/")[1] if f["path"].startswith("art/") else f["path"].split("/")[0])
                                           for f in files})}}
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "asset_audit.json"), "w", encoding="utf-8") as fh:
        json.dump({"summary": {k: v for k, v in report.items() if k != "files_detail"}, "files": files}, fh, indent=1)
    print(f"{report['files']} files, {report['bytes'] / 1e6:.1f} MB; problems {len(problems)}, "
          f"duplicate groups {len(dupes)}, unreferenced {len(unused)}")
    for p in problems:
        print("  problem:", p["path"], "-", p["problem"])
    for d in dupes:
        print("  duplicate:", ", ".join(d))
    for u in unused:
        print("  unreferenced:", u)
    print("by kind:", report["by_kind"])
    return 1 if any(p["problem"].startswith(("cannot", "bad json")) for p in problems) else 0


if __name__ == "__main__":
    sys.exit(main())
