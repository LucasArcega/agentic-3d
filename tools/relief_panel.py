"""Carved relief panel: one surface's unique carving (glyphs, procession frieze, panel frames) as real displaced
geometry, from a height field. The detail channel for what CSG parts and tiling triplanar textures cannot carry
(stage 3, "carving", of .claude/rules/staged-match.md).

    python tools/relief_panel.py <panel>.relief.json [--preview-only]

Writes <out>.glb (a displaced sheet with a skirt sunk into the wall, in the scene's coordinates, material named for
MaterialLibrary) and <out>.height.png (preview: mid grey = wall face, dark = carved in, light = raised). Prints the
triangle count and the Sculta AABB. The scene instantiates the .glb at the origin next to the Sculta models, with
MaterialLibrary.apply and WITHOUT ArchDetail (the sheet is already dense). The wall behind stays in the .sculta: the
panel sits `offset` in front of it.

Spec (Sculta coordinates, metres, Z-up, front = -y):
  {
    "out": "projetos/<p>/gerado/<panel>_relief",     path without extension, relative to the repo root
    "material": "sandstone",
    "size": [w, h],                 panel width and height in metres
    "at": [x, y, z],                centre of the panel face
    "yaw": 0, "tilt": 0,            degrees: yaw 0 faces -y (the front), +90 faces -x... (turns about Z, from above
                                    counter-clockwise); tilt leans the top backwards (battered walls)
    "depth": 0.12,                  metres for height 1.0 (carving of the source goes to -depth)
    "offset": 0.02, "skirt": 0.08,  face stands `offset` proud of the wall; border drops `skirt` behind the face
    "cell": 0.03, "max_tris": 60000,   grid cell in metres (raised automatically to respect max_tris)
    "soft": 1.0,                    blur of the height field in cells (chamfers the carving edges)
    "source": {                     optional: carve what the reference image shows on this surface
      "image": "projetos/<p>/modelos/<piece>.ref.png",
      "quad": [[x, y] x 4],         the panel's corners in image px: top-left, top-right, bottom-right, bottom-left
      "lines": 1.0,                 grooves along the Canny lines of the rectified crop (weight, in `depth`s)
      "line_width": 0.03,           groove half-width in metres
      "luminance": 0.0,             band-passed brightness as height (dark = in); only for evenly lit references
      "sigma": 1.4, "density": 0.14     Canny blur and edge density (tools/canny_lines.py)
    },
    "shapes": [                     optional: authored glyphs, panel metres from the centre (u right, v up)
      {"shape": "rect", "at": [u, v], "size": [w, h], "h": -0.5, "border": 0.05},   border: outline only
      {"shape": "disc", "at": [u, v], "r": 0.3, "h": 0.5},
      {"shape": "ankh", "at": [u, v], "height": 1.2, "h": 0.6},
      {"shape": "bars", "at": [u, v], "size": [w, h], "n": 7, "axis": "v", "h": -0.4}   glyph columns / registers
      {"shape": "poly", "points": [[u, v], ...], "h": 0.9, "round": 0.2, "base": 0}   raised figure: smooth closed
                                    outline, pillow-rounded over `round` metres from its edge, on top of `base`
      {"shape": "line", "points": [[u, v], ...], "width": 0.05, "h": 0.5}             raised stem, tail, contour
                                    poly and line keep the highest surface; "mirror": true repeats them at -u
    ]
  }
`h` is in units of `depth` (negative = carved in, positive = raised). Under a frontal sun a relief below ~0.1 m
disappears at colossal scale: raised >= 0.2 m, or carved with a darker recessed material behind.
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canny_lines import canny, luminance  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    """3x3 matrix mapping src points (4x2) to dst points (4x2)."""
    rows = []
    for (x, y), (u, v) in zip(src, dst):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    return np.linalg.svd(np.array(rows, float))[2][-1].reshape(3, 3)


def rectify(img: Image.Image, quad, nu: int, nv: int) -> np.ndarray:
    """Luminance of the image region inside quad (TL, TR, BR, BL), resampled to nv x nu (row 0 = top)."""
    hm = homography(np.array([[0, 0], [nu - 1, 0], [nu - 1, nv - 1], [0, nv - 1]], float), np.array(quad, float))
    uu, vv = np.meshgrid(np.arange(nu, dtype=float), np.arange(nv, dtype=float))
    p = hm @ np.stack([uu.ravel(), vv.ravel(), np.ones(nu * nv)])
    x, y = p[0] / p[2], p[1] / p[2]
    return ndimage.map_coordinates(luminance(img), [y, x], order=1, mode="nearest").reshape(nv, nu)


def from_source(src: dict, nu: int, nv: int, cell: float) -> np.ndarray:
    k = 2  # rectify at twice the grid so thin lines survive
    lum = rectify(Image.open(ROOT / src["image"]).convert("RGB"), src["quad"], nu * k, nv * k)
    h = np.zeros_like(lum)
    if src.get("lines", 1.0):
        edges = canny(lum, src.get("sigma", 1.4), src.get("density", 0.14))
        dist = ndimage.distance_transform_edt(~edges) * cell / k
        h -= src.get("lines", 1.0) * np.exp(-(dist / src.get("line_width", 0.03)) ** 2)
    if src.get("luminance", 0.0):
        band = ndimage.gaussian_filter(lum, 1.5 * k) - ndimage.gaussian_filter(lum, 12.0 * k)
        h += src["luminance"] * np.clip(band / (2.0 * band.std() + 1e-9), -1, 1)
    return h.reshape(nv, k, nu, k).mean((1, 3))


def raise_figure(out: np.ndarray, s: dict, sign: int, w: float, hgt: float) -> None:
    """poly / line of from_shapes, drawn at 4x the grid and merged into out by maximum."""
    nv, nu = out.shape
    k = 4
    closed = s["shape"] == "poly"
    p = np.array(s["points"], float) * (sign, 1)
    if s.get("smooth", True) and len(p) > 2:  # Catmull-Rom through the points
        q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([p[:1], p, p[-1:]])
        t = np.linspace(0, 1, 8, endpoint=False)[:, None]
        p = np.vstack([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2
                              + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
                      + ([] if closed else [p[-1:]]))
    px = [((x + w / 2) / w * nu * k, (hgt / 2 - y) / hgt * nv * k) for x, y in p]
    im = Image.new("L", (nu * k, nv * k))
    draw = ImageDraw.Draw(im)
    if closed:
        draw.polygon(px, fill=1)
        edge = s.get("round", 0.1)
    else:
        edge = s["width"] / 2
        draw.line(px, fill=1, width=max(1, round(s["width"] / w * nu * k)), joint="curve")
    d = ndimage.distance_transform_edt(np.array(im)) * w / (nu * k)
    t = np.clip(d / edge, 0, 1)
    h = np.where(d > 0, s.get("base", 0.0) + s.get("h", 0.5) * np.sqrt(1 - (1 - t) ** 2), 0)
    np.maximum(out, h.reshape(nv, k, nu, k).mean((1, 3)), out=out)


def from_shapes(shapes: list, nu: int, nv: int, w: float, hgt: float) -> np.ndarray:
    u = (np.arange(nu) + 0.5) / nu * w - w / 2
    v = hgt / 2 - (np.arange(nv) + 0.5) / nv * hgt
    uu, vv = np.meshgrid(u, v)
    out = np.zeros((nv, nu))
    for s in shapes:
        if s["shape"] in ("poly", "line"):
            for sign in ((1, -1) if s.get("mirror") else (1,)):
                raise_figure(out, s, sign, w, hgt)
            continue
        du, dv = uu - s["at"][0], vv - s["at"][1]
        kind = s["shape"]
        if kind == "rect":
            sw, sh = s["size"]
            m = (np.abs(du) <= sw / 2) & (np.abs(dv) <= sh / 2)
            if s.get("border"):
                b = s["border"]
                m &= ~((np.abs(du) <= sw / 2 - b) & (np.abs(dv) <= sh / 2 - b))
        elif kind == "disc":
            m = du ** 2 + dv ** 2 <= s["r"] ** 2
        elif kind == "ankh":  # loop on top, crossbar, tapered stem; height = total
            t = s["height"]
            loop = (((du / (0.19 * t)) ** 2 + ((dv - 0.27 * t) / (0.23 * t)) ** 2 <= 1)
                    & ((du / (0.09 * t)) ** 2 + ((dv - 0.29 * t) / (0.13 * t)) ** 2 > 1))
            bar = (np.abs(du) <= 0.30 * t) & (np.abs(dv - 0.02 * t) <= 0.045 * t)
            stem = (dv <= 0.02 * t) & (dv >= -0.5 * t) & (np.abs(du) <= 0.05 * t + 0.06 * (0.02 * t - dv))
            m = loop | bar | stem
        elif kind == "bars":
            sw, sh = s["size"]
            n = s.get("n", 5)
            inside = (np.abs(du) <= sw / 2) & (np.abs(dv) <= sh / 2)
            a, span = (du, sw) if s.get("axis", "v") == "v" else (dv, sh)
            m = inside & (((a + span / 2) / span * n) % 1.0 > 0.72)  # n thin grooves between n fields
        else:
            raise ValueError(f"unknown shape {kind}")
        out[m] = s.get("h", -0.5)
    return out


def write_glb(path: Path, pos: np.ndarray, nrm: np.ndarray, idx: np.ndarray, material: str) -> None:
    pos, nrm, idx = pos.astype("<f4"), nrm.astype("<f4"), idx.astype("<u4")
    blobs = [pos.tobytes(), nrm.tobytes(), idx.tobytes()]
    views, off = [], 0
    for b, target in zip(blobs, (34962, 34962, 34963)):
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": target})
        off += len(b)
    gltf = {
        "asset": {"version": "2.0", "generator": "tools/relief_panel.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": path.stem}],
        "materials": [{"name": material}],
        "meshes": [{"name": path.stem, "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2,
                                                       "material": 0}]}],
        "buffers": [{"byteLength": off}], "bufferViews": views,
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": len(pos), "type": "VEC3",
             "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
            {"bufferView": 1, "componentType": 5126, "count": len(nrm), "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": idx.size, "type": "SCALAR"}],
    }
    js = json.dumps(gltf).encode()
    js += b" " * (-len(js) % 4)
    bin_ = b"".join(blobs)
    bin_ += b"\0" * (-len(bin_) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942) + bin_)


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    spec = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    w, hgt = spec["size"]
    cell = spec.get("cell", 0.03)
    max_tris = spec.get("max_tris", 60000)
    cell = max(cell, math.sqrt(2.0 * w * hgt / (0.94 * max_tris)))  # 6% left for the skirt ring
    nu, nv = max(2, round(w / cell)), max(2, round(hgt / cell))
    cell = w / nu

    h = np.zeros((nv, nu))
    if spec.get("source"):
        h += from_source(spec["source"], nu, nv, cell)
    if spec.get("shapes"):
        s = from_shapes(spec["shapes"], nu, nv, w, hgt)
        h = np.where(s != 0, s, h)
    if spec.get("soft", 1.0) > 0:
        h = ndimage.gaussian_filter(h, spec.get("soft", 1.0))
    h = np.clip(h, -1.5, 1.5)

    out = ROOT / spec["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(127.5 + 127.5 * h, 0, 255).astype(np.uint8)).save(out.with_suffix(".height.png"))
    if "--preview-only" in sys.argv:
        print(f"preview {out.with_suffix('.height.png')}")
        return 0

    # grid of (nv+1) x (nu+1) vertices plus one border ring: the skirt, pushed behind the face
    hv = np.pad(h, 1, mode="edge")
    hv = (hv[:-1, :-1] + hv[1:, :-1] + hv[:-1, 1:] + hv[1:, 1:]) / 4  # cell heights -> vertex heights
    depth, offset, skirt = spec.get("depth", 0.12), spec.get("offset", 0.02), spec.get("skirt", 0.08)
    u = np.linspace(-w / 2, w / 2, nu + 1)
    v = np.linspace(hgt / 2, -hgt / 2, nv + 1)
    uu, vv = np.meshgrid(u, v)
    nn = offset + depth * hv
    uu, vv, nn = (np.pad(a, 1, mode="edge") for a in (uu, vv, nn))
    ring = np.ones_like(nn, bool)
    ring[1:-1, 1:-1] = False
    nn[ring] = offset - skirt - depth * 1.5

    yaw, tilt = math.radians(spec.get("yaw", 0.0)), math.radians(spec.get("tilt", 0.0))
    n0 = np.array([math.sin(yaw), -math.cos(yaw), 0.0])  # outward normal (yaw 0 = -y)
    right = np.array([math.cos(yaw), math.sin(yaw), 0.0])  # +u as seen from the front
    up = np.array([0.0, 0.0, 1.0])
    n_axis = n0 * math.cos(tilt) + up * math.sin(tilt)
    v_axis = up * math.cos(tilt) - n0 * math.sin(tilt)
    p = (np.array(spec["at"], float) + uu[..., None] * right + vv[..., None] * v_axis + nn[..., None] * n_axis)
    # normals from the grid (cross of the two grid directions), outward
    du = np.gradient(p, axis=1)
    dv = np.gradient(p, axis=0)
    nrm = np.cross(du, dv)
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True) + 1e-12
    if (nrm[1:-1, 1:-1] @ n_axis).mean() < 0:
        nrm = -nrm
    rows, cols = p.shape[:2]
    i = np.arange(rows * cols).reshape(rows, cols)
    a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    # counter-clockwise seen from outside (summed over all faces: the skirt corners are degenerate)
    q = p.reshape(-1, 3)
    if (np.cross(q[tris[:, 1]] - q[tris[:, 0]], q[tris[:, 2]] - q[tris[:, 0]]) @ n_axis).sum() < 0:
        tris = tris[:, ::-1]
    # Sculta (x, y, z) -> glTF / Godot (x, z, -y); the handedness is kept (a rotation), so the winding stays
    to_gl = lambda q: np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)  # noqa: E731
    pts = p.reshape(-1, 3)
    write_glb(out.with_suffix(".glb"), to_gl(pts), to_gl(nrm.reshape(-1, 3)), tris.ravel(), spec.get("material", "sandstone"))
    lo, hi = pts.min(0), pts.max(0)
    print(f"{out.with_suffix('.glb').relative_to(ROOT).as_posix()}: {len(tris)} tris, cell {cell * 100:.1f} cm, "
          f"relief {depth * float(h.min()):+.3f}..{depth * float(h.max()):+.3f} m, "
          f"AABB (Sculta) {np.round(lo, 2).tolist()} .. {np.round(hi, 2).tolist()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
