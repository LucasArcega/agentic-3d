"""Canny line maps for modeling against a reference image (the edge map ControlNet-Canny conditions on, used here
to measure, not to generate).

Lines = carving outlines, joints, steps, folds, silhouettes. The render matches the reference's structure when its
line map lands on the reference's: per box, coverage (reference lines the render has), precision (render lines the
reference has) and F1, with a tolerance of a few pixels.

    python tools/canny_lines.py edges <image> [--out lines.png] [--sigma 1.6] [--density 0.12]
    python tools/canny_lines.py compare <ref> <render> [--boxes <regions>.json] [--out-dir dir] [--tol 3]

`edges` writes the white-on-black map. `compare` resizes the render to the reference, scores the whole image and
each box of the regions file's "items" (or "figures"), and writes <out-dir>/lines_full.png (overlay: red = line
only in the reference = missing carving, green = only in the render = extra line such as texture streaks,
yellow = both) and lines_items.png (per item: reference lines | render lines | overlay).
Thresholds are automatic per image (fixed density of strong edges, whole image; boxes are crops of those maps), so
a render with less contrast than the reference still yields comparable maps; the blur `sigma` sets the smallest line kept (texture grain below it drops).
tools/validate.py uses this for the "Items" table of realism_mode "match".

Inner mode (match spec `"lines": "inner"`, CLI --inner; needs a flat backdrop, e.g. a model sheet in --clay): the
silhouette is left out and the threshold is taken per box from the edges inside the figure only. With a whole-image
threshold the figure outline against a light backdrop takes every strong-edge slot and the render map keeps no
inner line, so secondary form is not measured (Horus sheet: a wig visibly closer scored 0.27 -> 0.20; inner mode
0.37 -> 0.47), and one piece gaining lines moved the score of untouched pieces by +-0.05. The outline is stage 1's
job (silhouette IoU).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


def luminance(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.convert("RGB"), dtype=np.float64) / 255.0
    return a @ np.array([0.2126, 0.7152, 0.0722])


def figure_mask(img: Image.Image, tol: float = 40.0, erode: int = 4) -> np.ndarray:
    """Figure on a flat backdrop: farther than tol from the border's median colour, eroded so the outline is out."""
    a = np.asarray(img.convert("RGB"), dtype=np.float64)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    m = np.abs(a - np.median(border, axis=0)).max(axis=2) > tol
    return ndimage.binary_erosion(m, iterations=erode) if erode > 0 else m


def thinned(gray: np.ndarray, sigma: float = 1.6) -> np.ndarray:
    """Gradient magnitude after non-maximum suppression (0 where not a ridge)."""
    g = ndimage.gaussian_filter(gray, sigma)
    gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    mag = np.hypot(gx, gy)
    # non-maximum suppression along the gradient, direction quantized to 0/45/90/135 degrees
    ang = (np.rad2deg(np.arctan2(gy, gx)) + 180.0) % 180.0
    q = ((ang + 22.5) // 45).astype(int) % 4
    p = np.pad(mag, 1)
    h, w = mag.shape
    nb = {0: ((0, 1), (0, -1)), 1: ((1, 1), (-1, -1)), 2: ((1, 0), (-1, 0)), 3: ((1, -1), (-1, 1))}
    keep = np.zeros_like(mag, dtype=bool)
    for k, ((a0, a1), (b0, b1)) in nb.items():
        m = q == k
        n1 = p[1 + a0:1 + a0 + h, 1 + a1:1 + a1 + w]
        n2 = p[1 + b0:1 + b0 + h, 1 + b1:1 + b1 + w]
        keep |= m & (mag >= n1) & (mag >= n2)
    return np.where(keep, mag, 0.0)


def hysteresis(nms: np.ndarray, density: float = 0.12, low_ratio: float = 0.45) -> np.ndarray:
    """density: fraction of the thinned candidates kept as strong edges (auto threshold); weak edges
    (>= low_ratio * high) survive only when connected to a strong one."""
    cand = nms[nms > 1e-6]
    if cand.size == 0:
        return np.zeros(nms.shape, dtype=bool)
    high = np.quantile(cand, 1.0 - density)
    strong, weak = nms >= high, nms >= high * low_ratio
    lab, n = ndimage.label(weak, structure=np.ones((3, 3)))
    ok = np.zeros(n + 1, dtype=bool)
    ok[np.unique(lab[strong])] = True
    ok[0] = False
    return ok[lab]


def canny(gray: np.ndarray, sigma: float = 1.6, density: float = 0.12, low_ratio: float = 0.45) -> np.ndarray:
    """Binary line map (bool), threshold from the whole image."""
    return hysteresis(thinned(gray, sigma), density, low_ratio)


def line_maps(ia: Image.Image, ib: Image.Image, boxes: dict, sigma: float = 1.6, density: float = 0.12,
              inner: dict | None = None) -> tuple:
    """Line maps of reference and render (same size). inner = {"bg_tol": 40, "erode": 4} switches to inner mode:
    edges inside each image's own figure only, threshold per box (whole figure outside the boxes)."""
    if inner is None:
        return canny(luminance(ia), sigma, density), canny(luminance(ib), sigma, density)
    maps = []
    for img in (ia, ib):
        nms = np.where(figure_mask(img, inner.get("bg_tol", 40), inner.get("erode", 4)), thinned(luminance(img), sigma), 0.0)
        e = hysteresis(nms, density)
        for x0, y0, x1, y1 in boxes.values():
            e[y0:y1, x0:x1] = hysteresis(nms[y0:y1, x0:x1], density)
        maps.append(e)
    return tuple(maps)


def line_scores(ra: np.ndarray, rb: np.ndarray, tol: float = 3.0) -> dict:
    """coverage = reference lines within tol px of a render line; precision = the reverse; F1 of both."""
    da = ndimage.distance_transform_edt(~ra)
    db = ndimage.distance_transform_edt(~rb)
    cov = float((db[ra] <= tol).mean()) if ra.any() else 0.0
    pre = float((da[rb] <= tol).mean()) if rb.any() else 0.0
    f1 = 2 * cov * pre / (cov + pre) if cov + pre > 0 else 0.0
    return {"coverage": cov, "precision": pre, "f1": f1}


def best_shift(ea: np.ndarray, eb: np.ndarray, box, tol: float = 3.0, reach: int = 16) -> dict:
    """Where the render's lines would match best: the (dx, dy) in reference pixels to move the render content of the
    box (+x right, +y down) and the F1 it would then reach. A large gain from a small shift = place or scale the
    piece first; little gain = the lines themselves (carving, joints) are missing or extra."""
    x0, y0, x1, y1 = box
    h, w = ea.shape
    ra = ea[y0:y1, x0:x1]
    da = ndimage.distance_transform_edt(~ra)
    dbf = ndimage.distance_transform_edt(~eb)
    best = {"dx": 0, "dy": 0, "f1": -1.0}
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            sy0, sx0 = y0 - dy, x0 - dx
            if sy0 < 0 or sx0 < 0 or sy0 + (y1 - y0) > h or sx0 + (x1 - x0) > w:
                continue
            rb = eb[sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0]
            db = dbf[sy0:sy0 + y1 - y0, sx0:sx0 + x1 - x0]
            cov = float((db[ra] <= tol).mean()) if ra.any() else 0.0
            pre = float((da[rb] <= tol).mean()) if rb.any() else 0.0
            f1 = 2 * cov * pre / (cov + pre) if cov + pre > 0 else 0.0
            if f1 > best["f1"] + 1e-9 or (abs(f1 - best["f1"]) <= 1e-9 and abs(dx) + abs(dy) < abs(best["dx"]) + abs(best["dy"])):
                best = {"dx": dx, "dy": dy, "f1": f1}
    return best


def overlay(ra: np.ndarray, rb: np.ndarray, tol: float = 3.0) -> Image.Image:
    """Red = reference line with no render line near (missing), green = render line with no reference line near
    (extra), yellow = matched."""
    da = ndimage.distance_transform_edt(~ra)
    db = ndimage.distance_transform_edt(~rb)
    img = np.full(ra.shape + (3,), 18, dtype=np.uint8)
    img[ra & (db > tol)] = (235, 50, 50)
    img[rb & (da > tol)] = (50, 220, 70)
    img[ra & (db <= tol)] = (240, 215, 60)
    img[rb & (da <= tol)] = (240, 215, 60)
    return Image.fromarray(img)


def lines_image(m: np.ndarray) -> Image.Image:
    return Image.fromarray(np.where(m, 255, 0).astype(np.uint8)).convert("RGB")


def compare(ref: Path, render: Path, boxes: dict, out_dir: Path | None, sigma: float = 1.6, density: float = 0.12,
            tol: float = 3.0, inner: dict | None = None) -> dict:
    """Line scores for the whole image ("full") and per box (reference pixels). Boxes are crops of the whole-image
    maps: thresholds computed on a crop rise with the piece's own outline and drop its carving (the reference's
    stela ankh vanished at crop level, it is there in the whole-image map)."""
    ia = Image.open(ref).convert("RGB")
    ib = Image.open(render).convert("RGB").resize(ia.size, Image.BICUBIC)
    ea, eb = line_maps(ia, ib, boxes, sigma, density, inner)
    out = {"full": line_scores(ea, eb, tol)}
    tiles = []
    for name, (x0, y0, x1, y1) in boxes.items():
        ca, cb = ea[y0:y1, x0:x1], eb[y0:y1, x0:x1]
        out[name] = line_scores(ca, cb, tol)
        sh = best_shift(ea, eb, (x0, y0, x1, y1), tol)
        out[name].update({"shift": (sh["dx"], sh["dy"]), "f1_shifted": sh["f1"]})
        tiles.append((name, ca, cb))
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        overlay(ea, eb, tol).save(out_dir / "lines_full.png")
        if tiles:
            items_sheet(tiles, out, tol).save(out_dir / "lines_items.png")
    return out


def items_sheet(tiles: list, scores: dict, tol: float, bw: int = 360, bh: int = 300, pad: int = 6) -> Image.Image:
    """Per item: reference lines | render lines | overlay, two items per row."""
    rows = []
    for name, ca, cb in tiles:
        f = min(bw / ca.shape[1], bh / ca.shape[0])
        size = (max(1, round(ca.shape[1] * f)), max(1, round(ca.shape[0] * f)))
        row = Image.new("RGB", (3 * bw + 4 * pad, bh + 22), (40, 40, 40))
        for k, im in enumerate((lines_image(ca), lines_image(cb), overlay(ca, cb, tol))):
            row.paste(im.resize(size, Image.NEAREST if f >= 1 else Image.BILINEAR), (pad + k * (bw + pad), 20))
        s = scores[name]
        ImageDraw.Draw(row).text((pad, 4), f"{name}  lines F1 {s['f1']:.2f}  cov {s['coverage']:.2f}  prec "
                                 f"{s['precision']:.2f}  best move {s['shift']} px -> F1 {s['f1_shifted']:.2f}"
                                 "   (reference | render | red missing, green extra)",
                                 fill=(235, 235, 235))
        rows.append(row)
    cols = 2
    cw, rh = max(r.width for r in rows), max(r.height for r in rows)
    sheet = Image.new("RGB", (cw * cols, rh * ((len(rows) + cols - 1) // cols)), (40, 40, 40))
    for i, r in enumerate(rows):
        sheet.paste(r, ((i % cols) * cw, (i // cols) * rh))
    return sheet


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("edges")
    e.add_argument("image")
    e.add_argument("--out")
    c = sub.add_parser("compare")
    c.add_argument("ref")
    c.add_argument("render")
    c.add_argument("--boxes", help="regions .json (uses its \"items\", else \"figures\")")
    c.add_argument("--out-dir")
    c.add_argument("--tol", type=float, default=3.0)
    c.add_argument("--inner", action="store_true", help="inner mode: no silhouette, threshold per box (flat backdrop)")
    for p in (e, c):
        p.add_argument("--sigma", type=float, default=1.6)
        p.add_argument("--density", type=float, default=0.12)
    a = ap.parse_args()
    if a.cmd == "edges":
        img = Image.open(a.image)
        out = Path(a.out) if a.out else Path(a.image).with_name(Path(a.image).stem + "_lines.png")
        lines_image(canny(luminance(img), a.sigma, a.density)).save(out)
        print(out)
        return 0
    boxes = {}
    if a.boxes:
        spec = json.loads(Path(a.boxes).read_text(encoding="utf-8"))
        boxes = spec.get("items") or spec.get("figures") or {}
    res = compare(Path(a.ref), Path(a.render), boxes, Path(a.out_dir) if a.out_dir else None, a.sigma, a.density,
                  a.tol, {"bg_tol": spec.get("bg_tol", 40)} if a.inner and a.boxes else ({} if a.inner else None))
    print(f"{'item':16s} {'F1':>5s} {'cover':>6s} {'prec':>6s}  best move (dx, dy) px -> F1")
    for k, v in res.items():
        mv = f"  {str(v['shift']):>10s} -> {v['f1_shifted']:.2f}" if "shift" in v else ""
        print(f"{k:16s} {v['f1']:5.2f} {v['coverage']:6.2f} {v['precision']:6.2f}{mv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
