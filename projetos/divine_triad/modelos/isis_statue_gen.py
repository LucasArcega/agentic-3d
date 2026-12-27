"""Isis statue: skirt, under-bust band, collar, jewellery, braided wig and Hathor crown over the posed MPFB body.

Run (Blender 4.5, no window), after tools/blender_figure.py wrote the raw body:
  blender -b --factory-startup --python projetos/divine_triad/modelos/isis_statue_gen.py
Reads   build/assets/divine_triad/isis_statue_body.raw.glb (modelos/isis_statue_body.body.json)
Writes  gerado/isis_statue_body.glb       skin that stays visible (feet lowered to the pedestal, covered parts removed)
        gerado/isis_statue_dress.glb      skirt with sculpted folds, under-bust band, broad collar, bands
        gerado/isis_statue_headdress.glb  braided wig, modius, uraeus, disc and horns, earrings
Axes as in Sculta: metres, Z up, front = -y, _l = the figure's left (+x). Numbers were read on the 4K views
(360/isis/): x from the front view, y as the mean of the two profiles (they disagree by up to 0.35 m).
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RAW = os.path.join(ROOT, "build/assets/divine_triad/isis_statue_body.raw.glb")
OUT = os.path.join(ROOT, "projetos/divine_triad/gerado/isis_statue_%s.glb")
FLOOR = 2.05          # pedestal top
CX = 0.15             # head and crown axis x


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


def interp_path(pts, n):
    """Catmull-Rom through pts, n samples evenly spaced along the length."""
    p = np.array(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        a, b, c, d = p[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.vstack(out + [p[-2][None]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, out[:, k]) for k in range(out.shape[1])], 1), s[-1]


class Part:
    """Vertices and faces gathered into one mesh object."""

    def __init__(self, name):
        self.name, self.v, self.f, self.n = name, [], [], 0

    def grid(self, P, wrap=False, flip=False):
        """P[u, v, 3]; wrap closes u."""
        nu, nv = P.shape[:2]
        idx = np.arange(nu * nv).reshape(nu, nv) + self.n
        a = np.vstack([idx, idx[:1]]) if wrap else idx
        q = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
        self.f.append(q[:, ::-1] if flip else q)
        self.v.append(P.reshape(-1, 3))
        self.n += nu * nv

    def tube(self, path, radius, sides=10, flat=1.0, side_dir=None):
        """Closed tube along path[n, 3]; radius scalar or [n]; flat scales the thickness across side_dir."""
        n = len(path)
        r = np.asarray(radius, float)               # scalar, [n] or [n, sides]
        r = r.T if r.ndim == 2 else np.broadcast_to(r, (n,))[None]
        T = np.gradient(path, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        U = np.zeros_like(T)
        u = np.array(side_dir if side_dir is not None else (1.0, 0.13, 0.0))
        for i in range(n):
            u = u - T[i] * (u @ T[i])
            u /= np.linalg.norm(u)
            U[i] = u
        W = np.cross(T, U)
        a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        P = path[None] + r[:, :, None] * (np.cos(a)[:, None, None] * U[None]
                                             + flat * np.sin(a)[:, None, None] * W[None])
        ends = [np.repeat(path[None, :1], sides, 0), np.repeat(path[None, -1:], sides, 0)]
        self.grid(np.concatenate([ends[0], P, ends[1]], 1), wrap=True)

    def lathe(self, prof, cx, cy, sides=96):
        """prof [(radius, z)] bottom to top."""
        p = np.array(prof, float)
        a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
        P = np.stack([cx + p[None, :, 0] * np.cos(a)[:, None], cy + p[None, :, 0] * np.sin(a)[:, None],
                      np.repeat(p[None, :, 1], sides, 0)], -1)
        self.grid(P, wrap=True)

    def build(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(np.vstack(self.v).tolist(), [], np.vstack(self.f).tolist())
        me.validate()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        clean(ob, 1e-5)
        return ob


def clean(ob, dist):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))


def decimate(ob, tris):
    now = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if now > tris:
        m = ob.modifiers.new("dec", "DECIMATE")
        m.ratio = tris / now
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=m.name)
    return ob


def export(name, objs):
    mat = bpy.data.materials.get("sandstone") or bpy.data.materials.new("sandstone")
    bpy.ops.object.select_all(action="DESELECT")
    tris = 0
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.select_set(True)
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=OUT % name, use_selection=True, export_yup=True, export_apply=True,
                              export_normals=True, export_materials="EXPORT")
    print("ISIS %s: %d tris" % (name, tris))


# ---------------------------------------------------------------- body
def coords(ob):
    co = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def islands(ob):
    """Connected-component label of every vertex."""
    e = np.empty(len(ob.data.edges) * 2, int)
    ob.data.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    lab = np.arange(len(ob.data.vertices))
    while True:
        low = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        new = lab.copy()
        np.minimum.at(new, e[:, 0], low)
        np.minimum.at(new, e[:, 1], low)
        new = new[new]
        if (new == lab).all():
            return lab
        lab = new


def line_dist(q, path):
    """Distance of points q[n, 2] to a polyline and the position 0..1 along it."""
    best, pos = np.full(len(q), 1e9), np.zeros(len(q))
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        k = np.clip(((q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-12), 0, 1)
        d = np.linalg.norm(q - a - k[:, None] * (b - a), axis=1)
        m = d < best
        best[m], pos[m] = d[m], ((i + k) / (len(path) - 1))[m]
    return best, pos


def refine(ob, box, passes):
    """Subdivide the faces inside box ((x0, x1), (y0, y1), (z0, z1)): the body mesh is too coarse for a carved line."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _ in range(passes):
        ed = [e for e in bm.edges if all(a <= c <= b for v in e.verts for c, (a, b) in zip(v.co, box))]
        bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    # flat subdivision keeps the old facets, which show as ripples in raking light
    vs = [v for v in bm.verts if not v.is_boundary and all(lo <= c <= hi for c, (lo, hi) in zip(v.co, box))]
    for _ in range(4):
        bmesh.ops.smooth_vert(bm, verts=vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))


def carve_face(ob):
    """Large carved eyes (lid rims, crease, iris, pupil) and brows, drawn on the front view around each eyeball."""
    lab, co = islands(ob), coords(ob)
    box = (co[:, 2] > 12.7) & (co[:, 2] < 13.4) & (co[:, 1] < 0)
    ids, cnt = np.unique(lab[box], return_counts=True)
    lash = [i for i, c in zip(ids, cnt) if c < 300]         # the eye helpers bring the eyelash cards along
    balls = sorted((i for i, c in zip(ids, cnt) if 300 <= c < 2000), key=lambda i: co[lab == i, 0].mean())
    assert len(balls) == 2, (ids, cnt)
    eyes = [(co[lab == i].min(0) + co[lab == i].max(0)) / 2 for i in balls]
    for c in eyes:                                          # skin and eyeball share the field, so the lids still close
        d = co[:, [0, 2]] - c[[0, 2]]
        g = np.exp(-(np.linalg.norm(d, axis=1) / 0.20) ** 2) * (co[:, 1] < 0.02) * (co[:, 2] > 12.4)
        co[:, 0] += g * (0.65 * d[:, 0] + math.copysign(0.02, c[0] - CX))
        co[:, 2] += g * 0.30 * d[:, 1]
    ob.data.vertices.foreach_set("co", co.ravel())
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(np.isin(lab, lash))], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    refine(ob, ((CX - 0.56, CX + 0.56), (-1.0, 0.0), (12.75, 13.42)), 1)
    refine(ob, ((CX - 0.48, CX + 0.48), (-1.0, -0.15), (12.98, 13.36)), 1)
    lab, co = islands(ob), coords(ob)
    size = np.bincount(lab, minlength=len(lab))
    skin = lab == size.argmax()
    ob.data.update()
    tree = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())
    first = [p.vertices[0] for p in ob.data.polygons]
    dy = np.zeros(len(co))
    for c0 in eyes:
        sd = math.copysign(1, c0[0] - CX)
        c = np.array((c0[0] + sd * 0.02, c0[2]))
        up, lo = [], []
        for u in np.linspace(-0.19, 0.19, 77):              # opening of the lids: where the eyeball is the first hit
            zs = [z for z in np.linspace(-0.12, 0.12, 121)
                  if (h := tree.ray_cast(Vector((c[0] + sd * u, -4, c[1] + z)), Vector((0, 1, 0))))[2] is not None
                  and not skin[first[h[2]]]]
            if zs:
                up.append((u, max(zs)))
                lo.append((u, min(zs)))
        up, lo = np.array(up), np.array(lo)
        print("EYE side %+d centre %s opening u %.3f..%.3f, z %.3f..%.3f" % (sd, c.round(3), up[0, 0], up[-1, 0],
                                                                        lo[:, 1].min(), up[:, 1].max()))
        q = np.stack([(co[:, 0] - c[0]) * sd, co[:, 2] - c[1]], 1)
        near = skin & (np.abs(q[:, 0]) < 0.30) & (np.abs(q[:, 1]) < 0.26) & (co[:, 1] < -0.12)

        def stroke(pts, w, h, ends=0.12, n=40):
            d, t = line_dist(q[near], interp_path(pts, n)[0])
            dy[near] -= h * np.exp(-(d / w) ** 2) * smooth(np.minimum(t, 1 - t) / ends + 0.05)
        k = np.linspace(0, len(up) - 1, 7).round().astype(int)
        U, L = up[k], lo[k]
        out = [(U[-1, 0] + 0.05, U[-1, 1] - 0.012)]         # the upper lid runs past the outer corner
        stroke([*(U + (0, 0.010)), *out], 0.010, 0.014, 0.05)
        stroke(L - (0, 0.008), 0.009, 0.009)
        bow = np.sin(np.linspace(0, math.pi, 7))
        stroke([*(U + np.stack([0 * bow, 0.022 + 0.022 * bow], 1)), (U[-1, 0] + 0.045, U[-1, 1] + 0.012)], 0.008, -0.013)
        stroke([(-.18, .105), (-.10, .135), (0, .152), (.10, .135), (.18, .085), (.23, .035)], 0.017, 0.020, 0.25)
        stroke([(-.16, .085), (-.08, .112), (.01, .126), (.10, .108), (.17, .06)], 0.012, -0.007, 0.25)
        ball = (lab == lab[np.flatnonzero(~skin)[np.linalg.norm(q[~skin], axis=1).argmin()]])
        d = np.linalg.norm(q[ball] - (0, 0.016), axis=1)
        front = co[ball, 1] < c0[1]
        dy[ball] += front * (0.007 * np.exp(-((d - 0.058) / 0.006) ** 2)        # iris ring
                             + 0.016 * smooth((0.022 - d) / 0.012)              # drilled pupil
                             + 0.003 * smooth((0.054 - d) / 0.008))
    co[:, 1] += dy
    ob.data.vertices.foreach_set("co", co.ravel())
    ob.data.update()


def load_body():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=RAW)
    ob = next(o for o in bpy.data.objects if o.type == "MESH")
    ob.data.transform(ob.matrix_world)
    ob.parent = None
    ob.matrix_world.identity()
    clean(ob, 1e-5)
    co = coords(ob)
    # both soles down to the pedestal: the calves give the missing length, the skirt hides them
    leg = (co[:, 2] < 6.0) & (co[:, 0] < 1.33)
    right = leg & (co[:, 1] < np.interp(co[:, 2], [2.0, 3.2, 6.0], [-0.60, -0.45, -0.35]))
    right &= ~((co[:, 2] < 2.9) & (co[:, 0] > 0.36) & (co[:, 1] > -1.15))      # toes of the back foot
    for m, dy, cx, wide in ((right, 0.0, 0.0, 1.30), (leg & ~right, 0.12, 0.69, 1.22)):
        sole = co[m, 2].min()
        w = smooth((6.0 - co[m, 2]) / 2.6)
        co[m, 2] += w * (FLOOR - 0.02 - sole)
        co[m, 1] += w * dy
        # statue feet are broader than the human ones: widened on their own axis, up to the ankle
        w = smooth((3.1 - co[m, 2]) / 0.7)
        low = m & (co[:, 2] < 2.5)
        mid = 0.5 * (co[low, 0].min() + co[low, 0].max())
        co[m, 0] += w * (cx - mid + (co[m, 0] - mid) * (wide - 1))
        co[m, 2] += w * (co[m, 2] - FLOOR) * 0.14
        y0, y1 = co[low, 1].max(), co[low, 1].min()                 # and flat on the block: the toes come down too
        toe = low & (co[:, 1] < y1 + 0.25 * (y0 - y1))
        co[m, 2] -= w * (co[toe, 2].min() - FLOOR + 0.02) * np.clip((y0 - co[m, 1]) / (0.8 * (y0 - y1)), 0, 1)
        foot = co[m & (co[:, 2] < 2.5), 1]
        print("FOOT sole %.2f, toe y %.2f, heel y %.2f" % (sole, foot.min(), foot.max()))
    # head: the neck bone does not shorten, so the skull comes down and grows to the measured eye-chin distance
    m = (co[:, 2] > 11.95) & (np.abs(co[:, 0] - CX) < 0.62)
    w = smooth((co[m, 2] - 11.95) / 0.75) * smooth((0.62 - np.abs(co[m, 0] - CX)) / 0.12)
    pivot = np.array((CX, 0.15, 13.1))
    co[m] = pivot + (co[m] - pivot) * (1 + 0.09 * w[:, None])
    co[m, 2] -= 0.13 * w
    co[m, 1] -= 0.08 * w
    # hollow of the back and narrow waist, measured on the profile where no arm hides them (Perfil_Direito)
    trunk = smooth((1.0 - np.abs(co[:, 0] - CX)) / 0.2) * (co[:, 1] > -0.75)
    waist = np.exp(-((co[:, 2] - 9.85) / 0.62) ** 2) * trunk
    co[:, 1] -= 0.27 * waist * smooth((co[:, 1] - 0.20) / 0.45)
    co[:, 0] = CX + (co[:, 0] - CX) * (1 - 0.08 * waist)
    # furrow of the spine between the long back muscles, from the skirt up under the wig
    back = smooth((co[:, 1] - 0.35) / 0.2) * smooth((co[:, 2] - 9.0) / 0.4) * smooth((11.3 - co[:, 2]) / 0.8) * trunk
    u = co[:, 0] - CX
    co[:, 1] += back * (0.035 * np.exp(-((np.abs(u) - 0.20) / 0.12) ** 2) - 0.065 * np.exp(-(u / 0.075) ** 2))
    ob.data.vertices.foreach_set("co", co.ravel())
    ob.data.update()
    ear = (co[:, 2] > 12.62) & (co[:, 2] < 13.30) & (co[:, 1] < 0.45)
    side = np.abs(co[:, 0] - CX)
    co[:, 0] += np.sign(co[:, 0] - CX) * ear * 0.075 * smooth((13.30 - co[:, 2]) / 0.12) * smooth((side - 0.44) / 0.05) * smooth((co[:, 1] - 0.03) / 0.20)
    ob.data.vertices.foreach_set("co", co.ravel())
    carve_face(ob)
    return ob


def cast(bvh, org, d, far=10.0):
    h = bvh.ray_cast(Vector(org), Vector(d), far)
    return None if h[0] is None else np.array(h[0])


# ---------------------------------------------------------------- skirt
# z: x min, x max (front view), y front, y back (mean of the profiles)
EXTENT = np.array([
    (2.05, -1.55, 1.68, -1.30, 1.98), (2.5, -1.34, 1.38, -1.36, 1.65), (3.0, -1.21, 1.24, -1.36, 1.44),
    (3.5, -1.13, 1.19, -1.29, 1.32), (4.0, -1.10, 1.19, -1.27, 1.25), (5.0, -1.08, 1.25, -1.30, 1.24),
    (5.5, -1.06, 1.28, -1.38, 1.20), (6.0, -1.03, 1.29, -1.42, 1.14), (6.5, -1.01, 1.29, -1.25, 1.12),
    (7.0, -1.01, 1.31, -1.09, 1.07), (7.5, -1.06, 1.35, -0.88, 1.10), (8.0, -1.13, 1.40, -0.64, 1.21),
    (8.5, -1.11, 1.38, -0.46, 1.24), (9.0, -0.94, 1.20, -0.45, 0.96), (9.5, -0.72, 1.02, -0.42, 0.72),
    (10.0, -0.55, 0.88, -0.40, 0.64)])
AX = np.array((0.12, 0.25))   # axis of the radial cloth surface
# folds as curves lying on the cloth: (height, half width, stretch, ...), stretch = (view, [(u, z), ...]) read off that
# view, u = image right in metres. A fold seen in two views is one curve with two stretches, so it turns the corner whole
R, V = 0.10, -0.09
FOLDS = [
    # shin of the bent leg: from the inner edge of the knee down and round, fanning out to the hem at her right side
    # (front x = -0.45 is left u = 0.65 on this cloth: both stretches must give the same height there)
    (.08, .08, ("front", [(.1, 6.0), (-.2, 5.3), (-.45, 4.7)]), ("left", [(.4, 4.25), (.1, 3.65), (-.3, 2.9), (-.85, 2.1)])),
    (.075, .09, ("front", [(.35, 5.5), (0, 4.85), (-.2, 4.45), (-.45, 3.97)]), ("left", [(.4, 3.5), (.1, 3.0), (-.42, 2.1)])),
    (.075, .09, ("front", [(.40, 4.8), (.05, 4.1), (-.2, 3.65), (-.45, 3.15)]), ("left", [(.4, 2.77), (.2, 2.48), (-.05, 2.1)])),
    (.07, .09, ("front", [(.42, 4.0), (.05, 3.4), (-.2, 3.05), (-.45, 2.65), (-.68, 2.3), (-.82, 2.1)])),
    # finer folds between the main ones
    (.035, .05, ("front", [(.25, 5.8), (-.1, 5.1), (-.45, 4.33)]), ("left", [(.4, 3.87), (.1, 3.33), (-.36, 2.5), (-.62, 2.1)])),
    (.035, .05, ("front", [(.38, 5.2), (.03, 4.5), (-.45, 3.56)]), ("left", [(.4, 3.13), (.15, 2.75), (-.23, 2.1)])),
    (.035, .05, ("front", [(.41, 4.4), (.05, 3.75), (-.45, 2.9), (-.75, 2.45), (-1.0, 2.1)])),
    (.05, .05, ("back", [(-.8, 5.3), (-.3, 5.95), (.35, 6.8), (.76, 7.3)])),
    (.05, .05, ("back", [(-.78, 4.25), (-.4, 4.85), (.25, 5.85), (.73, 6.55)])),
    (.05, .05, ("back", [(-.72, 3.0), (-.37, 3.75), (.15, 4.75), (.65, 5.7)])),
    (.05, .05, ("right", [(-.36, 5.6), (0, 6.3), (.42, 7.45)])),
    (.05, .05, ("right", [(-.36, 4.6), (0, 5.3), (.46, 6.6)])),
    # pleats of the standing leg
    (R, .07, ("front", [(.52, 7.0), (.50, 4.5), (.52, 3), (.6, 2.5)])),
    (R, .07, ("front", [(.70, 7.4), (.68, 5), (.74, 3.2), (.95, 2.1)])),
    # swags under the waist, groove between the thighs
    (.05, .07, ("front", [(-.55, 9.1), (-.1, 8.82), (.25, 8.75), (.6, 8.82), (1.0, 9.1)])),
    (.05, .07, ("front", [(-.4, 8.9), (0, 8.5), (.3, 8.36), (.55, 8.5), (.9, 8.95)])),
    (.05, .07, ("front", [(-.2, 8.6), (.1, 8.15), (.32, 7.95), (.55, 8.15), (.85, 8.7)])),
    (V, .14, ("front", [(.25, 8.0), (.38, 7.3), (.45, 6.6), (.44, 5.6)])),
    # her right side: drapes from the hip that hang in a V up to the knee, then the long pleats, fanning out at the hem
    (R, .08, ("left", [(-.50, 8.2), (-.25, 7.52), (.23, 6.70), (.81, 6.26)])),
    (R, .075, ("left", [(-.42, 7.65), (-.35, 7.4), (-.10, 6.8), (.15, 6.1), (.33, 5.66), (.84, 5.88), (1.15, 6.15)])),
    (R, .075, ("left", [(-.56, 7.5), (-.5, 7.1), (-.25, 5.9), (0, 5.0), (.06, 4.98), (.7, 5.6), (1.15, 6.05)])),
    (.09, .075, ("left", [(-.5, 6.8), (-.3, 5.9), (-.1, 5.0), (.02, 4.2), (.35, 4.75), (.65, 5.25), (1.0, 5.65)])),
    (.045, .05, ("left", [(-.30, 7.45), (-.2, 7.2), (.2, 6.35), (.5, 6.0), (.85, 6.05)])),
    (R, .07, ("left", [(-.64, 7.6), (-.44, 5.9), (-.28, 4.5), (-.42, 3.3), (-.98, 2.1)])),
    (R, .07, ("left", [(-.74, 7.9), (-.55, 6.0), (-.45, 4.4), (-.62, 3.1), (-1.12, 2.1)])),
    (.06, .05, ("left", [(-.76, 7.4), (-.66, 5.6), (-.60, 4.2), (-.78, 3.0), (-1.26, 2.1)])),
    (R, .07, ("left", [(-.84, 7.8), (-.80, 5), (-.93, 3.5), (-1.42, 2.1)])),
    (.04, .10, ("back", [(-.9, 8.25), (-.3, 8.55), (.4, 9.0), (.8, 9.35)])),
    (.06, .10, ("back", [(-.85, 6.9), (-.3, 7.5), (.4, 8.1), (.85, 8.45)])),
    (R, .10, ("back", [(-.8, 5.8), (-.2, 6.5), (.4, 7.2), (.78, 7.6)])),
    (R, .10, ("back", [(-.8, 4.85), (-.4, 5.4), (.3, 6.4), (.74, 6.95)])),
    (R, .10, ("back", [(-.75, 3.65), (-.4, 4.3), (.2, 5.3), (.72, 6.15)])),
    (R, .10, ("back", [(-.7, 2.3), (-.35, 3.2), (.1, 4.2), (.6, 5.3), (.8, 5.8)])),
    (R, .09, ("back", [(-.1, 2.1), (.2, 3.2), (.45, 4.2), (.6, 4.9)])),
    (R, .07, ("back", [(.65, 4.6), (.66, 3.6), (.78, 2.1)])),
    # her left side: diagonals from the hip to the front pleats, long pleats behind
    (R, .09, ("right", [(-.42, 6.85), (-.1, 7.6), (.3, 8.6), (.5, 9.2)])),
    (R, .10, ("right", [(-.36, 6.1), (0, 6.8), (.38, 7.8), (.62, 8.7)])),
    (R, .10, ("right", [(-.38, 5.05), (0, 5.8), (.45, 7.1)])),
    (R, .10, ("right", [(-.38, 4.1), (0, 4.8), (.48, 6.2)])),
    (R, .09, ("right", [(-.65, 2.4), (-.42, 3.1), (0, 4.0), (.3, 4.9)])),
    (R, .07, ("right", [(.0, 2.1), (.25, 3.6), (.5, 5.2)])),
    (R, .07, ("right", [(.4, 2.1), (.52, 3.6), (.66, 5.5), (.74, 6.8)])),
    (R, .07, ("right", [(.8, 2.1), (.76, 3.5), (.84, 5.5), (.9, 7.0)])),
    (R, .07, ("right", [(1.25, 2.1), (.98, 3.5), (1.0, 5.5), (1.0, 7.1)])),
]
# view -> image-right direction, direction toward the camera (x, y)
VIEW = {"front": ((1, 0), (0, -1)), "left": ((0, -1), (-1, 0)), "back": ((-1, 0), (0, 1)), "right": ((0, 1), (1, 0))}


def hull_radius(pts, th):
    """Distance from AX to the convex hull of 2D pts along each angle."""
    d = np.stack([np.cos(th), np.sin(th)], 1)
    h = ((pts - AX) @ d.T).max(0)              # support function
    c = d @ d.T                                # radius = min over n of h(n) / cos(angle between)
    return np.where(c > 0.02, h[None] / np.maximum(c, 0.02), 1e9).min(1)


def on_cloth(P, N, stretches, n=40):
    """The fold as a 3D curve on the cloth: every stretch projected along its view, joined in (angle, height)."""
    idx = []
    for view, pts in stretches:
        (rx, ry), (nx, ny) = VIEW[view]
        seen = np.argwhere(N[..., 0] * nx + N[..., 1] * ny > 0.08)
        q = P[seen[:, 0], seen[:, 1]]
        uz = np.stack([q[:, 0] * rx + q[:, 1] * ry, q[:, 2]], 1)
        for p in interp_path(pts, n)[0]:
            idx.append(seen[((uz - p) ** 2).sum(1).argmin()])
    idx = np.array(idx)
    th = np.unwrap(idx[:, 0] * 2 * math.pi / len(P)) * len(P) / (2 * math.pi)
    t = np.linspace(0, len(idx) - 1, 2 * len(idx))
    k = np.hanning(23)[1:-1] / np.hanning(23).sum()
    ij = [np.convolve(np.pad(np.interp(t, np.arange(len(idx)), a), 10, mode="reflect", reflect_type="odd"), k, "valid")
          for a in (th, idx[:, 1].astype(float))]
    j = np.clip(ij[1], 0, P.shape[1] - 1.001)           # bilinear: rounding to the grid leaves a ribbed fold
    a, b = np.floor(ij[0]).astype(int), j.astype(int)
    u, v = (ij[0] - a)[:, None], (j - b)[:, None]
    a0, a1 = a % len(P), (a + 1) % len(P)
    return (1 - u) * ((1 - v) * P[a0, b] + v * P[a0, b + 1]) + u * ((1 - v) * P[a1, b] + v * P[a1, b + 1])


def fold_field(P, N):
    """Signed displacement of every surface point, by its distance to the fold curves."""
    out = np.zeros(P.shape[:2])
    for h, w, *stretches in FOLDS:
        path = on_cloth(P, N, stretches)
        lo, hi = path.min(0) - 5 * w, path.max(0) + 5 * w
        m = ((P > lo) & (P < hi)).all(-1)
        q = P[m]
        best, pos = np.full(len(q), 1e9), np.zeros(len(q))
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            k = np.clip(((q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)
            d = np.linalg.norm(q - a - k[:, None] * (b - a), axis=1)
            s = d < best
            best[s], pos[s] = d[s], ((i + k) / (len(path) - 1))[s]
        # folds fade where they start; at the floor they run out through the hem
        first, last = stretches[0][1][0][1], stretches[-1][1][-1][1]
        fade = (1 if first < 2.35 else smooth(pos / 0.22)) * (1 if last < 2.35 else smooth((1 - pos) / 0.22))
        prof = np.exp(-(best / w) ** 2) - 0.55 * np.exp(-(best / (2.1 * w)) ** 2)
        out[m] += h * 2.0 * prof * fade
    return np.clip(out, -0.15, 0.18)


def normals(P):
    """Normals of a grid wrapped in u."""
    n = np.cross(np.roll(P, -1, 0) - np.roll(P, 1, 0), np.gradient(P, axis=1))
    return n / np.maximum(np.linalg.norm(n, axis=-1), 1e-9)[..., None]


def skirt(part, body):
    co = coords(body)
    torso = co[(co[:, 0] < 1.33) & (co[:, 0] > -1.3)]
    th = np.radians(np.arange(0, 360, 0.5))
    zs = np.arange(2.05, 10.01, 0.1)
    base = np.zeros((len(th), len(zs)))
    skins = np.zeros_like(base)
    a = np.linspace(0, 2 * math.pi, 180, endpoint=False)
    ca, sa = np.cos(a), np.sin(a)
    for j, z in enumerate(zs):
        zq = max(z, 2.75)                       # below the ankles the cloth no longer follows the feet
        s = torso[np.abs(torso[:, 2] - zq) < 0.1][:, :2]
        s = s[s[:, 0] < np.interp(z, [8.7, 9.2], [1.33, 1.10])]      # the hanging arm is not the waist,
        s = s[s[:, 0] > np.interp(z, [8.7, 9.2], [-1.3, -0.95])]     # nor is the bent elbow
        x0, x1, yf, yb = [np.interp(z, EXTENT[:, 0], EXTENT[:, k]) for k in range(1, 5)]
        p = 0.86                                # slightly boxy ellipse
        ex = np.where(ca > 0, x1 - AX[0], AX[0] - x0) * np.sign(ca) * np.abs(ca) ** p
        ey = np.where(sa > 0, yb - AX[1], (AX[1] - yf) * 0.72) * np.sign(sa) * np.abs(sa) ** p
        env = AX + np.stack([ex, ey], 1) * 0.985
        skin = skins[:, j] = hull_radius(s, th)
        r = hull_radius(np.vstack([s, env]) if z < 8.8 else s, th) + 0.035
        # conform the four extremes to the measured silhouette
        X, Y = r * np.cos(th), r * np.sin(th)
        for arr, lo, hi, ax in ((X, x0, x1, AX[0]), (Y, yf, yb, AX[1])):
            arr[arr > 0] *= (hi - ax) / max(arr.max(), 1e-6)
            arr[arr < 0] *= (ax - lo) / max(-arr.min(), 1e-6)
        ang = np.arctan2(Y, X) % (2 * math.pi)
        o = np.argsort(ang)
        base[:, j] = np.interp(th, ang[o], np.hypot(X, Y)[o], period=2 * math.pi)
        if z > 8.4:
            base[:, j] = np.maximum(base[:, j], skin + 0.03)
        # the cloth sinks between the legs instead of spanning them flat: thigh, knee and shin read through it
        q = s - AX
        qa, qr = np.arctan2(q[:, 1], q[:, 0]) % (2 * math.pi), np.hypot(q[:, 0], q[:, 1])
        limb = np.zeros(72)
        np.maximum.at(limb, (qa / (2 * math.pi) * 72).astype(int) % 72, qr)
        limb = gauss(limb, 1.0, 0, True)
        limb = np.interp(th, (np.arange(72) + 0.5) * 2 * math.pi / 72, limb, period=2 * math.pi)
        amount = 0.62 * np.interp(z, [3.2, 4.6, 8.0, 8.8], [0, 1, 1, 0]) * smooth((0.35 - np.sin(th)) / 0.7)
        base[:, j] -= amount * np.clip(base[:, j] - limb - 0.05, 0, 0.42)
    base = gauss(gauss(base, 4, 0, True), 1.3, 1)
    # the bent knee pushes the cloth out and the shin falls back under it
    side = np.exp(-(((np.degrees(th) - 268 + 180) % 360 - 180) / 17) ** 2)[:, None]
    base += side * (0.08 * np.exp(-((zs - 6.15) / 0.5) ** 2) - 0.06 * np.exp(-((zs - 4.7) / 0.7) ** 2))[None]
    # the gluteal masses read through the cloth, which falls back in under them
    for a0 in (62, 118):
        side = np.exp(-(((np.degrees(th) - a0 + 180) % 360 - 180) / 22) ** 2)[:, None]
        base += side * (0.06 * np.exp(-((zs - 8.3) / 0.6) ** 2) - 0.04 * np.exp(-((zs - 7.2) / 0.5) ** 2))[None]
    # vertical grid between the waist line and the hem
    deg = np.degrees(th)
    front = np.abs((deg - 270 + 180) % 360 - 180)
    back = np.abs((deg - 90 + 180) % 360 - 180)
    top = 9.72 - 0.62 * np.exp(-(front / 52) ** 2) - 0.46 * np.clip(1 - np.hypot(back, 6) / 72, 0, 1)
    # the hem arches over each foot and comes down between them
    arch = [np.sqrt(np.clip(1 - ((deg - c) / w) ** 2, 0, 1)) for c, w in ((271, 15), (302, 15))]
    over_feet = smooth(gauss(np.maximum(*arch), 3, 0, True) / 0.6)
    hem = FLOOR + gauss(np.maximum(0.68 * arch[0], 0.58 * arch[1]), 3, 0, True)
    v = np.linspace(0, 1, 520)
    Z = hem[:, None] + (top - hem)[:, None] * v[None]
    rad = np.stack([np.interp(Z[i], zs, base[i]) for i in range(len(th))])
    skins = gauss(gauss(skins, 4, 0, True), 1.0, 1)
    hug = smooth((Z - top[:, None] + 0.45) / 0.40)          # the waistline lies on the skin, no shelf
    rad += hug * (np.stack([np.interp(Z[i], zs, skins[i]) for i in range(len(th))]) + 0.025 - rad)
    P = np.stack([AX[0] + rad * np.cos(th)[:, None], AX[1] + rad * np.sin(th)[:, None], Z], -1)
    N = normals(P)
    disp = gauss(gauss(fold_field(P, N), 0.8, 0, True), 1.0, 1)
    disp += 0.014 * np.exp(-((top[:, None] - Z - 0.04) / 0.03) ** 2)   # rolled waistband
    disp += 0.03 * np.exp(-((Z - hem[:, None] - 0.05) / 0.035) ** 2) * over_feet[:, None]
    P = P + N * disp[..., None]
    # the folds widen the lower skirt: back to the mean width of the front and back views, each side on its own
    zw = [2.0, 2.4, 2.8, 3.2, 3.6, 4.1, 4.6, 5.0, 5.5]
    left = np.interp(P[..., 2], zw, [0.94, 0.925, 0.90, 0.90, 0.915, 0.93, 0.945, 0.97, 1.0])
    right = np.interp(P[..., 2], zw, [0.97, 0.955, 0.925, 0.925, 0.945, 0.95, 0.94, 0.95, 1.0])
    P[..., 0] *= right + (left - right) * smooth(P[..., 0] / 0.8 + 0.5)
    P[..., 2] = np.maximum(P[..., 2], FLOOR - 0.03)
    # both edges turn inward; under the hem the lining goes on up and closes, or the raised front shows a hollow skirt
    inw = -np.stack([np.cos(th), np.sin(th), 0 * th], 1)
    lining = [np.tile((AX[0], AX[1], 3.9), (len(th), 1))[:, None]]
    for zl in (3.6, 3.2, 2.9, 2.6, 2.3):
        q = np.stack([np.interp(zl, zs, base[i]) for i in range(len(th))]) - 0.22
        lining.append(np.stack([AX[0] + q * np.cos(th), AX[1] + q * np.sin(th), np.maximum(zl, hem + 0.05)], 1)[:, None])
    P = np.concatenate(lining + [(P[:, 0] + inw * 0.06)[:, None], P,
                        (P[:, -1] + inw * 0.05)[:, None], (P[:, -1] + inw * 0.14 - (0, 0, 0.05))[:, None]], 1)
    part.grid(P, wrap=True)


# ---------------------------------------------------------------- under-bust band, collar, bands
def band(part, bvh):
    """Thin band under the bust, round the ribcage; the bust itself is bare, as on the views."""
    c = np.array((0.16, 0.36))
    th = np.radians(np.arange(0, 360, 1.0))
    mid = np.where(np.sin(th) < 0, 10.36, 10.44)
    mid = gauss(mid[:, None], 14, 0, True)[:, 0]
    r = np.zeros(len(th))
    for i, t in enumerate(th):
        cap = 1.0 / math.hypot(math.cos(t) / 0.86, math.sin(t) / 1.45)      # the armpit has no wall
        h = [cast(bvh, (c[0], c[1], mid[i] + dz), (math.cos(t), math.sin(t), 0.0), cap) for dz in (-0.06, 0.0, 0.06)]
        r[i] = max(cap if q is None else math.hypot(q[0] - c[0], q[1] - c[1]) for q in h)
    r = gauss(r[:, None], 3, 0, True)[:, 0]
    prof = [(-0.09, -0.08), (-0.075, 0.02), (-0.05, 0.045), (0.0, 0.03), (0.05, 0.045), (0.075, 0.02), (0.09, -0.08)]
    P = np.stack([np.stack([c[0] + (r + o) * np.cos(th), c[1] + (r + o) * np.sin(th), mid + dz], -1) for dz, o in prof], 1)
    part.grid(P, wrap=True)


def collar(part, bvh):
    c = (0.18, 0.44)
    th = np.radians(np.arange(0, 360, 0.75))
    rs = np.linspace(0.36, 1.0, 70)
    z = np.zeros((len(th), len(rs)))
    fr = 1 - 0.05 * np.clip(-np.sin(th), 0, 1) - 0.40 * smooth((np.sin(th) - 0.10) / 0.40)     # ends under the wig at the back
    for i, t in enumerate(th):
        for j, q in enumerate(rs):
            h = cast(bvh, (c[0] + q * fr[i] * math.cos(t), c[1] + q * fr[i] * math.sin(t), 12.25), (0, 0, -1), 2.0)
            z[i, j] = np.nan if h is None else h[2]
    for i in range(len(th)):
        ok = np.isfinite(z[i])
        z[i] = np.interp(rs, rs[ok], z[i][ok]) if ok.any() else 11.8
    z = np.minimum(np.maximum(gauss(gauss(z, 8, 0, True), 2.5, 1), z), 11.93)
    z = gauss(gauss(z, 4, 0, True), 1.5, 1)
    P = np.stack([c[0] + rs[None] * fr[:, None] * np.cos(th)[:, None],
                  c[1] + rs[None] * fr[:, None] * np.sin(th)[:, None], z], -1)
    N = normals(P)
    N *= np.where(N[..., 2:3] < 0, -1.0, 1.0)
    rows = (rs - rs[0]) / (rs[-1] - rs[0]) * 5
    lift = 0.065 + 0.022 * smooth((0.85 - 2 * np.abs((rows % 1) - 0.5)) / 0.3)
    inside = smooth((0.36 - np.abs((rows % 1) - 0.5)) / 0.08)            # beads between the rims, staggered by row
    lift = lift[None] - 0.030 * inside[None] * smooth((np.cos(64 * th[:, None] + math.pi * np.floor(rows)[None]) - 0.45) / 0.3)
    top = P + N * lift[..., None]
    part.grid(np.concatenate([P[:, :1] - N[:, :1] * 0.05, top, P[:, -1:] - N[:, -1:] * 0.05], 1), wrap=True, flip=True)


def cuff(part, bvh, a, b, t0, t1, cap):
    """Band around the limb axis a-b, radius cast from the axis onto the skin, with two raised rims."""
    a, b = np.array(a), np.array(b)
    ax = (b - a) / np.linalg.norm(b - a)
    u = np.cross(ax, (0.3, 1, 0.2))
    u /= np.linalg.norm(u)
    w = np.cross(ax, u)
    th = np.radians(np.arange(0, 360, 3.0))
    ts = np.linspace(t0, t1, 30)
    dirs = np.cos(th)[:, None] * u + np.sin(th)[:, None] * w
    r = np.zeros((len(th), len(ts)))
    for j, t in enumerate(ts):
        o = a + (b - a) * t
        for i, d in enumerate(dirs):
            h = cast(bvh, o, d, cap)
            r[i, j] = np.nan if h is None else np.linalg.norm(h - o)
    r = np.where(np.isfinite(r), r, np.nanmedian(r))
    r = gauss(np.repeat(r.mean(1, keepdims=True), len(ts), 1) * 0.5 + r * 0.5, 4, 0, True)
    k = np.linspace(0, 1, len(ts))
    r += 0.03 + 0.022 * (np.exp(-((k - 0.09) / 0.07) ** 2) + np.exp(-((k - 0.91) / 0.07) ** 2))
    r -= 0.022 * smooth((np.cos(20 * th) - 0.45) / 0.3)[:, None] * smooth((0.30 - np.abs(k - 0.5)) / 0.05)   # carved bars
    P = np.stack([a + (b - a) * t + r[:, j:j + 1] * dirs for j, t in enumerate(ts)], 1)
    ends = [((a + (b - a) * ts[j]) * 0.35 + P[:, j] * 0.65)[:, None] for j in (0, -1)]
    part.grid(np.concatenate([ends[0], P, ends[1]], 1), wrap=True)


# ---------------------------------------------------------------- wig and crown
WZ = [10.8, 11.5, 12.0, 12.5, 13.0, 13.3, 13.65]
WA = [0.98, 1.03, 1.06, 0.98, 0.81, 0.70, 0.56]     # half width
WB = [1.55, 1.56, 1.52, 1.42, 1.25, 1.10, 0.86]     # back y
WF = [0.70, 0.70, 0.66, 0.56, 0.42, 0.34, 0.32]     # y of the side edge


def wig_point(phi, z, off=0.0):
    """phi 0 = back, +-90 deg = side edges."""
    a, b, f = (np.interp(z, WZ, W) for W in (WA, WB, WF))
    s, c = np.sin(phi), np.cos(phi)
    k = (np.abs(s) ** 2.4 + np.abs(c) ** 2.4) ** (-1 / 2.4)
    return np.stack([CX + (a + off) * s * k, f + (b - f + off) * c * k, z + 0 * a], -1)


def braid(part, path, length, r, bead=0.13, out=(0, 1), sides=22):
    """Flat plait: strands meet in a V (point down) along the middle of the side that faces out (x, y), a tied tassel at
    the tip."""
    s = np.linspace(0, length, len(path))[:, None]
    # tube() starts its section at +x and, on a path going down, turns toward -y
    rel = (np.arange(sides) * 2 * math.pi / sides - math.atan2(-out[1], out[0]) + math.pi) % (2 * math.pi) - math.pi
    rel = rel[None]
    r = np.broadcast_to(r, len(path))[:, None]
    strand = np.abs(np.sin(math.pi * (s / bead + 0.65 * np.abs(rel) + 0.25 * (rel > 0)))) ** 0.55
    rad = r * (0.76 + 0.30 * strand - 0.13 * np.exp(-(rel / 0.17) ** 2))
    d = length - s                              # tassel: two cords, then a rounded cap
    tip = r * (1.04 * np.sqrt(np.clip(1 - (np.clip(0.075 - d, 0, 1) / 0.078) ** 2, 0.03, 1)))
    cord = r * (0.84 + 0.20 * np.abs(np.sin(math.pi * (d - 0.145) / 0.035)))
    rad = np.where(d < 0.145, tip, np.where(d < 0.215, cord, rad))
    part.tube(path, rad, sides)


def skull(bvh, psi, z, off):
    """Point of the head surface (plus off) at azimuth psi from the front."""
    c, d = np.array((CX, 0.12)), np.array((math.sin(psi), -math.cos(psi)))
    h = cast(bvh, (c[0], c[1], z), (d[0], d[1], 0.0), 0.95)
    q = 0.45 if h is None else np.linalg.norm(h[:2] - c)
    return np.array((*(c + d * (q + off)), z))


def wig(part, bvh):
    for p in np.radians(np.linspace(-90, 90, 31)):
        side = abs(float(wig_point(np.array(p), np.array(12.0))[0]) - CX)
        n = [np.sign(v) * abs(v) ** 1.4 for v in (math.sin(p), math.cos(p))]
        # the long ones hang in an arc, lowest in the middle; those over the shoulders step up toward the edge
        end = 10.92 + 0.17 * (side / 0.66) ** 2 if side < 0.70 else 11.78 + 0.22 * smooth((side - 0.72) / 0.25)
        pts = wig_point(np.full(12, p), np.linspace(13.46, end, 12), np.array([-0.16] + [0.0] * 11))
        e = (90 - abs(math.degrees(p))) / 6     # the side ones leave the brow, sweep back over the ear, then fall
        if e < 5.4:
            sd, w = np.sign(p), smooth((5.5 - e) / 3)
            hold = wig_point(np.full(4, p), np.array([13.46, 13.36, 13.20, 12.98]), np.array([-0.10, -0.02, 0, 0]))
            swept = [skull(bvh, sd * math.radians(a + 8.5 * e), z, o) for a, z, o in ((44, 13.47, .05), (62, 13.40, .085), (84, 13.27, .11))]
            low = pts[pts[:, 2] < 12.86]
            pts = np.vstack([hold[:3] * (1 - w) + np.array(swept) * w, hold[3:], low])
        path, L = interp_path(pts, int((13.46 - end) * 110))
        braid(part, path, L, 0.071 * np.interp(np.linspace(0, 1, len(path)), [0, 0.25, 1], [0.66, 0.96, 1.0]), out=n)
        # short upper tier that falls from the crown over the long plaits
        if abs(p) < 1.1:
            path, L = interp_path(wig_point(np.full(6, p), np.linspace(13.45, 13.22, 6), np.array([-0.10, .0, .035, .045, .045, .04])), 34)
            part.tube(path, 0.047 * (0.80 + 0.26 * np.abs(np.sin(math.pi * np.linspace(0, L / 0.07, 34)))), 10)
    g = np.radians(np.linspace(-92, 92, 80))    # solid mass behind the braids
    part.grid(np.stack([wig_point(g, np.full(80, z), -0.05) for z in np.linspace(12.04, 13.42, 40)], 1), flip=True)
    for sd in (-1, 1):                          # the hanging mass is ~0.5 m deep: braids close its sides
        for k in range(4):
            y = 1.40 - 0.13 * k
            path, L = interp_path([(CX + sd * 0.56, y - .05, 12.5), (CX + sd * 0.64, y, 12.0),
                                   (CX + sd * 0.63, y, 11.4), (CX + sd * 0.61, y, 11.08)], 150)
            braid(part, path, L, 0.071, out=(sd, 0))
    x = np.linspace(-0.57, 0.57, 24)
    ring = np.vstack([np.stack([CX + x, 0 * x + 1.42, 0 * x], 1), np.stack([CX - x, 0 * x + 0.95, 0 * x], 1)])
    lv = [ring * (1, 1, 0) + (0, 0, z) for z in np.linspace(11.16, 12.25, 12)]
    mid = ring.mean(0)
    part.grid(np.stack([mid + (0, 0, 11.16) + 0 * ring] + lv + [mid + (0, 0, 12.25) + 0 * ring], 1), wrap=True, flip=True)
    # front lappets: from behind the ears down over the collar
    for sd in (-1, 1):
        for k in range(6):
            t = k / 5

            def x(a, b):
                return CX + sd * (a + (b - a) * t)
            pts = [(x(.52, .58), .50 + .06 * t, 13.16), (x(.58, .70), .50 + .08 * t, 13.0),
                   (x(.57, .80), .40 + .12 * t, 12.6), (x(.44, .74), .10 + .20 * t, 12.15)]
            for zz, a, b in ((11.8, .37, .68), (11.55, .34, .64), (11.32, .33, .62)):
                h = cast(bvh, (x(a, b), -4, zz), (0, 1, 0))
                pts.append((x(a, b), min((h[1] if h is not None else 0) - 0.13, pts[-1][1] - 0.03), zz))
            path, L = interp_path(pts, 150)
            braid(part, path, L, 0.060, 0.105, out=(0, -1))
        for f in (0.36, 0.72):                  # plaits that fill the front between the lappet and the edge of the wig
            path, L = interp_path([(CX + sd * a, y, z) for a, y, z in (
                (.56, .52, 13.16), (.70 + .02 * f, .50, 13.0), (.80 + .16 * f, .48, 12.6), (.76 + .30 * f, .42, 12.18),
                (.76 + .32 * f, .40, 11.99))], 120)
            braid(part, path, L, 0.068, 0.12, out=(sd * 0.5, -0.85))
    # hair swept from the brow to behind the ear, over a cap on the skull
    for sd in (-1, 1):
        for k in range(9):
            az = np.linspace(14 + 9 * k, 108, 8)
            zz = np.linspace(13.415 - .010 * k, 13.10 + .040 * k, 8) + .035 * np.sin(np.linspace(0, math.pi, 8))
            path, L = interp_path([skull(bvh, sd * math.radians(a), z, 0.022) for a, z in zip(az, zz)], 90)
            q = np.linspace(0, 1, 90)
            part.tube(path, np.interp(q, [0, .1, .7, 1], [.012, .024, .030, .024]) * (1 + .07 * np.sin(q * 60 + k)), 12)
    psi = np.radians(np.linspace(-120, 120, 97))
    low = np.interp(np.abs(np.degrees(psi)), [0, 40, 75, 100, 120], [13.41, 13.36, 13.20, 13.08, 12.7])
    part.grid(np.stack([np.stack([skull(bvh, a, l + (13.50 - l) * t, 0.012) for a, l in zip(psi, low)])
                        for t in np.linspace(0, 1, 14)], 1))


def crown(part, bvh):
    prof = np.array([(0.0, 13.50), (0.58, 13.50), (0.625, 13.53), (0.64, 13.57), (0.625, 13.61), (0.605, 13.63), (0.608, 13.66),
                     (0.612, 13.68), (0.622, 13.72), (0.645, 13.84), (0.665, 13.94), (0.672, 13.955),
                     (0.695, 13.965), (0.71, 13.985), (0.70, 14.015), (0.67, 14.03), (0.50, 14.04), (0.0, 14.05)])
    prof[:, 1] -= 0.13
    th = np.radians(np.arange(0, 360, 1.0))
    # dense wall: raised lotus petals (pointed outline and midrib) with a stem between them
    wall = np.linspace(13.535, 13.81, 52)
    prof = np.vstack([prof[prof[:, 1] < 13.53], np.stack([np.interp(wall, prof[:, 1], prof[:, 0]), wall], 1), prof[prof[:, 1] > 13.815]])
    th = np.radians(np.arange(0, 360, 0.5))
    u = ((th[:, None] * 18 / (2 * math.pi) + 0.5) % 1 - 0.5) * 2
    v = ((prof[:, 1] - 13.54) / 0.265)[None]
    inside = smooth(v / 0.04) * smooth((1 - v) / 0.04)
    half = 0.70 * np.sqrt(np.clip(1 - np.clip(v, 0, 1) ** 2.6, 0, 1))
    petal = np.exp(-((np.abs(u) - half) / 0.10) ** 2) + 0.7 * np.exp(-(u / 0.09) ** 2) * (v < 0.75) + 0.8 * np.exp(-((1 - np.abs(u)) / 0.08) ** 2)
    rad = prof[None, :, 0] + (0.020 * np.clip(petal, 0, 1) - 0.012) * inside
    part.grid(np.stack([CX + rad * np.cos(th)[:, None], 0.26 + rad * np.sin(th)[:, None],
                        np.repeat(prof[None, :, 1], len(th), 0)], -1), wrap=True)
    a = np.linspace(-math.pi / 2, math.pi / 2, 64)     # solar disc
    part.lathe(np.stack([0.745 * np.cos(a), 14.65 + 0.745 * np.sin(a)], 1), CX, 0.56, 128)
    q = np.linspace(-1, 1, 24)                         # peg that holds the disc, behind the rim
    part.tube(np.stack([0 * q + CX, 0 * q + 0.27 + 0.66, 13.93 + 0.09 * q], 1), 0.10 * (1 - np.abs(q) ** 6 * 0.6), 24, 0.6, (1, 0, 0))
    # horns: spring from the front of the modius, sweep back around the disc, tips forward and out
    for sd in (-1, 1):
        pts = [(CX + sd * x, y, z) for x, y, z in (
            (.0, .02, 13.86), (.48, .10, 13.98), (.84, .32, 14.24), (.93, .57, 14.62), (.90, .69, 15.0),
            (.86, .68, 15.32), (.95, .51, 15.56), (1.22, .26, 15.71), (1.53, .08, 15.71))]
        path, L = interp_path(pts, 420)
        path = gauss(np.pad(path, ((60, 60), (0, 0)), mode="reflect", reflect_type="odd"), 18, 0)[60:-60]     # no corners at the control points
        q = np.linspace(0, 1, 420)
        rad = np.interp(q, [0, .15, .45, .7, .9, 1], [.16, .19, .18, .13, .072, .046]) * np.sqrt(np.clip(1 - ((q - .985) / .0152).clip(0, 1) ** 2, .004, 1))
        cut = np.exp(-(((q * 13 + 0.35 * np.sin(q * 23 + sd)) % 1 - 0.5) / 0.045) ** 2) * (q < 0.93)          # growth rings, incised
        part.tube(path, rad * (1 - 0.055 * cut), 28)
    # fluted band on the brow, between the modius and the hair
    psi = np.radians(np.linspace(-62, 62, 249))
    zz = np.linspace(0, 1, 14)
    lift = np.interp(zz, [0, .06, .14, .20, .26, .86, .93, 1], [.0, .050, .055, .048, .038, .044, .03, -.20])
    thin = smooth((1 - np.abs(psi) / psi[-1]) / 0.25)
    flute = 0.012 * smooth((np.cos(np.degrees(psi) * 2 * math.pi / 6.2) - 0.1) / 0.5)
    low = 13.41 - 0.07 * (psi / psi[-1]) ** 2
    part.grid(np.stack([[skull(bvh, a, l + (13.52 - l) * t, o * (w if o > 0 else 1) - (f * w if 0.25 < t < 0.9 else 0)) for t, o in zip(zz, lift)]
                        for a, l, f, w in zip(psi, low, flute, 0.25 + 0.75 * thin)]))
    uraeus(part)


def uraeus(part):
    """Rearing cobra: hood with belly plates and a raised rim, head, eyes, and a coil of the body on each side."""
    n, m = 150, 56
    t, a = np.linspace(0, 1, n), np.linspace(0, 2 * math.pi, m, endpoint=False)
    path, _ = interp_path([(CX, -.50, 13.40), (CX, -.505, 13.48), (CX, -.47, 13.60), (CX, -.435, 13.72), (CX, -.43, 13.83),
                           (CX, -.45, 13.91)], n)
    half = np.interp(t, [0, .04, .12, .35, .62, .80, .92, 1], [.02, .065, .088, .098, .125, .128, .10, .06])
    u, front = np.cos(a)[None], np.sin(a)[None] < 0
    face = np.zeros((n, m))
    face += 0.10 * np.exp(-((np.abs(u) - 0.80) / 0.10) ** 2)                    # rim of the hood
    plates = 0.5 - 0.5 * np.cos(2 * math.pi * t * 17)
    face += (0.16 * plates[:, None] ** 0.5 + 0.04) * smooth((0.50 - np.abs(u)) / 0.10) * smooth((0.97 - t) / 0.1)[:, None]
    part.tube(path, gauss(half, 3, 0)[:, None] * (1 + face * front), m, 0.36, (1, 0, 0))
    head, _ = interp_path([(CX, -.42, 13.86), (CX, -.445, 13.94), (CX, -.50, 13.965), (CX, -.57, 13.935), (CX, -.635, 13.885)], 60)
    q = np.linspace(0, 1, 60)
    part.tube(head, gauss(np.interp(q, [0, .2, .45, .7, .92, 1], [.075, .088, .098, .080, .048, .02]), 2, 0), 32, 0.62, (1, 0, 0))
    for sd in (-1, 1):
        s = np.linspace(-1, 1, 9)
        part.tube(np.stack([CX + sd * (0.074 + 0.018 * s), -.545 + 0 * s, 13.962 + 0 * s], 1), 0.020 * np.sqrt(1.02 - s * s), 14)
        coil, _ = interp_path([(CX + sd * x, y, z) for x, y, z in (
            (.07, -.40, 13.55), (.145, -.40, 13.62), (.185, -.40, 13.72), (.180, -.40, 13.82), (.135, -.41, 13.87),
            (.095, -.42, 13.82))], 70)
        part.tube(coil, np.interp(np.linspace(0, 1, 70), [0, .1, .8, 1], [.02, .026, .024, .012]), 14)


def jewels(part, bvh):
    for sd in (-1, 1):                          # earrings under the lobes
        part.tube(np.array([(CX + sd * 0.55, .10, z) for z in np.linspace(12.76, 12.46, 14)]),
                  np.interp(np.linspace(0, 1, 14), [0, .12, .2, .3, 1], [.03, .05, .03, .04, .07]), 14)
    h = cast(bvh, (CX, -4, 11.60), (0, 1, 0))   # pendant on the throat
    y = h[1] if h is not None else -0.3
    t = np.linspace(0, 1, 30)
    part.tube(np.stack([0 * t + CX, y - 0.10 + 0.16 * t, 11.55 + 0.62 * t], 1),
              np.interp(t, [0, .05, .62, .68, .84, 1], [.075, .08, .06, .085, .08, .01]), 16)


# posed limb axes printed by tools/blender_figure.py (FIGURE_BONES)
LIMBS = {"ur": ((-0.92, 0.5, 11.6), (-1.64, -0.69, 9.9)), "lr": ((-1.64, -0.69, 9.9), (-2.14, -1.61, 11.55)),
         "ul": ((1.21, 0.56, 11.6), (1.47, 0.64, 9.7)), "ll": ((1.47, 0.64, 9.7), (1.69, 0.47, 7.83))}


def main():
    body = load_body()
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    dress = Part("dress")
    skirt(dress, body)
    band(dress, bvh)
    collar(dress, bvh)
    for k, t0, t1, cap in (("ur", .40, .58, .33), ("ul", .37, .54, .33), ("lr", .80, .95, .28), ("ll", .84, .985, .30)):
        cuff(dress, bvh, *LIMBS[k], t0, t1, cap)
    head = Part("headdress")
    wig(head, bvh)
    crown(head, bvh)
    jewels(head, bvh)
    # drop the skin nobody sees (legs and hips under the skirt)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    co = coords(body)
    hidden = (co[:, 2] > 3.0) & (co[:, 2] < 9.0) & (co[:, 0] < np.where(co[:, 2] > 8.5, 1.15, 1.33))
    hidden |= (co[:, 2] > 13.48) & (np.abs(co[:, 0] - CX) < 0.8)      # scalp inside the crown
    bm.verts.ensure_lookup_table()
    gone = [bm.verts[i] for i in np.flatnonzero(hidden)]
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(body.data)
    bm.free()
    export("body", [body])
    export("dress", [decimate(dress.build(), 300000)])
    export("headdress", [decimate(head.build(), 480000)])


main()
