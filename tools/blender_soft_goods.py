"""Soft furnishings from a JSON spec: seamed cushions, draped curtains, shag rug tiles, bent tubes and woven tags.

Run through Blender 4.5 (tools/build.py resolves it):
  blender --background --factory-startup --python-exit-code 1 --python tools/blender_soft_goods.py -- <spec.soft.json> [model,...]

Coordinates are the Sculta ones: metres, Z up, front = -y. Every key of "models" is written to its "output" .glb.
UV is in METRES (u along the wale/warp, v across it) so fabric shaders can draw ribs at a real size; UV2.x is the seam
mask (1 on the stitch line), UV2.y the height along a rug strand.

Item kinds:
  cushion  size, at, z0, corner (radius of the front silhouette), edge (radius at the panel seams), bulge [side, top,
           bottom, panel], pucker (m), wrinkle (m), seed. A body tube (wales along y) closed by two sewn panels (wales
           along x), which is how box cushions are cut: the wale direction changes at the seam.
           "squareness": n makes the silhouette a superellipse (|x|^n + |z|^n = 1, convex everywhere) instead of a
           rounded rectangle, for overstuffed pieces; "inflate" then grows the body between its two panels.
  tube     points, radius, bend
  tag      size, at (top centre), texture: a folded woven label hanging from a seam
  curtain  x range, y, height, amplitude, profile {image, camera, rows}: pleats from the reference luminance. The fold
           slope is proportional to the brightness (key light from the left), integrated along x per image row
  rug_tile size, variants, spacing, length, radius: curly yarn tufts for a MultiMesh (one object per variant)
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def noise(p, scale, seed, n=14):
    """Smooth noise ~[-1, 1]: sum of randomly oriented sines (scale = feature size in metres)."""
    r = np.random.default_rng(seed)
    out = np.zeros(p.shape[:-1])
    for _ in range(n):
        d = r.normal(size=p.shape[-1])
        d *= r.uniform(0.6, 1.5) / np.linalg.norm(d)
        out += np.sin(p @ d * (math.pi / scale) + r.uniform(0, 6.283))
    return out / math.sqrt(n)


def grid_faces(rows, cols, start=0, flip=False):
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    a = (start + i * cols + j).ravel()
    q = np.stack([a, a + 1, a + cols + 1, a + cols], 1)
    return q[:, ::-1] if flip else q


def outward(v, f, front=False):
    """Flip the winding when it faces inside (signed volume) or, for an open sheet, away from the front (-y)."""
    a, b, c, d = (v[f[:, k]] for k in range(4))
    n = np.cross(c - a, d - b)
    facing = -n[:, 1].sum() if front else np.einsum("ij,ij->i", (a + b + c + d) / 4 - v.mean(0), n).sum()
    return f if facing > 0 else f[:, ::-1]


def make_object(name, v, f, uv, uv2, material, texture=None, front=False):
    if front is not None:  # None = the construction already faces outward
        f = outward(v, f, front)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    idx = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", idx)
    for layer, data in (("UVMap", uv), ("UV2", uv2)):
        me.uv_layers.new(name=layer).data.foreach_set("uv", data[idx].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
    mat = bpy.data.materials.get(material) or bpy.data.materials.new(material)
    if texture:
        mat.use_nodes = True
        img = mat.node_tree.nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(str(ROOT / texture))
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.75
        mat.node_tree.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# --- cushion ------------------------------------------------------------------------------------------------------
def profile(w, h, r, step):
    """Rounded rectangle in xz, counter-clockwise seen from -y: points, normals, arc length, (bulge weight, side)."""
    pts, nrm, bul = [], [], []
    hw, hh = w / 2 - r, h / 2 - r
    corners = [(hw, -hh, -90), (hw, hh, 0), (-hw, hh, 90), (-hw, -hh, 180)]
    sides = ["side", "top", "side", "bottom"]
    for k, (cx, cz, a0) in enumerate(corners):
        n = max(8, int(r * math.pi / 2 / step))
        for a in np.radians(np.linspace(a0, a0 + 90, n, endpoint=False)):
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
            nrm.append((math.cos(a), math.sin(a)))
            bul.append((0.0, sides[k]))
        nx, nz, _ = corners[(k + 1) % 4]
        a = math.radians(a0 + 90)
        p0 = np.array([cx + r * math.cos(a), cz + r * math.sin(a)])
        p1 = np.array([nx + r * math.cos(a), nz + r * math.sin(a)])
        n = max(2, int(np.linalg.norm(p1 - p0) / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            pts.append(tuple(p0 + (p1 - p0) * t))
            nrm.append((math.cos(a), math.sin(a)))
            bul.append((1 - (2 * t - 1) ** 2, sides[k]))
    pts.append(pts[0])
    nrm.append(nrm[0])
    bul.append(bul[0])
    pts = np.array(pts)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    return pts, np.array(nrm), s, bul


def superellipse(w, h, n, step):
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 6001)
    x = w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / n)
    z = h / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / n)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
    t = np.linspace(0, s[-1], int(s[-1] / step) + 1)
    pts = np.stack([np.interp(t, s, x), np.interp(t, s, z)], 1)
    pts[-1] = pts[0]
    g = np.stack([np.sign(pts[:, 0]) * np.abs(pts[:, 0] / (w / 2)) ** (n - 1) / w,
                  np.sign(pts[:, 1]) * np.abs(pts[:, 1] / (h / 2)) ** (n - 1) / h], 1)
    nrm = g / np.linalg.norm(g, axis=1, keepdims=True)
    # 1 on the flat sides, 0 on the corners (puckers gather at the corners)
    flat = np.clip((np.abs(nrm).max(1) - 0.75) / 0.25, 0, 1)
    return pts, nrm, t, flat


def cushion(c, name, material):
    w, d, h = c["size"]
    R, e = c["corner"], c["edge"]
    seed = c.get("seed", 1)
    b_side, b_top, b_bottom, b_panel = c["bulge"]
    amount = {"side": b_side, "top": b_top, "bottom": b_bottom}
    if "squareness" in c:
        pts, nrm, s, flat = superellipse(w, h, c["squareness"], c.get("step", 0.004))
        bulge = np.full(len(pts), c["inflate"])
    else:
        pts, nrm, s, bul = profile(w, h, R, c.get("step", 0.004))
        bulge = np.array([k * k * (3 - 2 * k) * amount[side] for k, side in bul])  # no kink where a side starts
        flat = np.array([k for k, _ in bul])
    n, per = len(pts), s[-1]
    puck, wr = c.get("pucker", 0.0015), c.get("wrinkle", 0.003)
    corner_k = np.maximum(0.35, 1 - 4 * flat)
    ang = s / per * 2 * math.pi  # periodic coordinate, so the seam puckers close on themselves
    rng = np.random.default_rng(seed)

    def ruffle(count):
        out = np.zeros(n)
        for f in rng.normal(count, count * 0.22, 7).round():
            out += np.sin(ang * f + rng.uniform(0, 6.283)) * rng.uniform(0.5, 1)
        return out / 2.2

    ruf = [ruffle(per / 0.016), ruffle(per / 0.016)]
    # body: distance t from the front panel plane, dense near both seams
    near = np.concatenate([e * (1 - np.cos(np.linspace(0.6, math.pi / 2, 9))), e + np.geomspace(0.002, 0.07, 14)])
    mid = np.linspace(near[-1], d - near[-1], max(6, int((d - 2 * near[-1]) / 0.014)))[1:-1]
    t = np.concatenate([near, mid, d - near[::-1]])
    m = len(t)
    td = np.minimum(t, d - t)
    inset = np.where(td < e, e - np.sqrt(np.maximum(0, e * e - (e - td) ** 2)), 0)
    along = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6
    P = np.zeros((m, n, 3))
    for i in range(m):
        end = 0 if t[i] < d / 2 else 1
        off = -inset[i] + bulge * along[i]
        off = off + puck * ruf[end] * corner_k * math.exp(-td[i] / 0.028) * min(1, td[i] / 0.006 + 0.25)
        off = off - c.get("groove", 0.0012) * math.exp(-((td[i] - t[0]) / 0.0035) ** 2)
        P[i, :, 0] = pts[:, 0] + nrm[:, 0] * off
        P[i, :, 2] = pts[:, 1] + nrm[:, 1] * off
        P[i, :, 1] = t[i]
    fade = np.clip((td - e) / 0.05, 0, 1)[:, None]
    q = noise(P * [1, 1, 1.6], 0.16, seed + 5) * 0.65 + noise(P, 0.055, seed + 6) * 0.2
    P[..., 0] += nrm[:, 0] * q * wr * fade
    P[..., 2] += nrm[:, 1] * q * wr * fade
    P[:, -1] = P[:, 0]
    arc_y = np.concatenate([[0], np.cumsum(np.hypot(np.diff(t), np.diff(inset)))])
    uv = np.stack([np.repeat(arc_y[:, None], n, 1), np.repeat(s[None], m, 0)], -1)
    mask = np.repeat(np.exp(-((td - t[0]) / 0.0022) ** 2)[:, None], n, 1)
    V, F = [P.reshape(-1, 3)], [grid_faces(m, n)]
    U, M = [uv.reshape(-1, 2)], [mask.ravel()]
    # panels: rings from the seam to the medial segment of the front silhouette
    ks = 1 - np.concatenate([[0], np.geomspace(0.004, 1, 46)])
    ks[-1] = 0.0
    hx, hz = w / 2, h / 2
    ax, az = max(hx - hz, 0), max(hz - hx, 0)  # medial segment: long panels do not pinch to a point
    for end, i0 in ((0, 0), (1, m - 1)):
        ring = P[i0][:, [0, 2]]
        spine = np.stack([np.clip(ring[:, 0], -ax, ax), np.clip(ring[:, 1], -az, az)], 1)
        Q = np.zeros((len(ks), n, 3))
        for i, k in enumerate(ks):
            xz = spine + (ring - spine) * k
            dist = np.linalg.norm(ring - xz, axis=1)
            Q[i, :, 0], Q[i, :, 2] = xz[:, 0], xz[:, 1]
            dome = np.sqrt(np.clip(1 - (1 - np.minimum(dist / (e * 0.9), 1)) ** 2, 0, 1)) * t[0]
            pil = b_panel * (1 - (np.abs(xz[:, 0]) / hx) ** 2.4) * (1 - (np.abs(xz[:, 1]) / hz) ** 2.4)
            pk = puck * 0.45 * ruf[end] * corner_k * np.exp(-dist / 0.016) * np.minimum(1, dist / 0.005)
            Q[i, :, 1] = t[0] - dome - np.maximum(pil, 0) * np.clip(dist / 0.02, 0, 1) - pk
        world = np.stack([Q[..., 0], Q[..., 1] + 9 * end, Q[..., 2]], -1)
        qn = noise(world, 0.14, seed + 11) * 0.7 + noise(world, 0.05, seed + 12) * 0.2
        Q[..., 1] -= qn * wr * 0.8 * np.clip((1 - ks) / 0.12, 0, 1)[:, None]
        if end:
            Q[..., 1] = d - Q[..., 1]
        # the ring at the seam is duplicated: the crease between panel and body stays sharp
        F.append(grid_faces(len(ks), n, sum(len(x) for x in V), flip=not end))
        V.append(Q.reshape(-1, 3))
        U.append(np.stack([Q[..., 0], Q[..., 2]], -1).reshape(-1, 2))
        dr = np.linalg.norm(ring[None] - Q[..., [0, 2]], axis=2)
        M.append(np.exp(-(dr / 0.0022) ** 2).ravel())
    v = np.concatenate(V)
    v += [c["at"][0], c["at"][1] - d / 2, c["z0"] + h / 2]
    mk = np.concatenate(M)
    uvs = np.concatenate(U) + [0, seed * 0.0173]
    return make_object(name, v, np.concatenate(F), uvs, np.stack([mk, mk * 0], 1), material)


# --- tube / tag ---------------------------------------------------------------------------------------------------
def tube(c, name, material):
    pts = [np.array(p, float) for p in c["points"]]
    path = [pts[0]]
    for a, b, d in zip(pts, pts[1:], pts[2:]):
        r = c["bend"]
        p0, p1 = b + (a - b) / np.linalg.norm(a - b) * r, b + (d - b) / np.linalg.norm(d - b) * r
        path += [(1 - k) ** 2 * p0 + 2 * k * (1 - k) * b + k * k * p1 for k in np.linspace(0, 1, 10)]
    path = np.array(path + [pts[-1]])
    v, uv, sides = [], [], 24
    up = np.array(c.get("side", [0, 1, 0]), float)
    for i, p in enumerate(path):
        tg = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        tg /= np.linalg.norm(tg)
        x = np.cross(tg, up)
        x /= np.linalg.norm(x)
        y = np.cross(tg, x)
        for a in np.linspace(0, 2 * math.pi, sides + 1):
            v.append(p + c["radius"] * (x * math.cos(a) + y * math.sin(a)))
            uv.append((a, i))
    v = np.array(v)
    f = grid_faces(len(path), sides + 1)
    return make_object(name, v, f, np.array(uv, float), np.zeros((len(v), 2)), material, front=None)


def tag(c, name, material):
    w, h = c["size"]
    x0, y0, z0 = c["at"]
    nu, nv = 24, 16
    u, t = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="xy")
    V, F, U = [], [], []
    for k, sign in enumerate((1, -1)):
        x = x0 + (u - 0.5) * w * sign
        # leaves the crease, falls over the cushion edge, corners lift slightly
        out = 0.004 + 0.012 * np.sin(t * math.pi * 0.62) + 0.0022 * np.sin(u * 5 * sign + 1) * t
        y = y0 - out - (0.0007 if sign > 0 else -0.0007)
        z = z0 - h * t + 0.0015 * np.cos(u * 6 * sign) * t
        V.append(np.stack([x, y, z], -1).reshape(-1, 3))
        F.append(grid_faces(nv, nu, k * nu * nv, flip=True))
        U.append(np.stack([u, 1 - t], -1).reshape(-1, 2))
    v = np.concatenate(V)
    return make_object(name, v, np.concatenate(F), np.concatenate(U), np.zeros((len(v), 2)), material, c["texture"])


# --- curtain ------------------------------------------------------------------------------------------------------
def smooth(a, sigma):
    k = np.arange(-int(4 * sigma) - 1, int(4 * sigma) + 2)
    g = np.exp(-0.5 * (k / sigma) ** 2)
    return np.convolve(np.pad(a, len(k) // 2, mode="reflect"), g / g.sum(), mode="valid")


def curtain(c, name, material):
    pr = c["profile"]
    img = bpy.data.images.load(str(ROOT / pr["image"]))
    W, H = img.size
    px = np.empty(W * H * 4, np.float32)
    img.pixels.foreach_get(px)
    lum = px.reshape(H, W, 4)[::-1, :, :3] @ [0.3, 0.5, 0.2]
    cam = pr["camera"]
    pos, tgt = np.array(cam["position"]), np.array(cam["target"])
    fwd = (tgt - pos) / np.linalg.norm(tgt - pos)
    right = np.cross(fwd, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    foc = H / 2 / math.tan(math.radians(cam["fov_v"] / 2))
    dx = 0.005
    x0, x1 = c["x"]
    xs = np.arange(x0, x1 + dx / 2, dx)
    levels = []
    for row in pr["rows"]:
        ray = fwd - up * ((row - H / 2) / foc)
        z = pos[2] + ray[2] * (c["y"] - pos[1]) / ray[1]
        rel = np.stack([xs, np.full_like(xs, c["y"]), np.full_like(xs, z)], 1) - pos
        col = rel @ right / (rel @ fwd) * foc + W / 2
        col = (W - 1) - np.abs(col % (2 * (W - 1)) - (W - 1))  # mirror the pleats beyond the frame, both ways
        band = lum[row - 25:row + 25].mean(0)
        i = smooth(np.interp(col, np.arange(W), band), 1.6)
        slope = i - smooth(i, 0.22 / dx)
        slope = np.clip(slope / slope.std(), -1.7, 1.7) * c["slope"]
        y = np.cumsum(slope) * dx
        y -= smooth(y, 0.16 / dx)
        y = smooth(y, 0.011 / dx)  # cloth bends, it does not crease
        levels.append((z, np.clip(y, -c["amplitude"], c["amplitude"])))
    levels.sort(key=lambda l: l[0])
    zs = np.concatenate([np.linspace(0.0, 0.09, 8), np.linspace(0.13, c["height"], 70)]) + c.get("clearance", 0.012)
    P = np.zeros((len(zs), len(xs), 3))
    lz, ly = np.array([l[0] for l in levels]), np.array([l[1] for l in levels])
    for i, z in enumerate(zs):
        k = int(np.clip(np.searchsorted(lz, z), 1, len(lz) - 1))
        f = float(np.clip((z - lz[k - 1]) / (lz[k] - lz[k - 1]), 0, 1))
        y = ly[k - 1] * (1 - f) + ly[k] * f
        low = max(0.0, 1 - z / 0.9)
        P[i, :, 0] = xs + 0.012 * np.sin(xs * 9 + 1) * low
        P[i, :, 1] = c["y"] - y * (1 + 0.15 * low)
        P[i, :, 2] = z
    hem = noise(np.stack([xs, xs * 0], 1), 0.25, 4) * 0.004
    P[..., 2] += hem[None] * np.clip(1 - zs / 0.5, 0, 1)[:, None]
    P[..., 1] += noise(P * [1, 1, 0.35], 0.22, 9) * 0.004
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[40], axis=0), axis=1))])
    uv = np.stack([np.repeat(zs[:, None], len(xs), 1), np.repeat(arc[None], len(zs), 0)], -1).reshape(-1, 2)
    stitch = np.exp(-((zs - 0.08) / 0.006) ** 2)
    uv2 = np.stack([np.repeat(stitch[:, None], len(xs), 1).ravel(), np.zeros(P.shape[0] * P.shape[1])], 1)
    return make_object(name, P.reshape(-1, 3), grid_faces(len(zs), len(xs)), uv, uv2, material, front=True)


# --- rug ----------------------------------------------------------------------------------------------------------
def rug_tile(c, name, material, variant):
    r = np.random.default_rng(100 + variant)
    size, sp = c["size"], c["spacing"]
    k = round(size / sp)
    gx, gy = np.meshgrid(np.arange(k), np.arange(k))
    root = (np.stack([gx, gy], -1).reshape(-1, 2) + 0.5 + r.uniform(-0.42, 0.42, (k * k, 2))) * sp - size / 2
    n, seg, sides = len(root), c.get("segments", 5), c.get("sides", 4)
    head = r.uniform(0, 6.283, n)
    curl = r.normal(0, 1, n) * c["curl"]
    lift = r.uniform(0.75, 1.15, n)
    length = c["length"] * r.uniform(0.75, 1.25, n)
    pos = np.concatenate([root, np.zeros((n, 1))], 1)
    path = [pos.copy()]
    for i in range(seg):
        f = (i + 0.5) / seg
        el = 1.35 * lift * (1 - f) ** 0.8 - 0.55 * f  # rises, then lies over its neighbours
        a = head + curl * f
        pos = pos + np.stack([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el), np.sin(el)], 1) * (length / seg)[:, None]
        path.append(pos.copy())
    path = np.stack(path, 1)
    path[..., 2] = np.maximum(path[..., 2], 0.001)
    tg = np.gradient(path, axis=1)
    tg /= np.linalg.norm(tg, axis=2, keepdims=True)
    x = np.cross(tg, [0.13, 0.21, 0.97])
    x /= np.linalg.norm(x, axis=2, keepdims=True)
    y = np.cross(tg, x)
    rad = c["radius"] * np.array([1.0] * seg + [0.55])[None, :, None, None] * r.uniform(0.8, 1.2, (n, 1, 1, 1))
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)[None, None, :, None]
    ring = path[:, :, None] + rad * (x[:, :, None] * np.cos(a) + y[:, :, None] * np.sin(a))
    v = ring.reshape(-1, 3)
    faces = []
    base = np.arange(n) * (seg + 1) * sides
    for i in range(seg):
        for j in range(sides):
            j2 = (j + 1) % sides
            faces.append(np.stack([base + i * sides + j, base + i * sides + j2, base + (i + 1) * sides + j2,
                                   base + (i + 1) * sides + j], 1))
    faces = np.concatenate(faces)
    top = c["length"] * 0.5
    uv2 = np.stack([np.repeat(r.uniform(0, 1, n), (seg + 1) * sides), 1 - np.clip(v[:, 2] / top, 0, 1)], 1)  # glTF export flips V
    uv = np.repeat(root, (seg + 1) * sides, axis=0)
    return make_object(name, v, faces, uv, uv2, material, front=None)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    spec = json.loads((ROOT / argv[0]).read_text(encoding="utf8"))
    only = argv[1].split(",") if len(argv) > 1 else list(spec["models"])
    for model in only:
        m = spec["models"][model]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for item in m["items"]:
            kind, name = item["kind"], item["name"]
            mat = item.get("material", m.get("material", "corduroy"))
            if kind == "rug_tile":
                for i in range(item["variants"]):
                    rug_tile(item, f"{name}_{i}", mat, i)
            else:
                {"cushion": cushion, "tube": tube, "tag": tag, "curtain": curtain}[kind](item, name, mat)
        out = ROOT / m["output"]
        out.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_apply=True)
        for ob in bpy.context.scene.objects:
            co = np.array([v.co[:] for v in ob.data.vertices])
            print("SOFT", model, ob.name, "min", co.min(0).round(3), "max", co.max(0).round(3), "quads", len(ob.data.polygons))


main()
