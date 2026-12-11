"""Classical ControlNet-style maps for modeling against a reference image: measure, never generate.

    python tools/control_maps.py mlsd  <image> [--out segs.png]               straight segments (white on black)
    python tools/control_maps.py color <image> [--out grid.png] [--cell 48]   color grid (cell means)
    python tools/control_maps.py compare <ref> <render> [--boxes <piece>.regions.json] [--out-dir dir]

Maps (the Canny line map lives in tools/canny_lines.py):
- MLSD-like straight segments: Canny edge pixels grouped by direction into line-support regions (LSD idea) and kept
  when long and thin. Classes H (within 20 deg of horizontal), V (of vertical), O (oblique). Architecture reads in
  them: stair steps and courses (H), pillar and panel edges (V), joints, cornices. Per box: segment F1 (a reference
  segment pixel counts when a render segment of the same class runs within tol px) and H/V counts ref x render
  (a stair with 22 steps in the reference and 14 in the render shows here, not in the color).
- Color grid: mean CIELAB per cell, dE76 per cell; the heat map shows where the color is off with no hand-drawn
  region. Per box: dE and the mean dL*, da*, db* (render - reference: dL* > 0 = render too light).
- Parallel lines per box (rhythm): how many horizontal lines stack down it (stair steps, courses) and vertical
  lines stand side by side (pleats, glyph columns), reference x render.
- Multi-scale structure (Tile/blur): SSIM of L* at 64/128/256/512 px wide. Low only at fine scales = detail
  missing; low at coarse scales = masses, values or placement wrong.
tools/validate.py runs compare() on the match shot (realism_mode "match") and writes the tables into report.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canny_lines import canny, luminance  # noqa: E402

CLASS_RGB = {1: (255, 210, 60), 2: (80, 180, 255), 3: (230, 110, 230)}  # H, V, O


def to_lab(c: np.ndarray) -> np.ndarray:
    """sRGB in 0..1 (H, W, 3) -> CIELAB (H, W, 3), D65."""
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = lin @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


# ---------------------------------------------------------------- straight segments (MLSD-like)

def segments(gray: np.ndarray, sigma: float = 1.2, density: float = 0.16, min_len: float = 14.0,
             max_width: float = 1.3) -> list[tuple]:
    """Straight segments (x0, y0, x1, y1, class) from the Canny pixels grouped by direction. Two direction binnings
    offset by half a bin, so a line on a bin border is still found whole; overlapping duplicates are dropped."""
    edges = canny(gray, sigma, density)
    g = ndimage.gaussian_filter(gray, sigma)
    gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    direction = (np.rad2deg(np.arctan2(gy, gx)) + 90.0) % 180.0  # line runs across the gradient
    found = []
    nb = 8
    for off in (0.0, 180.0 / nb / 2):
        b = (((direction + off) % 180.0) // (180.0 / nb)).astype(int)
        for k in range(nb):
            lab, n = ndimage.label(edges & (b == k), structure=np.ones((3, 3)))
            for i, sl in enumerate(ndimage.find_objects(lab), 1):
                if sl is None:
                    continue
                ys, xs = np.nonzero(lab[sl] == i)
                if ys.size < min_len * 0.6:
                    continue
                pts = np.stack([xs + sl[1].start, ys + sl[0].start], 1).astype(np.float64)
                c = pts.mean(0)
                w, v = np.linalg.eigh(np.cov((pts - c).T))
                axis = v[:, 1]
                t = (pts - c) @ axis
                length = t.max() - t.min()
                if length < min_len or np.sqrt(max(w[0], 0.0)) > max_width or ys.size < 0.6 * length:
                    continue
                p0, p1 = c + axis * t.min(), c + axis * t.max()
                ang = np.rad2deg(np.arctan2(axis[1], axis[0])) % 180.0
                cls = 1 if min(ang, 180 - ang) <= 20 else 2 if abs(ang - 90) <= 20 else 3
                found.append((p0[0], p0[1], p1[0], p1[1], cls, length))
    found.sort(key=lambda s: -s[5])
    kept, occ = [], np.zeros(gray.shape, dtype=bool)
    for s in found:  # longest first; a segment mostly on pixels already taken is a duplicate
        m = Image.new("1", (gray.shape[1], gray.shape[0]))
        ImageDraw.Draw(m).line(s[:4], fill=1, width=3)
        m = np.asarray(m, dtype=bool)
        if (m & occ).sum() > 0.5 * m.sum():
            continue
        occ |= m
        kept.append(s[:5])
    return kept


def raster(segs: list[tuple], shape: tuple) -> np.ndarray:
    """Class map (0 = none, 1 H, 2 V, 3 O), 1 px wide."""
    im = Image.new("L", (shape[1], shape[0]))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, c in segs:
        d.line((x0, y0, x1, y1), fill=int(c), width=1)
    return np.asarray(im)


def segment_scores(ma: np.ndarray, mb: np.ndarray, tol: float = 3.0) -> dict:
    """Coverage/precision/F1 where a pixel matches only a segment of the same class within tol."""
    hit_a = hit_b = tot_a = tot_b = 0
    for c in (1, 2, 3):
        a, b = ma == c, mb == c
        tot_a, tot_b = tot_a + a.sum(), tot_b + b.sum()
        if a.any() and b.any():
            hit_a += (ndimage.distance_transform_edt(~b)[a] <= tol).sum()
            hit_b += (ndimage.distance_transform_edt(~a)[b] <= tol).sum()
    cov = hit_a / tot_a if tot_a else 0.0
    pre = hit_b / tot_b if tot_b else 0.0
    return {"coverage": float(cov), "precision": float(pre),
            "f1": float(2 * cov * pre / (cov + pre)) if cov + pre > 0 else 0.0}


def counts(segs: list[tuple], box) -> dict:
    x0, y0, x1, y1 = box
    inside = [s for s in segs if x0 <= (s[0] + s[2]) / 2 < x1 and y0 <= (s[1] + s[3]) / 2 < y1]
    return {"H": sum(s[4] == 1 for s in inside), "V": sum(s[4] == 2 for s in inside), "O": sum(s[4] == 3 for s in inside)}


def segments_image(segs: list[tuple], shape: tuple, base: Image.Image | None = None) -> Image.Image:
    im = (base.convert("L").convert("RGB").point(lambda v: v * 0.3) if base else Image.new("RGB", (shape[1], shape[0])))
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, c in segs:
        d.line((x0, y0, x1, y1), fill=CLASS_RGB[c], width=2)
    return im


def segments_overlay(ma: np.ndarray, mb: np.ndarray, tol: float = 3.0) -> Image.Image:
    """Red = reference segment with no same-class render segment near, green = the reverse, yellow = matched."""
    img = np.full(ma.shape + (3,), 18, dtype=np.uint8)
    for c in (1, 2, 3):
        a, b = ma == c, mb == c
        da = ndimage.distance_transform_edt(~a) if a.any() else np.full(a.shape, 1e9)
        db = ndimage.distance_transform_edt(~b) if b.any() else np.full(b.shape, 1e9)
        img[a & (db > tol)] = (235, 50, 50)
        img[b & (da > tol)] = (50, 220, 70)
        img[a & (db <= tol)] = (240, 215, 60)
        img[b & (da <= tol)] = (240, 215, 60)
    return Image.fromarray(img)


# ---------------------------------------------------------------- color grid

def cell_means(lab: np.ndarray, cell: int) -> np.ndarray:
    h, w = lab.shape[0] // cell, lab.shape[1] // cell
    return lab[:h * cell, :w * cell].reshape(h, cell, w, cell, 3).mean((1, 3))


def color_grid_image(lab_cells: np.ndarray, cell: int) -> Image.Image:
    """The T2I-color style map: each cell painted with its mean color."""
    from_lab = _lab_to_srgb(lab_cells)
    return Image.fromarray((from_lab * 255).astype(np.uint8)).resize(
        (lab_cells.shape[1] * cell, lab_cells.shape[0] * cell), Image.NEAREST)


def _lab_to_srgb(lab: np.ndarray) -> np.ndarray:
    fy = (lab[..., 0] + 16) / 116
    fx, fz = fy + lab[..., 1] / 500, fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f > 0.2069, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.95047, 1.0, 1.08883])
    lin = xyz @ np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]]).T
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)


def de_heatmap(ref_img: Image.Image, d: np.ndarray, cell: int, de_max: float) -> Image.Image:
    """Reference in grey, each cell tinted by its dE (green <= de_max/2, yellow <= de_max, orange <= 2 de_max, red
    above) and labelled with its largest axis error, render - reference: "L+8" = 8 lighter, "b-13" = less yellow,
    "a+6" = redder."""
    de = np.linalg.norm(d, axis=-1)
    base = np.asarray(ref_img.convert("L").convert("RGB"), dtype=np.float64) * 0.6
    steps = [(de_max / 2, (40, 200, 70)), (de_max, (235, 210, 40)), (2 * de_max, (240, 130, 30)), (1e9, (230, 40, 40))]
    col = np.zeros(de.shape + (3,))
    for lim, c in reversed(steps):
        col[de <= lim] = c
    over = np.kron(col, np.ones((cell, cell, 1)))
    h, w = over.shape[:2]
    base[:h, :w] = base[:h, :w] * 0.65 + over * 0.35
    img = Image.fromarray(base.astype(np.uint8))
    dr = ImageDraw.Draw(img)
    for j in range(de.shape[0]):
        for i in range(de.shape[1]):
            if de[j, i] > de_max / 2:
                k = int(np.argmax(np.abs(d[j, i])))
                dr.text((i * cell + 4, j * cell + cell // 2 - 6), f"{'Lab'[k]}{d[j, i, k]:+.0f}", fill=(255, 255, 255))
    return img


# ---------------------------------------------------------------- rhythm (repeated lines)

def rhythm(gray: np.ndarray, axis: str) -> int:
    """How many parallel lines cross the box: "H" = horizontal lines stacked down it (stair steps, wall courses,
    slab rows), "V" = vertical lines side by side (pleats, glyph columns). Peaks of the edge profile (mean |gradient|
    across the box) with prominence above 0.6 of its spread; counts survive perspective, where steps change spacing
    and an autocorrelation period does not."""
    from scipy.signal import find_peaks
    g = ndimage.gaussian_filter(gray, 1.0)
    prof = np.abs(ndimage.sobel(g, 0)).mean(1) if axis == "H" else np.abs(ndimage.sobel(g, 1)).mean(0)
    if prof.size < 8:
        return 0
    prof = prof - ndimage.uniform_filter1d(prof, 15)
    peaks, _ = find_peaks(prof, prominence=0.6 * prof.std(), distance=2)
    return int(peaks.size)


# ---------------------------------------------------------------- multi-scale structure

def _box_mean(x: np.ndarray, k: int) -> np.ndarray:
    s = np.pad(x, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return (s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)


def ssim(a: np.ndarray, b: np.ndarray, k: int = 7) -> float:
    c1, c2 = (0.01 * 100) ** 2, (0.03 * 100) ** 2
    ma, mb = _box_mean(a, k), _box_mean(b, k)
    va, vb = _box_mean(a * a, k) - ma * ma, _box_mean(b * b, k) - mb * mb
    cov = _box_mean(a * b, k) - ma * mb
    return float((((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))).mean())


def multiscale(ia: Image.Image, ib: Image.Image, widths=(64, 128, 256, 512)) -> dict:
    out = {}
    for w in widths:
        h = round(ia.height * w / ia.width)
        la = to_lab(np.asarray(ia.resize((w, h), Image.BILINEAR), dtype=np.float64) / 255.0)[..., 0]
        lb = to_lab(np.asarray(ib.resize((w, h), Image.BILINEAR), dtype=np.float64) / 255.0)[..., 0]
        out[w] = ssim(la, lb)
    return out


# ---------------------------------------------------------------- compare

def compare(ref: Path, render: Path, boxes: dict, out_dir: Path | None, cell: int = 48, de_max: float = 10.0,
            tol: float = 5.0) -> dict:
    """tol 5 px: segments are few and long, a 4-5 px offset (stela panel edge) zeroed them at 3 px."""
    ia = Image.open(ref).convert("RGB")
    ib = Image.open(render).convert("RGB").resize(ia.size, Image.BICUBIC)
    ga, gb = luminance(ia), luminance(ib)
    sa, sb = segments(ga), segments(gb)
    ma, mb = raster(sa, ga.shape), raster(sb, gb.shape)
    la = to_lab(np.asarray(ia, dtype=np.float64) / 255.0)
    lb = to_lab(np.asarray(ib, dtype=np.float64) / 255.0)
    ca, cb = cell_means(la, cell), cell_means(lb, cell)
    d = cb - ca
    de = np.linalg.norm(d, axis=-1)
    out = {"segments": segment_scores(ma, mb, tol), "counts": counts(sa, (0, 0, *ia.size)) | {},
           "counts_render": counts(sb, (0, 0, *ia.size)),
           "grid": {"median": float(np.median(de)), "p90": float(np.quantile(de, 0.9)),
                    "over": float((de > de_max).mean())},
           "ms_ssim": multiscale(ia, ib), "items": {}}
    for name, (x0, y0, x1, y1) in boxes.items():
        sc = segment_scores(ma[y0:y1, x0:x1], mb[y0:y1, x0:x1], tol)
        dd = (lb[y0:y1, x0:x1].reshape(-1, 3).mean(0) - la[y0:y1, x0:x1].reshape(-1, 3).mean(0))
        out["items"][name] = {"seg": sc, "ref": counts(sa, (x0, y0, x1, y1)), "render": counts(sb, (x0, y0, x1, y1)),
                              "de": float(np.linalg.norm(dd)), "dlab": [float(v) for v in dd],
                              "rhythm": {ax: (rhythm(ga[y0:y1, x0:x1], ax), rhythm(gb[y0:y1, x0:x1], ax))
                                         for ax in ("H", "V")}}
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        segments_image(sa, ga.shape, ia).save(out_dir / "segments_ref.png")
        segments_image(sb, gb.shape, ib).save(out_dir / "segments_render.png")
        segments_overlay(ma, mb, tol).save(out_dir / "segments_overlay.png")
        de_heatmap(ia, d, cell, de_max).save(out_dir / "color_grid_de.png")
        g = Image.new("RGB", (ia.width * 2 + 8, ia.height), (30, 30, 30))
        g.paste(color_grid_image(ca, cell), (0, 0))
        g.paste(color_grid_image(cb, cell), (ia.width + 8, 0))
        g.save(out_dir / "color_grid.png")
    return out


def report_lines(res: dict, de_max: float = 10.0) -> list[str]:
    """Markdown for report.md (also printed by the CLI)."""
    g, s, ms = res["grid"], res["segments"], res["ms_ssim"]
    r = ["| measure | value |", "|---|---|",
         f"| straight segments (MLSD-like F1, same class within 5 px) | {s['f1']:.2f} (coverage {s['coverage']:.2f}, "
         f"precision {s['precision']:.2f}) |",
         f"| segments H/V/O reference x render | {res['counts']['H']}/{res['counts']['V']}/{res['counts']['O']} x "
         f"{res['counts_render']['H']}/{res['counts_render']['V']}/{res['counts_render']['O']} |",
         f"| color grid dE (median, p90, cells > {de_max:g}) | {g['median']:.1f}, {g['p90']:.1f}, {100 * g['over']:.0f}% |",
         "| SSIM by scale (64/128/256/512 px) | " + " / ".join(f"{v:.2f}" for v in ms.values()) + " |", ""]
    if res["items"]:
        rh = lambda p: f"{p[0]}/{p[1]}"
        r += ["| item | segments F1 | H segments ref/render | V segments ref/render | parallel H lines ref/render | "
              "parallel V lines ref/render | dE | dL* da* db* (render - ref) |", "|---|---|---|---|---|---|---|---|"]
        for n, v in res["items"].items():
            r.append(f"| {n} | {v['seg']['f1']:.2f} | {v['ref']['H']}/{v['render']['H']} | {v['ref']['V']}/"
                     f"{v['render']['V']} | {rh(v['rhythm']['H'])} | {rh(v['rhythm']['V'])} | {v['de']:.1f} | "
                     f"{v['dlab'][0]:+.0f} {v['dlab'][1]:+.0f} {v['dlab'][2]:+.0f} |")
        r.append("")
    return r


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("mlsd")
    m.add_argument("image")
    m.add_argument("--out")
    c = sub.add_parser("color")
    c.add_argument("image")
    c.add_argument("--out")
    c.add_argument("--cell", type=int, default=48)
    k = sub.add_parser("compare")
    k.add_argument("ref")
    k.add_argument("render")
    k.add_argument("--boxes")
    k.add_argument("--out-dir")
    k.add_argument("--cell", type=int, default=48)
    k.add_argument("--de-max", type=float, default=10.0)
    a = ap.parse_args()
    if a.cmd == "mlsd":
        img = Image.open(a.image).convert("RGB")
        g = luminance(img)
        out = Path(a.out) if a.out else Path(a.image).with_name(Path(a.image).stem + "_mlsd.png")
        segs = segments(g)
        segments_image(segs, g.shape).save(out)
        print(out, f"{len(segs)} segments")
        return 0
    if a.cmd == "color":
        img = Image.open(a.image).convert("RGB")
        lab = to_lab(np.asarray(img, dtype=np.float64) / 255.0)
        out = Path(a.out) if a.out else Path(a.image).with_name(Path(a.image).stem + "_colorgrid.png")
        color_grid_image(cell_means(lab, a.cell), a.cell).save(out)
        print(out)
        return 0
    boxes = {}
    if a.boxes:
        spec = json.loads(Path(a.boxes).read_text(encoding="utf-8"))
        boxes = spec.get("items") or spec.get("figures") or {}
    res = compare(Path(a.ref), Path(a.render), boxes, Path(a.out_dir) if a.out_dir else None, a.cell, a.de_max)
    print("\n".join(report_lines(res, a.de_max)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
