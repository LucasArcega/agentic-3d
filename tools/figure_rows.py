"""Proportions of a figure measured on the reference: silhouette width row by row inside a box, reference x render,
as fractions of the figure's height. Feeds the figure's body spec (<figure>.body.json) and accessories with measured
ratios instead of human defaults: a stylized colossus has a bigger head and wider shoulders than the MPFB human, and
no muscle macro gets it there (divine_triad, 2026-12-10: 45-60% likeness in 4 attempts).

    python tools/figure_rows.py <ref> [<render>] --box x0,y0,x1,y1 [--rows 24] [--bg] [--tol 40]

The box (reference pixels) holds one figure against the sky (default: sky = blue, b* < SKY_B of tools/validate.py)
or against a flat backdrop (--bg: model sheets, studio shots). Without <render>, prints the reference table only
(use it while planning). Output:
  - per row (t = 0 top of the figure, 1 bottom of the box): width / figure height and centre offset / figure height,
    reference and render, and the ratio render / reference (x1.00 = same; x0.80 = render 20% too narrow there)
  - landmarks found on the reference profile: neck (narrowest row in the top 45%), head+crown height (top to neck),
    shoulders (widest row in the 30% below the neck); each as a fraction of the height, reference x render
Read it top-down: fix the height first (joints, scale), then the head group, then shoulders, then waist and hips.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import SKY_B, _bg_mask, to_lab  # noqa: E402


def mask_of(img: Image.Image, box, bg: bool, tol: float) -> np.ndarray:
    rgb = np.asarray(img, dtype=np.float64)
    m = _bg_mask(rgb, tol) if bg else to_lab(rgb / 255.0)[2] >= SKY_B
    x0, y0, x1, y1 = box
    return m[y0:y1, x0:x1]


def profile(m: np.ndarray, rows: int) -> dict:
    """Widths and centres per normalized row, from the figure's top row to the bottom of the box."""
    ys = np.where(m.any(1))[0]
    if not len(ys):
        return {}
    top, h = int(ys[0]), m.shape[0] - int(ys[0])
    w, c = np.zeros(rows), np.zeros(rows)
    for i in range(rows):
        band = m[top + i * h // rows: top + max((i + 1) * h // rows, i * h // rows + 1)]
        cols = np.where(band.mean(0) > 0.5)[0]
        if len(cols):
            w[i], c[i] = (cols[-1] - cols[0] + 1) / h, ((cols[0] + cols[-1]) / 2 - m.shape[1] / 2) / h
    return {"top": top, "height": h, "w": w, "c": c}


def landmarks(p: dict) -> dict:
    w, n = p["w"], len(p["w"])
    head_zone = max(3, round(0.45 * n))
    neck = 1 + int(np.argmin(w[1:head_zone]))
    below = w[neck: neck + max(2, round(0.30 * n))]
    sh = neck + int(np.argmax(below))
    return {"head+crown height": (neck + 0.5) / n, "neck width": float(w[neck]), "shoulder width": float(w[sh]),
            "shoulder row": (sh + 0.5) / n, "head width (widest above neck)": float(w[:neck].max()) if neck else 0.0}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref")
    ap.add_argument("render", nargs="?")
    ap.add_argument("--box", required=True, help="x0,y0,x1,y1 in reference pixels")
    ap.add_argument("--rows", type=int, default=24)
    ap.add_argument("--bg", action="store_true", help="flat backdrop instead of blue sky")
    ap.add_argument("--tol", type=float, default=40.0)
    a = ap.parse_args()
    box = [int(v) for v in a.box.split(",")]
    ia = Image.open(a.ref).convert("RGB")
    pa = profile(mask_of(ia, box, a.bg, a.tol), a.rows)
    if not pa:
        print("no figure found in the box (wrong box, or use --bg for a flat backdrop)")
        return 1
    pb = None
    if a.render:
        ib = Image.open(a.render).convert("RGB").resize(ia.size, Image.BICUBIC)
        pb = profile(mask_of(ib, box, a.bg, a.tol), a.rows)
    print(f"figure height: reference {pa['height']} px (top at y={box[1] + pa['top']})"
          + (f", render {pb['height']} px (top at y={box[1] + pb['top']}), x{pb['height'] / pa['height']:.2f}"
             if pb else ""))
    print("| t | ref width/H | ref centre/H |" + (" render width/H | render centre/H | width ratio |" if pb else ""))
    print("|---|---|---|" + ("---|---|---|" if pb else ""))
    for i in range(a.rows):
        row = f"| {(i + 0.5) / a.rows:.2f} | {pa['w'][i]:.3f} | {pa['c'][i]:+.3f} |"
        if pb:
            ratio = f"x{pb['w'][i] / pa['w'][i]:.2f}" if pa["w"][i] > 0 else "-"
            row += f" {pb['w'][i]:.3f} | {pb['c'][i]:+.3f} | {ratio} |"
        print(row)
    la, lb = landmarks(pa), landmarks(pb) if pb else None
    print("\n| landmark (fraction of height) | reference |" + (" render | ratio |" if lb else ""))
    print("|---|---|" + ("---|---|" if lb else ""))
    for k, v in la.items():
        print(f"| {k} | {v:.3f} |" + (f" {lb[k]:.3f} | x{lb[k] / v:.2f} |" if lb and v > 0 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
