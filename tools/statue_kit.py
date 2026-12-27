"""Shared pieces for the statue generators that run inside Blender (modelos/<figure>_statue_gen.py): parametric grids,
tubes gathered into one mesh, smooth paths, stone wear as functions of position, base mesh loading, export.

Use from a generator started with `blender -b --factory-startup --python <gen>.py`:
    sys.path.insert(0, os.path.join(ROOT, "tools")); import statue_kit as K
Axes as in Sculta: metres, Z up, front = -y. Only numpy and bpy (Blender's Python has no scipy or Pillow).
"""
import math
import os

import bmesh
import bpy
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_MESHES = os.path.join(ROOT, "assets/external/human_base_meshes/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend")


# ---------------------------------------------------------------- curves
def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def gauss(a, sigma, axis, wrap=False):
    """Gaussian blur along one axis, sigma in samples."""
    n = max(1, int(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-n, n + 1) / max(sigma, 1e-6)) ** 2)
    pad = [(0, 0)] * a.ndim
    pad[axis] = (n, n)
    p = np.pad(a, pad, mode="wrap" if wrap else "edge")
    return np.apply_along_axis(lambda v: np.convolve(v, k / k.sum(), "valid"), axis, p)


def path(pts, n, closed=False):
    """Catmull-Rom through pts, n samples evenly spaced along the length."""
    p = np.array(pts, float)
    p = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        a, b, c, d = p[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.vstack(out + [p[-2][None]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, out[:, k]) for k in range(out.shape[1])], 1)


def table(x, knots, sigma=0.0):
    """Piecewise-linear table [(x, y), ...] read at x, its corners rounded over sigma (same unit as x). The end slopes
    go on outside the table when sigma > 0."""
    k = np.array(sorted(tuple(r) for r in knots), float)
    if not sigma:
        return np.interp(x, k[:, 0], k[:, 1])
    step, n = sigma / 6, 18
    g = np.arange(k[0, 0] - 30 * sigma, k[-1, 0] + 30 * sigma, step)
    s0 = (k[1, 1] - k[0, 1]) / (k[1, 0] - k[0, 0])
    s1 = (k[-1, 1] - k[-2, 1]) / (k[-1, 0] - k[-2, 0])
    y = np.interp(g, k[:, 0], k[:, 1]) + s0 * np.minimum(g - k[0, 0], 0) + s1 * np.maximum(g - k[-1, 0], 0)
    w = np.exp(-0.5 * (np.arange(-n, n + 1) / 6) ** 2)
    return np.interp(x, g[n:-n], np.convolve(y, w / w.sum(), "valid"))


def line_dist(q, p):
    """Distance of points q[n, 2 or 3] to a polyline and the position 0..1 along it."""
    best, pos = np.full(len(q), 1e9), np.zeros(len(q))
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        k = np.clip(((q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-12), 0, 1)
        d = np.linalg.norm(q - a - k[:, None] * (b - a), axis=1)
        m = d < best
        best[m], pos[m] = d[m], ((i + k) / (len(p) - 1))[m]
    return best, pos


# ---------------------------------------------------------------- noise and wear, functions of position only
def _hash(i, seed):
    """Three uniform numbers per integer lattice point i[..., 3]."""
    i = i.astype(np.int64)
    h = (i[..., 0] * 73856093) ^ (i[..., 1] * 19349663) ^ (i[..., 2] * 83492791) ^ (seed * 264443576)
    out = []
    for k in (0x5bd1e995, 0x27d4eb2d, 0x165667b1):
        g = (h * k) & 0xffffffff
        g = ((g ^ (g >> 15)) * 0x2c1b3c6d) & 0xffffffff
        g = ((g ^ (g >> 12)) * 0x297a2d39) & 0xffffffff
        out.append(((g ^ (g >> 15)) & 0xffffffff) / 4294967296.0)
    return np.stack(out, -1)


def noise(p, seed=1):
    """Smooth value noise in -1..1."""
    i = np.floor(p)
    f = p - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    out = np.zeros(p.shape[:-1])
    for c in np.ndindex(2, 2, 2):
        w = np.prod(np.where(np.array(c) == 1, f, 1 - f), -1)
        out += w * _hash(i + np.array(c), seed)[..., 0]
    return 2 * out - 1


def fbm(p, scale, seed=1, octaves=4):
    p = np.asarray(p, float)
    out, amp, tot = 0.0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * noise(p * scale * 2.03 ** k + 17.3 * k, seed + k)
        tot += amp
        amp *= 0.5
    return out / tot


def cells(p, seed=1):
    """Voronoi of a jittered lattice: distance to the nearest and second nearest point, and a random value per cell."""
    p = np.asarray(p, float)
    out = [np.zeros(len(p)) for _ in range(3)]
    for s in range(0, len(p), 100000):
        q = p[s:s + 100000]
        i = np.floor(q)
        f1, f2, val = np.full(len(q), 9.0), np.full(len(q), 9.0), np.zeros(len(q))
        for c in np.ndindex(3, 3, 3):
            j = i + np.array(c) - 1
            h = _hash(j, seed)
            d = np.linalg.norm(j + h - q, axis=1)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            val = np.where(near, h[:, 0], val)
            f1 = np.where(near, d, f1)
        for o, v in zip(out, (f1, f2, val)):
            o[s:s + 100000] = v
    return out


def _warp(p, seed):
    return p + 0.10 * np.stack([fbm(p, 2.6, seed + 11 * k) for k in range(3)], -1) + \
        0.02 * np.stack([fbm(p, 11.0, seed + 40 + k, 2) for k in range(3)], -1)


def plates(p, scale=1.2, edge=0.016, seed=3):
    """-1..1 constant height per crack cell (same scale and seed as `cracks`), falling to 0 at its edges over `edge` metres."""
    f1, f2, val = cells(_warp(p, seed) * scale, seed)
    return (2 * val - 1) * smooth((f2 - f1) / scale / edge)


def cracks(p, scale=1.2, width=0.022, amount=0.5, seed=3):
    """0..1 network of broken lines: edges of warped cells, present only where a slow noise lets them. scale = cells per
    metre, width in metres, amount = share of the lines that stay."""
    f1, f2, _ = cells(_warp(p, seed) * scale, seed)
    line = np.exp(-(((f2 - f1) / scale) / width) ** 2)
    return line * smooth((fbm(p, 0.9, seed + 5, 3) + 2 * amount - 1) / 0.12 + 0.5)


def pits(p, scale=3.0, radius=0.035, share=0.35, seed=8):
    """0..1 small holes: one candidate per lattice cell of 1/scale metres, a share of them present, varied radius."""
    q = p * scale
    i = np.floor(q)
    out = np.zeros(len(p))
    warp = 1 + 0.35 * fbm(p, 9.0, seed + 3, 2)
    for c in np.ndindex(3, 3, 3):
        j = i + np.array(c) - 1
        h, g = _hash(j, seed), _hash(j, seed + 71)
        r = radius * (0.35 + 0.9 * g[:, 1] ** 2) * (g[:, 0] < share)
        d = np.linalg.norm((j + h - q) / scale, axis=1) * warp
        out = np.maximum(out, smooth((r - d) / np.maximum(0.6 * r, 1e-6)) * (r > 0))
    return out


# ---------------------------------------------------------------- meshes
class Part:
    """Vertices and faces gathered into one mesh object."""

    def __init__(self, name):
        self.name, self.v, self.f, self.n = name, [], [], 0

    def grid(self, P, wrap=False, flip=False):
        """P[u, v, 3]; wrap closes u. Faces look along du x dv; flip turns them."""
        nu, nv = P.shape[:2]
        idx = np.arange(nu * nv).reshape(nu, nv) + self.n
        a = np.vstack([idx, idx[:1]]) if wrap else idx
        q = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        self.f.append(q[:, ::-1] if flip else q)
        self.v.append(P.reshape(-1, 3))
        self.n += nu * nv

    def solid(self, P, wrap=True):
        """Closed grid with the faces turned outward whatever its handedness (sign of the enclosed volume)."""
        Q = np.concatenate([P, P[:1]]) if wrap else P
        a, b, c, d = Q[:-1, :-1], Q[1:, :-1], Q[1:, 1:], Q[:-1, 1:]
        o = P.reshape(-1, 3).mean(0)
        vol = (np.cross(b - o, c - o) * (a - o)).sum() + (np.cross(c - o, d - o) * (a - o)).sum()
        self.grid(P, wrap=wrap, flip=vol < 0)

    def tube(self, p, radius, sides=10, flat=1.0, side_dir=(1.0, 0.13, 0.0)):
        """Closed tube along p[n, 3]; radius scalar, [n] or [n, sides]; flat scales the thickness across side_dir."""
        n = len(p)
        r = np.asarray(radius, float)
        r = r.T if r.ndim == 2 else np.broadcast_to(r, (n,))[None]
        T = np.gradient(p, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        U = np.zeros_like(T)
        u = np.array(side_dir, float)
        for i in range(n):
            u = u - T[i] * (u @ T[i])
            u /= np.linalg.norm(u)
            U[i] = u
        W = np.cross(T, U)
        a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        P = p[None] + r[:, :, None] * (np.cos(a)[:, None, None] * U[None] + flat * np.sin(a)[:, None, None] * W[None])
        self.solid(np.concatenate([np.repeat(p[None, :1], sides, 0), P, np.repeat(p[None, -1:], sides, 0)], 1))

    def build(self, dist=1e-5):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(np.vstack(self.v).tolist(), [], np.vstack(self.f).tolist())
        me.validate()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        clean(ob, dist)
        return ob


def grid_normals(P, wrap=False):
    """Normals of a grid P[u, v, 3] (du x dv)."""
    du = np.roll(P, -1, 0) - np.roll(P, 1, 0) if wrap else np.gradient(P, axis=0)
    n = np.cross(du, np.gradient(P, axis=1))
    return n / np.maximum(np.linalg.norm(n, axis=-1), 1e-9)[..., None]


def clean(ob, dist):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bm.to_mesh(ob.data)
    bm.free()
    shade_smooth(ob)


def shade_smooth(ob):
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))


def coords(ob):
    co = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def set_coords(ob, co):
    ob.data.vertices.foreach_set("co", np.asarray(co).ravel())
    ob.data.update()


def normals(ob):
    ob.data.update()
    n = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertex_normals.foreach_get("vector", n)
    return n.reshape(-1, 3)


def delete_verts(ob, mask):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(mask)], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def refine(ob, longest):
    """One subdivision of the edges longer than `longest` metres, so that carving there has points to move."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    long = [e for e in bm.edges if e.calc_length() > longest]
    bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    shade_smooth(ob)


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def modifier(ob, kind, **kw):
    m = ob.modifiers.new("m", kind)
    for k, v in kw.items():
        setattr(m, k, v)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=m.name)


def decimate(ob, cap):
    now = tris(ob)
    if now > cap:
        modifier(ob, "DECIMATE", ratio=cap / now)
        shade_smooth(ob)
    return ob


def load_base(names, level):
    """Objects of the Blender Studio base mesh bundle (CC0) as plain meshes in the axes of the first one (the bundle lays
    them out side by side), Multires baked at `level`."""
    with bpy.data.libraries.load(BASE_MESHES, link=False) as (src, dst):
        missing = [n for n in names if n not in src.objects]
        if missing:
            raise SystemExit("not in the base mesh bundle: %s" % missing)
        dst.objects = list(names)
    obs = list(dst.objects)
    for o in obs:
        bpy.context.scene.collection.objects.link(o)
        for m in o.modifiers:
            if m.type == "MULTIRES":
                m.levels = m.render_levels = min(level, m.total_levels)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out, home = [], obs[0].matrix_world.inverted()
    for o in obs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(home @ o.matrix_world)
        out.append(bpy.data.objects.new(o.name + ".baked", me))
    for o in obs:
        bpy.data.objects.remove(o)
    for o in out:
        bpy.context.scene.collection.objects.link(o)
        shade_smooth(o)
    return out


def export(filepath, objs, material="sandstone"):
    mat = bpy.data.materials.get(material) or bpy.data.materials.new(material)
    bpy.ops.object.select_all(action="DESELECT")
    total = 0
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        o.select_set(True)
        total += tris(o)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=filepath, use_selection=True, export_yup=True, export_apply=True,
                              export_normals=True, export_texcoords=False, export_materials="EXPORT")
    print("STATUE %s: %d tris" % (os.path.basename(filepath), total))
