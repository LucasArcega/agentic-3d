"""Generates sand_drifts.sculta: low wind-blown sand mounds where objects meet the sand (level-4 gate item 4, contact).

Each object footprint (Sculta x0,x1,y0,y1 on the ground at height g) gets a mound lofted from three rounded rings:
wide and buried at the foot, tight and just inside the object at the top, so the object looks sunk into the sand.
The lee side (-x, the reference's wind blows the dust to the left) runs longer. Long edges (terrace front, paving
borders) are chains of overlapping mounds of varying size, so the sand line is never straight.
Ground height comes from gerado/terrain.bin (same lookup as TerrainData). Deterministic (seeded).

  python projetos/divine_triad/modelos/sand_drifts_gen.py && npx -y sculta-3d eval --scene --out \
      projetos/divine_triad/modelos/sand_drifts.glb projetos/divine_triad/modelos/sand_drifts.sculta
"""
import math
import random
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
random.seed(7)

d = np.fromfile(HERE.parent / "gerado" / "terrain.bin", dtype=np.float32)
TN, TSIZE = int(d[0]), float(d[1])
TH = d[4:].reshape(TN, TN)
TCELL = TSIZE / (TN - 1)


def ground(x, y):
    """Terrain height at Sculta (x, y) (Godot x, z = -y)."""
    gx, gz = x, -y
    u = min(max((gx + TSIZE / 2) / TCELL, 0), TN - 1.001)
    v = min(max((gz + TSIZE / 2) / TCELL, 0), TN - 1.001)
    i, j = int(u), int(v)
    fu, fv = u - i, v - j
    a = TH[j, i] * (1 - fu) + TH[j, i + 1] * fu
    b = TH[j + 1, i] * (1 - fu) + TH[j + 1, i + 1] * fu
    return float(a * (1 - fv) + b * fv)


def ring(cx, cy, a, b, z, lee, n=3.2, N=40, jitter=0.0, phase=0.0):
    pts = []
    for k in range(N):
        t = 2 * math.pi * k / N
        c, s = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** (2 / n), c) * a
        y = math.copysign(abs(s) ** (2 / n), s) * b
        if c < 0:  # lee side runs longer
            x *= 1 + lee
        w = 1 + jitter * (0.6 * math.sin(3 * t + phase) + 0.4 * math.sin(7 * t + 2 * phase))
        pts.append((cx + x * w, cy + y * w))
    return (z, pts)


def mound(x0, x1, y0, y1, g=None, h=0.35, reach=0.8, lee=0.35):
    """Mound around a box footprint; top ring sits just inside the object, foot ring `reach` m outside."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a, b = (x1 - x0) / 2, (y1 - y0) / 2
    if g is None:  # sand height at the outer foot (under a wall the terrain may sit lower or higher)
        foot = [(x0 - reach, y) for y in (y0, cy, y1)] + [(x1 + reach, y) for y in (y0, cy, y1)] + \
               [(x, y0 - reach) for x in (x0, cx, x1)] + [(x, y1 + reach) for x in (x0, cx, x1)]
        g = max(ground(x, y) for x, y in foot)
    ph = random.uniform(0, 6.3)
    jit = 0.12
    rings = [ring(cx, cy, a + reach * 1.5, b + reach * 1.5, g - 0.6, lee, jitter=jit, phase=ph),  # feathered foot:
             ring(cx, cy, a + reach, b + reach, g + h * 0.08, lee, jitter=jit, phase=ph),  # no steep lip/shadow arc
             ring(cx, cy, a + reach * 0.55, b + reach * 0.55, g + h * 0.35, lee * 0.8, jitter=jit, phase=ph),
             ring(cx, cy, a + reach * 0.2, b + reach * 0.2, g + h * 0.8, lee * 0.5, jitter=jit * 0.6, phase=ph),
             ring(cx, cy, max(a - 0.05, 0.05), max(b - 0.05, 0.05), g + h, 0.0, jitter=0.0, phase=ph)]
    return "loft([%s])" % ",".join("(%.3f,[%s])" % (z, ",".join("(%.3f,%.3f)" % p for p in pts)) for z, pts in rings)


def strip(x0, x1, y0, y1, g=None, h=0.45, reach=1.2, step=3.0):
    """Chain of overlapping mounds along a long edge (varying size so the sand line is not straight)."""
    out = []
    horiz = (x1 - x0) >= (y1 - y0)
    L = (x1 - x0) if horiz else (y1 - y0)
    n = max(1, int(L / step))
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        k = random.uniform(0.6, 1.3)
        if horiz:
            a0, a1 = x0 + f0 * L - 0.6, x0 + f1 * L + 0.6
            out.append(mound(a0, a1, y0, y1, g, h * k, reach * k, lee=0.2))
        else:
            b0, b1 = y0 + f0 * L - 0.6, y0 + f1 * L + 0.6
            out.append(mound(x0, x1, b0, b1, g, h * k, reach * k, lee=0.2))
    return out


parts = {}
# avenue stelae, columns, markers (standing on the sand or on the paving edge); low mounds: the reference shows
# the whole stela with its plinth
av = []
for sx in (-1, 1):
    gx1, gy1 = {-1: (-5.31, -49.75), 1: (5.24, -49.75)}[sx]  # P10.1 positions (gen_avenue.py P10_1_POS)
    # low: the reference shows the plinth standing ~0.5 m out of the sand
    av.append(mound(*sorted((gx1 - 0.85, gx1 + 0.85)), gy1 - 0.85, gy1 + 0.85, h=0.18, reach=1.2))
    av.append(mound(*sorted((sx * 4.0, sx * 5.2)), -37.6, -36.4, h=0.3, reach=1.2))
    av.append(mound(*sorted((sx * 3.6, sx * 4.4)), -28.4, -27.6, h=0.25, reach=1.0))
    for k in range(5):
        y = -21.0 + 3 * k
        av.append(mound(*sorted((sx * 3.7, sx * 4.3)), y - 0.3, y + 0.3, g=0.13, h=0.22, reach=0.5))
parts["drift_avenue"] = av
# paving borders: sand creeping over the slab edges
pv = []
for sx in (-1, 1):
    pv += strip(*sorted((sx * 5.25, sx * 5.6)), -61.5, -7.5, g=0.15, h=0.18, reach=0.7, step=4.0)
parts["drift_paving"] = pv
# terrace front and ends (stairs left clear)
parts["drift_terrace"] = (strip(-28.5, -5.3, -0.4, 0.2, h=0.6, reach=1.6)
                          + strip(5.3, 22.5, -0.4, 0.2, h=0.6, reach=1.6)
                          + strip(-31.6, -31.2, 1.0, 26.0, h=0.7, reach=1.8)
                          + strip(25.0, 25.3, 0.0, 26.0, h=0.5, reach=1.4))
# fractured boulder clusters (tools/blender_rocks.py, spec boulders.rocks.json): a big lee drift around each main
# boulder so the clusters sit in the sand instead of on it
import json
bspec = json.loads((HERE / "boulders.rocks.json").read_text(encoding="utf-8"))
bd = []
for c in bspec["clusters"]:
    x, y = c["at"]
    s_ = c["size"][1]
    bd.append(mound(x - s_ * 0.5, x + s_ * 0.5, y - s_ * 0.38, y + s_ * 0.38, h=s_ * 0.06, reach=s_ * 0.3, lee=0.4))  # low and wide: a tall mound casts a dark arc
parts["drift_boulders"] = bd
# (no sand ring on the terrace top: on stone a full ring reads like a decal)

MAT = 'mat("sand")'
out = ["# sand_drifts: wind-blown sand at the foot of every object (contact). GENERATED by sand_drifts_gen.py.", ""]
for name, ls in parts.items():  # one part per mound: overlapping, not fused (unions of many lofts break the CSG)
    for i, l in enumerate(ls):
        out.append("%s_%02d = %s | %s" % (name, i, l, MAT))
    out.append("")
(HERE / "sand_drifts.sculta").write_text("\n".join(out), encoding="utf-8")
print("wrote sand_drifts.sculta:", {k: len(v) for k, v in parts.items()})
