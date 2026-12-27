"""Relief traced from an orthographic view: the carving of a wall read from the shading of the reference picture, on top
of architecture and figure masses drawn over that same picture, wrapped onto a battered, stepped or curved wall.

    python tools/relief_trace.py <panel>.trace.json [...] [--preview-only]

Use it instead of tools/relief_panel.py when the reference is a flat view (model sheet, facade photo) of ~150 px/m or
more with one soft light: relief_panel's Canny grooves outline a raised sign with two trenches, the shading gives the
sign its own rounded body. The picture supplies detail up to `reach`; what is larger (a niche, a whole figure) has to be
drawn, because the shading of a flat top says nothing about how high it stands.

Writes <out>.glb (open sheet, no skirt: the edges of neighbouring sheets that share a corner line meet exactly) and
<out>.height.png (preview, lit from the upper left). Instantiate with MaterialLibrary.apply and without ArchDetail.

Spec (metres; view coordinates = (u, z) read on the picture, u to the right of the axis, z up from the base):
  {
    "out": "projetos/<p>/gerado/<panel>_relief", "material": "sandstone",
    "image": "projetos/<p>/<view>.png", "px_per_m": 228.2, "origin": [x_px, y_px],    picture position of (u, z) = (0, 0)
    "yaw": 0,                       0 = wall facing -y, 90 = +x, 180 = +y, -90 = -x (Sculta axes, Z up)
    "cell": 0.012,                  grid step on the wall
    "rows": [[z_view, u_left, u_right, z, left, right, out], ...]     from the bottom up: this strip of the picture lands
                                    between left..right (along the wall, as seen) at height z, `out` metres from the
                                    axis. Corrects views that disagree, batter and cornice profile in one table
    "planes": [{"points": [[u, z], ...], "h": -0.15}],     painted in order: absolute depth from the wall. "flush": z keeps
                                    the floor of a recess going straight down below that height where the wall itself
                                    steps out (a niche cut through a socle)
    "masses": [{"points": [[u, z], ...], "h": 0.06, "round": 0.05, "snap": 0.04, "smooth": true, "cut": false},
               {"line": [[u, z], ...], "width": 0.04, "h": 0.03}],     bodies standing on the planes, highest wins.
                                    snap moves the outline to the strongest picture edge within that distance (a rough
                                    polygon is enough); cut removes instead of adding (hole of a ring)
    "shading": {"light": [-0.7, 0.7], "depth": 0.03, "reach": 0.13, "quiet": 0.015, "clean": 0.18, "gain": [{"points": [[u, z], ...], "k": 1.5}]}
                                    light = where it comes from in the picture (right, up); depth = metres of the
                                    strongest strokes; quiet = no carving this close to a step of `planes`;
                                    clean = how flat the ground between the strokes comes out (0.1 keeps grain .. 0.3);
                                    gain = areas carved deeper or shallower than the rest
  }
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import fft, ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canny_lines import luminance  # noqa: E402
from relief_panel import write_glb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def curve(p: np.ndarray, closed: bool) -> np.ndarray:
    """Catmull-Rom through the points."""
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([p[:1], p, p[-1:]])
    t = np.linspace(0, 1, 8, endpoint=False)[:, None]
    out = [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
           for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(out + ([] if closed else [p[-1:]]))


def shading_height(lum: np.ndarray, light, reach: float, clean: float = 0.18, rounds: int = 60) -> np.ndarray:
    """Height whose slope toward the light gives the brightness (linear shape from shading), with the least total variation.
    Brightness says nothing about slopes across the light, and plain integration fills them with streaks that only show
    when the relief is lit from elsewhere; the total variation (weight `clean`) leaves the ground flat and the edges steep.
    Split Bregman: the quadratic step is solved in the Fourier domain."""
    f = lum - ndimage.gaussian_filter(lum, reach)
    f = np.clip(f / (2 * f.std() + 1e-9), -1.2, 1.2)
    pad = int(2 * reach)
    f = np.pad(f, pad, mode="reflect")
    shape = f.shape
    wy = np.exp(2j * np.pi * np.fft.fftfreq(shape[0])[:, None]) - 1     # forward differences
    wx = np.exp(2j * np.pi * np.fft.rfftfreq(shape[1])[None]) - 1
    n = math.hypot(*light)
    g = -(wx * light[0] / n - wy * light[1] / n)                        # picture rows go down
    den = np.abs(g) ** 2 + np.abs(wx) ** 2 + np.abs(wy) ** 2 + 2e-5
    fwd, inv = (lambda a: fft.rfft2(a, workers=2)), (lambda a: fft.irfft2(a, shape, workers=2))
    rhs = np.conj(g) * fwd(f)
    dx = dy = bx = by = np.zeros(shape)
    for _ in range(rounds):
        spec = (rhs + np.conj(wx) * fwd(dx - bx) + np.conj(wy) * fwd(dy - by)) / den
        ux, uy = inv(wx * spec) + bx, inv(wy * spec) + by
        k = np.maximum(1 - clean / np.maximum(np.hypot(ux, uy), 1e-9), 0)
        dx, dy = ux * k, uy * k
        bx, by = ux - dx, uy - dy
    h = inv(spec)[pad:-pad, pad:-pad]
    h -= ndimage.gaussian_filter(h, 1.5 * reach)
    return np.clip(h / np.quantile(np.abs(h), 0.99), -1.3, 1.3)


class Frame:
    """The part of the picture the panel needs, in view metres."""

    def __init__(self, spec: dict):
        self.k, (self.x0, self.y0) = spec["px_per_m"], spec["origin"]
        r = np.array(spec["rows"], float)
        m = 0.25
        img = Image.open(ROOT / spec["image"]).convert("RGB")
        x = [self.x0 + (r[:, 1].min() - m) * self.k, self.x0 + (r[:, 2].max() + m) * self.k]
        y = [self.y0 - (r[:, 0].max() + m) * self.k, self.y0 - (r[:, 0].min() - m) * self.k]
        self.cx, self.cy = max(0, int(x[0])), max(0, int(y[0]))
        self.img = img.crop((self.cx, self.cy, min(img.width, int(x[1])), min(img.height, int(y[1]))))
        self.lum = luminance(self.img)

    def px(self, points) -> np.ndarray:
        p = np.array(points, float)
        return np.stack([self.x0 + p[:, 0] * self.k - self.cx, self.y0 - p[:, 1] * self.k - self.cy], 1)

    def mask(self, p: np.ndarray, width: float | None = None) -> np.ndarray:
        im = Image.new("L", self.img.size)
        pts = [tuple(q) for q in p]
        if width is None:
            ImageDraw.Draw(im).polygon(pts, fill=1)
        else:
            ImageDraw.Draw(im).line(pts, fill=1, width=max(1, round(width)), joint="curve")
        return np.array(im, bool)


def snapped(m: np.ndarray, grad: np.ndarray, band: float) -> np.ndarray:
    """Watershed between the inside and the outside of a rough outline, on the gradient of the picture."""
    inside = ndimage.distance_transform_edt(m)
    inside = inside > min(band, 0.6 * inside.max())
    outside = ndimage.distance_transform_edt(~m) > band
    marks = inside.astype(np.int16) * 2 + outside.astype(np.int16)
    return ndimage.watershed_ift(np.clip(grad / np.quantile(grad, 0.995) * 255, 0, 255).astype(np.uint8), marks) == 2


def height(spec: dict, fr: Frame) -> np.ndarray:
    k = fr.k
    base = np.zeros(fr.lum.shape)
    for s in spec.get("planes", []):
        base[fr.mask(fr.px(s["points"]))] = s["h"]
    step = ndimage.maximum_filter(base, 3) != ndimage.minimum_filter(base, 3)
    grad = ndimage.gaussian_gradient_magnitude(fr.lum, 1.5)
    body = np.zeros_like(base)
    for s in spec.get("masses", []):
        if "line" in s:
            p = curve(fr.px(s["line"]), False) if s.get("smooth", True) else fr.px(s["line"])
            m, r = fr.mask(p, s["width"] * k), s["width"] / 2
        else:
            p = curve(fr.px(s["points"]), True) if s.get("smooth", True) else fr.px(s["points"])
            m, r = fr.mask(p), s.get("round", 0.05)
            if s.get("snap"):
                m = snapped(m, grad, s["snap"] * k)
                m = ndimage.gaussian_filter(m.astype(float), 0.014 * k) > 0.5
        if s.get("cut"):
            body[m] = 0
            continue
        t = np.clip(ndimage.distance_transform_edt(m) / (r * k), 0, 1)
        body = np.maximum(body, np.where(m, s["h"] * (0.45 + 0.55 * np.sqrt(1 - (1 - t) ** 2)), 0))
    out = base + body
    sh = spec.get("shading")
    if sh:
        d = sh.get("depth", 0.03) * shading_height(fr.lum, sh.get("light", [-0.7, 0.7]), sh.get("reach", 0.13) * k,
                                                      sh.get("clean", 0.18))
        q = sh.get("quiet", 0.015) * k
        k_map = np.ones_like(d)
        for s in sh.get("gain", []):
            k_map[fr.mask(fr.px(s["points"]))] = s["k"]
        d *= ndimage.gaussian_filter(k_map, 0.02 * k)
        if step.any() and q > 0:
            d *= np.clip(ndimage.distance_transform_edt(~step) / q - 0.5, 0, 1)
        out = out + d
    return out


def build(spec: dict, preview_only: bool) -> None:
    fr = Frame(spec)
    h = height(spec, fr)
    out = ROOT / spec["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1) * fr.k)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    lit = np.clip((n @ np.array([-0.5, -0.6, 0.62])) / np.linalg.norm(n, axis=-1), 0, 1)
    Image.fromarray((lit * 255).astype(np.uint8)).save(out.with_suffix(".height.png"))
    if preview_only:
        print(f"preview {out.with_suffix('.height.png')}")
        return
    cell = spec.get("cell", 0.012)
    r = np.array(spec["rows"], float)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(r[:, 3]), np.diff(r[:, 6])))])
    nv = max(2, round(s[-1] / cell)) + 1
    nu = max(2, round((r[:, 5] - r[:, 4]).max() / cell)) + 1
    t = np.linspace(0, s[-1], nv)
    zv, ul, ur, z, xl, xr, o = (np.interp(t, s, r[:, c]) for c in range(7))
    w = np.linspace(0, 1, nu)[None]
    uu = ul[:, None] + (ur - ul)[:, None] * w
    p = fr.px(np.stack([uu.ravel(), np.repeat(zv, nu)], 1))
    hh = ndimage.map_coordinates(ndimage.gaussian_filter(h, 0.4 * cell * fr.k), [p[:, 1], p[:, 0]], order=1, mode="nearest").reshape(nv, nu)
    yaw = math.radians(spec.get("yaw", 0.0))
    n0, right, up = np.array([math.sin(yaw), -math.cos(yaw), 0]), np.array([math.cos(yaw), math.sin(yaw), 0]), np.array([0, 0, 1.0])
    flush = []
    for f in spec.get("planes", []):
        if "flush" in f:
            z0 = f["flush"]
            above = np.interp(z0, zv, o) + (zv - z0) * (np.interp(z0 + 1, zv, o) - np.interp(z0, zv, o))
            m = ndimage.gaussian_filter(fr.mask(fr.px(f["points"])).astype(float), 0.4 * cell * fr.k)
            m = ndimage.map_coordinates(m, [p[:, 1], p[:, 0]], order=1, mode="nearest").reshape(nv, nu)
            m *= (zv < z0)[:, None]
            tilt = (np.interp(z0 + 1, zv, o) - np.interp(z0, zv, o))
            flush.append((m, above - o, (n0 - tilt * up) / math.hypot(1, tilt)))
    # the sheet returns to the wall at its borders, where the next one begins
    edge = np.minimum(np.minimum(w, 1 - w) * (xr - xl)[:, None], np.minimum(t, t[-1] - t)[:, None])
    hh *= np.clip(edge / 0.02, 0, 1)
    dz, do = np.gradient(z), np.gradient(o)
    ln = np.hypot(dz, do)
    flat = np.abs(do) > 1.5 * np.abs(dz)                      # tread of a step: keep pushing along the wall's own direction
    dz, do, ln = np.where(flat, 1, dz), np.where(flat, 0, do), np.where(flat, 1, ln)
    nrm = (dz / ln)[:, None] * n0 - (do / ln)[:, None] * up
    push = np.repeat(nrm[:, None], nu, 1)
    q = o[:, None, None] * n0 + (xl[:, None] + (xr - xl)[:, None] * w)[..., None] * right + z[:, None, None] * up
    for m, back, nf in flush:
        push = push + m[..., None] * (nf - push)
        q = q + (m * back[:, None])[..., None] * n0
    q = q + hh[..., None] * push
    nn = np.cross(np.gradient(q, axis=1), np.gradient(q, axis=0))
    nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-12
    i = np.arange(nv * nu).reshape(nv, nu)
    a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])     # right x up = outward

    def gl(v):
        v = v.reshape(-1, 3)
        return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    write_glb(out.with_suffix(".glb"), gl(q), gl(nn), tris.ravel(), spec.get("material", "sandstone"))
    print(f"{out.name}.glb: {len(tris)} tris, relief {hh.min():+.3f}..{hh.max():+.3f} m, "
          f"AABB (Sculta) {np.round(q.reshape(-1, 3).min(0), 2).tolist()} .. {np.round(q.reshape(-1, 3).max(0), 2).tolist()}")


def main() -> int:
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not files:
        sys.exit(__doc__)
    for f in files:
        build(json.loads(Path(f).read_text(encoding="utf-8")), "--preview-only" in sys.argv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
