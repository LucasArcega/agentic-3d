"""Blockout gate: draw a creation plan's boxes from the plan camera over the reference image and measure, per model,
how well they land, BEFORE anything is modeled (stage 0 of .claude/rules/staged-match.md).

A wrong scale, a wrong camera or a colossus 35% too small costs nothing to fix here and every later round if it is
found after modeling, colour and lighting (divine_triad, 2026-12-10).

    python tools/plan_blockout.py <piece>.plano.json [--out-dir=build/blockout/<piece>] [--min-iou=0.85]
        [--max-skyline=0.04] [--no-sky]

Writes to the out dir:
  blockout.png        reference | blockout (grey boxes, far to near) | overlay (model hulls tinted on the reference)
  blockout.md         the tables below
Tables (also printed):
  per model   IoU of the box around the model's projected parts x the box around their "image_box"es, width and
              height ratio (projected / image) and centre shift in px. Gate: IoU >= --min-iou.
  skyline     per model that stands against the sky: highest point of the reference silhouette x highest point of
              the blockout in the model's columns (+ = blockout lower = model too short or too far). Gate: |diff|
              <= --max-skyline of the image height. "sky inside the boxes" above 30% = boxes too coarse for the
              figure (warning: split into primary masses). Needs a blue sky (b* < SKY_B of tools/validate.py); --no-sky or
              a reference without sky skips it.
Exit code 1 when a gate fails. The overlay still has to be looked at (plan-verifier or the session): boxes drawn on
the wrong thing score well against their own image boxes.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan_check import boxes, cam_basis, iou  # noqa: E402
from validate import SKY_B, to_lab  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PALETTE = [(230, 70, 60), (60, 170, 240), (90, 210, 90), (240, 190, 50), (190, 110, 230), (60, 210, 200),
           (240, 130, 60), (150, 150, 240), (220, 90, 160), (150, 200, 60)]


def hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Convex hull (monotone chain) of 2D points."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(reversed(pts))


def project(cam: dict, size_px, lo, hi):
    """Hull polygon of a box's corners in image px and its mean camera depth (None if behind the camera)."""
    c, r, u, f = cam_basis(cam)
    w, h = size_px
    fy = (h / 2) / math.tan(math.radians(cam["fov_v"]) / 2)
    pts, depth = [], []
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            for z in (lo[2], hi[2]):
                d = np.array([x, y, z]) - c
                zc = d @ f
                if zc < 0.1:
                    return None, 0.0
                pts.append((w / 2 + fy * (d @ r) / zc, h / 2 - fy * (d @ u) / zc))
                depth.append(zc)
    return hull(pts), float(np.mean(depth))


def bbox_union(bs):
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a.split("=", 1) if "=" in a else (a, "1") for a in sys.argv[1:] if a.startswith("--"))
    if len(args) != 1:
        sys.exit(__doc__)
    path = Path(args[0])
    plan = json.loads(path.read_text(encoding="utf-8"))
    piece = path.name.split(".")[0]
    out_dir = Path(opt.get("--out-dir", ROOT / "build" / "blockout" / piece))
    out_dir.mkdir(parents=True, exist_ok=True)
    min_iou, max_sky = float(opt.get("--min-iou", 0.85)), float(opt.get("--max-skyline", 0.04))

    ref = Image.open(path.parent / plan["image"]).convert("RGB")
    w, h = ref.size
    cam = plan["camera"]
    models: dict[str, dict] = {}
    drawn = []  # (depth, model, polygon)
    for p, (lo, hi) in boxes(plan["parts"]):
        poly, depth = project(cam, (w, h), lo, hi)
        if not poly or len(poly) < 3:
            continue
        m = models.setdefault(p.get("model") or piece, {"proj": [], "img": []})
        xs, ys = zip(*poly)
        if p.get("image_box"):  # compare like with like: only parts measured on the image
            m["proj"].append([min(xs), min(ys), max(xs), max(ys)])
            m["img"].append(p["image_box"])
        drawn.append((depth, p.get("model") or piece, poly))
    drawn.sort(key=lambda d: -d[0])
    color = {m: PALETTE[i % len(PALETTE)] for i, m in enumerate(sorted(models))}

    # images: grey blockout (far to near, lighter = nearer) and tinted overlay on the reference
    block = Image.new("RGB", (w, h), (150, 175, 205))
    ImageDraw.Draw(block).rectangle([0, h * 0.62, w, h], fill=(170, 150, 120))
    tint = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = {m: Image.new("L", (w, h), 0) for m in models}
    db, dt = ImageDraw.Draw(block), ImageDraw.Draw(tint)
    far, near = drawn[0][0], drawn[-1][0]
    for depth, m, poly in drawn:
        g = int(95 + 110 * (far - depth) / max(far - near, 1e-6))
        db.polygon(poly, fill=(g, g, g), outline=(40, 40, 40))
        dt.polygon(poly, fill=color[m] + (70,), outline=color[m] + (255,))
        ImageDraw.Draw(mask[m]).polygon(poly, fill=255)
    over = Image.alpha_composite(ref.convert("RGBA"), tint).convert("RGB")
    do = ImageDraw.Draw(over)

    lines = [f"# Blockout gate: {piece}", "", "| model | IoU | width | height | shift (dx, dy) px | gate |",
             "|---|---|---|---|---|---|"]
    failed, coarse = [], []
    for m in sorted(models):
        d = models[m]
        if not d["img"]:
            lines.append(f"| {m} | - | - | - | - | no image_box: not checked |")
            continue
        a, b = bbox_union(d["proj"]), bbox_union(d["img"])
        v = iou(a, b)
        rw, rh = (a[2] - a[0]) / max(b[2] - b[0], 1), (a[3] - a[1]) / max(b[3] - b[1], 1)
        dx, dy = (a[0] + a[2] - b[0] - b[2]) / 2, (a[1] + a[3] - b[1] - b[3]) / 2
        ok = v >= min_iou
        if not ok:
            failed.append(f"{m}: IoU {v:.2f} < {min_iou}")
        lines.append(f"| {m} | {v:.2f} | x{rw:.2f} | x{rh:.2f} | ({dx:+.0f}, {dy:+.0f}) | {'ok' if ok else 'FAIL'} |")
        do.rectangle(b, outline=(255, 255, 255))
        do.text((b[0] + 3, b[1] + 3), m, fill=(255, 255, 255))

    # skyline: top edge of the not-sky silhouette, reference x blockout, in the columns each model covers
    notsky = to_lab(np.asarray(ref, dtype=np.float64) / 255.0)[2] >= SKY_B
    if "--no-sky" not in opt and (~notsky[: h // 4]).mean() > 0.3:
        allm = np.zeros((h, w), bool)
        for m in models:
            allm |= np.asarray(mask[m]) > 0
        top_ref = np.where(notsky.any(0), notsky.argmax(0), h)
        top_blk = np.where(allm.any(0), allm.argmax(0), h)
        lines += ["", "| model | top: blockout - reference (px) | % of height | sky inside the boxes % | gate |",
                  "|---|---|---|---|---|"]
        for m in sorted(models):
            mm = np.asarray(mask[m]) > 0
            top_m = np.where(mm.any(0), mm.argmax(0), h)
            # columns where this model IS the blockout skyline and the reference has sky above it
            cols = mm.any(0) & (top_m <= top_blk) & (top_ref > 2) & (top_m > 2)
            # against the sky only if this model tops the blockout over most of its own width (a pedestal under a
            # bust, a terrace behind colossi: something else is the skyline there)
            if cols.sum() < 0.5 * mm.any(0).sum() or cols.sum() < 0.03 * w:
                continue
            # highest point of each (2nd percentile over the columns: one stray column does not decide)
            d = float(np.percentile(top_blk[cols], 2) - np.percentile(top_ref[cols], 2))
            empty = 100.0 * float((mm & ~notsky).sum()) / max(int(mm.sum()), 1)
            if abs(d) > 0.15 * h:  # the reference skyline there is another object
                continue
            ok = abs(d) <= max_sky * h
            if not ok:
                failed.append(f"{m}: top {d:+.0f} px ({'too low: short or far' if d > 0 else 'too high: tall or near'})")
            note = "ok" if ok else "FAIL"
            if empty > 30:
                note += "; boxes too coarse (split into head, torso, limbs)"
                coarse.append(m)
            lines.append(f"| {m} | {d:+.0f} | {100 * d / h:+.1f} | {empty:.0f} | {note} |")
        xs = np.arange(w)
        for x in xs[top_ref < h]:
            over.putpixel((int(x), int(min(top_ref[x], h - 1))), (255, 255, 255))
    else:
        lines += ["", "Skyline: skipped (no blue sky found in the reference, or --no-sky)."]

    sheet = Image.new("RGB", (w * 3 + 16, h + 22), (18, 18, 18))
    ds = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate((("reference", ref), ("blockout (plan boxes, plan camera)", block),
                                     ("overlay (white box = image_box, white line = reference skyline)", over))):
        sheet.paste(im, (i * (w + 8), 22))
        ds.text((i * (w + 8) + 4, 5), label, fill=(230, 230, 230))
    sheet.save(out_dir / "blockout.png")
    lines += ["", f"Sheet: `{(out_dir / 'blockout.png').as_posix()}`", "",
              "GATE: " + ("PASS" if not failed else "FAIL - " + "; ".join(failed))]
    if coarse:
        lines.append("WARN coarse boxes (more than 30% sky inside): " + ", ".join(coarse) + ". One box per primary mass "
                     "(head, crown, torso, each arm, legs/skirt) before modeling: a single box hides proportion errors.")
    (out_dir / "blockout.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
