"""Generate a desert dune field as terrain.bin (same format as tools/gen_terrain.py, read by shared/terrain_data.gd).

Heights are in Godot space (y up); the grid spans x and z in [-size/2, size/2]. Sculta (x, y) = Godot (x, -z).
A flat "core" rectangle (where the buildings stand) stays at height 0 with only a light undulation; dunes grow
with the distance from it. Optional sand drifts pile against the core edges.

  python tools/gen_dunes.py --out projetos/divine_triad/gerado --core=-36,30,-8,50 --flat=-6,6,-64,-6 --flat-level=0.17 --flat-ramp=40 --ramp=80 --height=26 --small-height=5
"""
import argparse
import math
import os
import struct

import numpy as np


def value_noise(shape, cell, rng):
    """Smooth value noise on a grid of `shape`, with features about `cell` samples wide."""
    gh, gw = shape[0] // cell + 3, shape[1] // cell + 3
    g = rng.random((gh, gw))
    y = np.arange(shape[0]) / cell
    x = np.arange(shape[1]) / cell
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = y - yi, x - xi
    fy = fy * fy * (3 - 2 * fy)
    fx = fx * fx * (3 - 2 * fx)
    a = g[yi][:, xi]
    b = g[yi][:, xi + 1]
    c = g[yi + 1][:, xi]
    d = g[yi + 1][:, xi + 1]
    top = a + (b - a) * fx[None, :]
    bot = c + (d - c) * fx[None, :]
    return top + (bot - top) * fy[:, None]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def rect_dist(X, Y, r):
    """Distance from points to an axis-aligned rectangle r = (x0, x1, y0, y1) (0 inside)."""
    dx = np.maximum(np.maximum(r[0] - X, X - r[1]), 0.0)
    dy = np.maximum(np.maximum(r[2] - Y, Y - r[3]), 0.0)
    return np.hypot(dx, dy)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True, help="project gerado/ folder")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--size", type=float, default=1536.0, help="terrain side in meters")
    ap.add_argument("--n", type=int, default=513, help="grid points per side")
    ap.add_argument("--core", default="-40,34,-70,50", help="flat core in Sculta x0,x1,y0,y1")
    ap.add_argument("--flat", default="", help="extra flat strip (avenue) in Sculta x0,x1,y0,y1")
    ap.add_argument("--flat-level", type=float, default=-0.05,
                    help="sand height (m) inside the flat strip; just below the slab tops fills the joints with sand")
    ap.add_argument("--flat-ramp", type=float, default=10.0,
                    help="blend width (m) from the flat strip back to the dunes; short ramps leave a steep sand wall")
    ap.add_argument("--height", type=float, default=22.0, help="tallest dune crest (m)")
    ap.add_argument("--small-height", type=float, default=0.0, help="height (m) of the small near dunes (0 = none)")
    ap.add_argument("--ramp", type=float, default=120.0, help="distance (m) over which dunes grow from the core")
    ap.add_argument("--wind", type=float, default=25.0, help="wind direction in degrees (dune crests run across it)")
    ap.add_argument("--preview", default="", help="optional shaded preview PNG")
    a = ap.parse_args()

    rng = np.random.default_rng(a.seed)
    n, size = a.n, a.size
    cell = size / (n - 1)
    coords = np.linspace(-size / 2, size / 2, n)
    GX, GZ = np.meshgrid(coords, coords)  # rows = z, cols = x (Godot)
    SX, SY = GX, -GZ  # Sculta plan coordinates

    # dunes: crests across the wind, made from warped sine bands + noise, asymmetric (gentle windward, steep lee)
    w = math.radians(a.wind)
    u = GX * math.cos(w) + GZ * math.sin(w)
    warp = (value_noise((n, n), 40, rng) - 0.5) * 160.0 + (value_noise((n, n), 12, rng) - 0.5) * 30.0
    phase = (u + warp) / 140.0
    saw = phase - np.floor(phase)
    profile = np.where(saw < 0.75, saw / 0.75, (1.0 - saw) / 0.25)  # windward 75%, slip face 25%
    profile = profile ** 1.6
    amp = 0.35 + 0.65 * value_noise((n, n), 60, rng)
    dunes = profile * amp * a.height + value_noise((n, n), 8, rng) * 2.0

    core = [float(v) for v in a.core.split(",")]
    d = rect_dist(SX, SY, core)
    grow = smoothstep(0.0, a.ramp, d)
    ground = dunes * grow
    # small dunes (a.small_height, ~40 m apart) that reach close to the core: the foreground relief
    if a.small_height > 0:
        warp2 = (value_noise((n, n), 10, rng) - 0.5) * 50.0
        saw2 = (u * 0.8 - GZ * 0.3 + warp2) / 40.0
        saw2 = saw2 - np.floor(saw2)
        prof2 = np.where(saw2 < 0.7, saw2 / 0.7, (1.0 - saw2) / 0.3) ** 1.5
        amp2 = 0.4 + 0.6 * value_noise((n, n), 15, rng)
        ground += prof2 * amp2 * a.small_height * smoothstep(0.0, 18.0, d) * (1.0 - 0.2 * grow)
    # light undulation everywhere (0.4 m), plus drifts piling against the core rectangle
    ground += (value_noise((n, n), 6, rng) - 0.5) * 0.8 * (0.3 + 0.7 * smoothstep(0.0, 30.0, d))
    if a.flat:
        fl = [float(v) for v in a.flat.split(",")]
        fd = rect_dist(SX, SY, fl)
        ground = np.where(fd <= 0, a.flat_level, ground * smoothstep(0.0, a.flat_ramp, fd) + a.flat_level * (1.0 - smoothstep(0.0, a.flat_ramp, fd)))
    h = ground.astype(np.float32)
    top_y = float(h.max())

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "terrain.bin")
    with open(path, "wb") as f:
        f.write(struct.pack("<4f", n, size, top_y, 0.0))
        f.write(h.tobytes())
    print(f"{path}: {n}x{n}, cell {cell:.2f} m, height {h.min():.2f}..{top_y:.2f} m")

    if a.preview:
        from PIL import Image
        gy, gx = np.gradient(h, cell)
        shade = np.clip(0.5 + (gx * 0.7 + gy * 0.4) * -0.8, 0, 1)
        Image.fromarray((shade * 255).astype(np.uint8)).save(a.preview)
        print("preview:", a.preview)


if __name__ == "__main__":
    main()
