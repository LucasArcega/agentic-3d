"""Crop pairs for item-by-item review: one image per item with reference | render | line overlay, same box, enlarged,
with a lettered 3x3 grid so a reviewer can say WHERE a difference is (cell B2) instead of scoring the whole frame.

A reviewer shown the whole 1448 px frame cannot see a changed stela and repeats defects fixed rounds ago
(divine_triad, 2026-12-10); one crop pair per call is what it can actually compare.

    python tools/item_pairs.py <ref> <render> --boxes <regions>.json [--out-dir dir] [--item name] [--pad 0.08]
        [--side 640]

Boxes: the regions file's "items" (else "figures"), in reference pixels. Writes <out-dir>/<item>_pair.png. The line
overlay is cropped from whole-image Canny maps (tools/canny_lines.py): red = line only in the reference (missing
carving or edge), green = only in the render, yellow = both. tools/validate.py calls this for every shot with
"match" (folder <shot>_pairs/).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canny_lines import line_maps, overlay  # noqa: E402


def _grid(tile: Image.Image) -> Image.Image:
    d = ImageDraw.Draw(tile, "RGBA")
    w, h = tile.size
    for i in (1, 2):
        d.line([(w * i / 3, 0), (w * i / 3, h)], fill=(255, 255, 255, 70))
        d.line([(0, h * i / 3), (w, h * i / 3)], fill=(255, 255, 255, 70))
    for r in range(3):
        for c in range(3):
            d.text((c * w / 3 + 4, r * h / 3 + 3), "ABC"[c] + str(r + 1), fill=(255, 255, 255, 200))
    return tile


def pairs(ref: Path, render: Path, boxes: dict, out_dir: Path, pad: float = 0.08, side: int = 640,
          tol: float = 3.0, inner: dict | None = None) -> dict:
    """Write one <item>_pair.png per box; returns {item: path}. inner: see canny_lines.line_maps."""
    ia = Image.open(ref).convert("RGB")
    ib = Image.open(render).convert("RGB").resize(ia.size, Image.BICUBIC)
    ea, eb = line_maps(ia, ib, boxes, inner=inner)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, (x0, y0, x1, y1) in boxes.items():
        px, py = round((x1 - x0) * pad), round((y1 - y0) * pad)
        x0, y0, x1, y1 = max(0, x0 - px), max(0, y0 - py), min(ia.width, x1 + px), min(ia.height, y1 + py)
        f = side / max(x1 - x0, y1 - y0)
        size = (max(32, round((x1 - x0) * f)), max(32, round((y1 - y0) * f)))
        tiles = [ia.crop((x0, y0, x1, y1)).resize(size, Image.LANCZOS),
                 ib.crop((x0, y0, x1, y1)).resize(size, Image.LANCZOS),
                 overlay(ea[y0:y1, x0:x1], eb[y0:y1, x0:x1], tol).resize(size, Image.NEAREST)]
        sheet = Image.new("RGB", (size[0] * 3 + 16, size[1] + 22), (18, 18, 18))
        d = ImageDraw.Draw(sheet)
        for i, (label, t) in enumerate(zip(("reference", "render", "lines: red = missing, green = extra"), tiles)):
            sheet.paste(_grid(t), (i * (size[0] + 8), 22))
            d.text((i * (size[0] + 8) + 4, 5), f"{name}: {label}" if i == 0 else label, fill=(230, 230, 230))
        out[name] = out_dir / f"{name}_pair.png"
        sheet.save(out[name])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref")
    ap.add_argument("render")
    ap.add_argument("--boxes", required=True, help="regions .json (uses its \"items\", else \"figures\")")
    ap.add_argument("--out-dir", default="build/pairs")
    ap.add_argument("--item", help="only this item")
    ap.add_argument("--pad", type=float, default=0.08)
    ap.add_argument("--side", type=int, default=640)
    a = ap.parse_args()
    spec = json.loads(Path(a.boxes).read_text(encoding="utf-8"))
    boxes = spec.get("items") or spec.get("figures") or {}
    if a.item:
        boxes = {a.item: boxes[a.item]}
    for name, p in pairs(Path(a.ref), Path(a.render), boxes, Path(a.out_dir), a.pad, a.side).items():
        print(f"{name}: {p.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
