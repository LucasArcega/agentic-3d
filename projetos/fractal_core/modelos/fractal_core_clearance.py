"""Clearance of the moving parts of core.glb: share of vertices that go through a neighbour when a part turns."""
import json, struct, time
import numpy as np
from scipy.spatial import cKDTree
t0 = time.time()
raw = open("projetos/fractal_core/gerado/core.glb", "rb").read()
n = struct.unpack("<I", raw[12:16])[0]
doc, blob = json.loads(raw[20:20 + n]), raw[28 + n:]
def acc(i):
    a = doc["accessors"][i]; v = doc["bufferViews"][a["bufferView"]]
    return np.frombuffer(blob, "<f4", a["count"] * 3, v["byteOffset"]).reshape(-1, 3).astype(float)
P = {}
for m in doc["meshes"]:
    at = m["primitives"][0]["attributes"]
    P[m["name"]] = (acc(at["POSITION"]), acc(at["NORMAL"]))
print("part            verts    x range         y range         z range")
for k, (p, _) in P.items():
    print(f"{k:13s} {len(p):7d}  " + "  ".join(f"{a:6.2f} {b:6.2f}" for a, b in zip(p.min(0), p.max(0))))
tree = {k: cKDTree(p) for k, (p, _) in P.items()}
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def turn(p, axis, pivot, deg):
    r = np.hypot(p[:, 0], p[:, 1]); a = np.radians(deg) * smooth(r, .3, 2.2)  # root still, bends out to full angle
    q = p - pivot; c, s = np.cos(a), np.sin(a); o = q.copy()
    i, j = {"y": (2, 0), "x": (1, 2)}[axis]
    o[:, i], o[:, j] = q[:, i] * c - q[:, j] * s, q[:, i] * s + q[:, j] * c
    return o + pivot
def inside(p, other):
    d, i = tree[other].query(p, distance_upper_bound=1.5, workers=4)
    ok = np.isfinite(d); q, m = P[other]
    s = ((p[ok] - q[i[ok]]) * m[i[ok]]).sum(1)
    bad = s < -.01
    return bad.sum() / len(p) * 100, (-s[bad]).max() if bad.any() else 0, np.percentile(d[ok], 1) if ok.any() else np.inf
rng = np.random.default_rng(1)
cases = [("wing_right", "y", ["bowl", "cap_upper", "cap_lower", "brow_right"]), ("cap_upper", "x", ["bowl", "wing_right", "eye_upper"]),
         ("cap_lower", "x", ["bowl", "wing_right", "eye_lower", "socket_lower"])]
for part, axis, others in cases:
    p = P[part][0]; p = p[rng.choice(len(p), 12000, replace=False)]
    print(f"\n{part}, turned about {axis} at (0,0,-3): % of vertices through / deepest (u)")
    print("  deg   tip dz " + "".join(f"{o:>18s}" for o in others))
    for deg in (-12, -8, -4, -2, 0, 2, 4, 8, 12):
        q = turn(p, axis, np.array([0, 0, -3.]), deg)
        far = np.argmax(np.hypot(p[:, 0], p[:, 1]))
        row = [inside(q, o) for o in others]
        print(f"  {deg:4d} {q[far, 2] - p[far, 2]:7.2f} " + "".join(f"{a:10.1f} / {b:4.2f} " for a, b, _ in row))
print("\ntime", round(time.time() - t0, 1), "s")
