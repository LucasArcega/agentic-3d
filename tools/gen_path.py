"""Dirt trail on the terrain: least-cost path (A*, penalizes slope) between Godot world points (x, z).

Usage:
    python tools/gen_path.py --dir projetos/draculas_castle/gerado --from=13.5,7.9 --to=-125,-80 \
        --avoid=-13,-11,21,6.8 [--via=x,z] [--width 2.4] [--res 1024]
    (use "--option=value": negative values without "=" confuse argparse)

Reads terrain.bin (TerrainData) and writes terrain_path.png (L: 255 = trail center, soft edge), over the same square
as terrain_flow.png. The `terreno` shader draws the packed dirt; the scene keeps trees, rocks and brush off the trail.
"""
import argparse
import heapq
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def load_terrain(path):
    d = np.fromfile(path, dtype="<f4")
    n, size, top_y, plateau = int(d[0]), float(d[1]), float(d[2]), float(d[3])
    return n, size, d[4:4 + n * n].reshape(n, n)  # [j (z), i (x)]


def astar(H, cell, start, goal, blocked):
    n = H.shape[0]
    INF = float("inf")
    g = np.full(H.shape, INF)
    came = {}
    g[start] = 0.0
    pq = [(0.0, start)]
    nbr = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    while pq:
        _, cur = heapq.heappop(pq)
        if cur == goal:
            break
        j, i = cur
        for dj, di in nbr:
            jj, ii = j + dj, i + di
            if not (0 <= jj < n and 0 <= ii < n) or blocked[jj, ii]:
                continue
            run = cell * math.hypot(dj, di)
            slope = abs(H[jj, ii] - H[j, i]) / run
            if slope > 1.2:
                continue
            c = run * (1.0 + 400.0 * slope * slope)
            ng = g[j, i] + c
            if ng < g[jj, ii]:
                g[jj, ii] = ng
                came[(jj, ii)] = cur
                h = cell * math.hypot(goal[0] - jj, goal[1] - ii)
                heapq.heappush(pq, (ng + h, (jj, ii)))
    path = [goal]
    while path[-1] != start:
        path.append(came[path[-1]])
    return path[::-1]


def chaikin(pts, it=3):
    for _ in range(it):
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            out.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            out.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        out.append(pts[-1])
        pts = out
    return pts


def main():
    ap = argparse.ArgumentParser(description="Least-cost dirt trail over terrain.bin -> terrain_path.png.")
    ap.add_argument("--dir", required=True, help="folder with terrain.bin (output goes there too)")
    ap.add_argument("--from", dest="src", required=True, help="start point x,z")
    ap.add_argument("--to", required=True, help="end point x,z")
    ap.add_argument("--via", action="append", default=[], help="intermediate point x,z (repeatable)")
    ap.add_argument("--avoid", help="forbidden rectangle x0,z0,x1,z1 (the castle)")
    ap.add_argument("--width", type=float, default=2.4, help="trail width in meters")
    ap.add_argument("--res", type=int, default=1024, help="output image resolution")
    a = ap.parse_args()
    d = Path(a.dir)
    n, size, H = load_terrain(d / "terrain.bin")
    cell = size / (n - 1)
    to_ij = lambda x, z: (int(round((z + size / 2) / cell)), int(round((x + size / 2) / cell)))
    blocked = np.zeros(H.shape, bool)
    if a.avoid:
        x0, z0, x1, z1 = map(float, a.avoid.split(","))
        j0, i0 = to_ij(x0, z0); j1, i1 = to_ij(x1, z1)
        blocked[j0:j1 + 1, i0:i1 + 1] = True
    pts = [tuple(map(float, s.split(","))) for s in [a.src] + a.via + [a.to]]
    cells = []
    for p, q in zip(pts[:-1], pts[1:]):
        s, t = to_ij(*p), to_ij(*q)
        blocked[s] = blocked[t] = False
        seg = astar(H, cell, s, t, blocked)
        cells += seg if not cells else seg[1:]
    world = [(i * cell - size / 2, j * cell - size / 2) for j, i in cells]
    world = [pts[0]] + world[::2] + [pts[-1]]
    world = chaikin(world, 3)
    # rasterize: wide line + soft edge
    r = a.res
    sc = r / size
    img = Image.new("L", (r, r), 0)
    dr = ImageDraw.Draw(img)
    px = [((x + size / 2) * sc, (z + size / 2) * sc) for x, z in world]
    dr.line(px, fill=255, width=max(1, int(round(a.width * sc))), joint="curve")
    img = img.filter(ImageFilter.GaussianBlur(radius=max(0.6, 0.35 * a.width * sc)))
    img.save(d / "terrain_path.png")
    length = sum(math.dist(p, q) for p, q in zip(world[:-1], world[1:]))
    print(f"trail: {len(world)} points, {length:.0f} m -> {d / 'terrain_path.png'}")


if __name__ == "__main__":
    main()
