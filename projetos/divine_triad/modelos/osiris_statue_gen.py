"""Osiris bust: broken colossal torso, carved face, broad collar, Atef crown with two curled plumes, beard, head cloth.

Run (Blender 4.5, no window):
  blender -b --factory-startup --disable-autoexec --python projetos/divine_triad/modelos/osiris_statue_gen.py
Reads   assets/external/human_base_meshes (Blender Studio, CC0): GEO-body_male_realistic with its eyes
Writes  gerado/osiris_statue_body.glb     torso, neck, head and the rough stone that replaces the lost arms
        gerado/osiris_statue_regalia.glb  collar, crown, plumes, brow ornament, beard, head cloth
Axes as in Sculta: metres, Z up, front = -y, x > 0 = the figure's left. Numbers were read on the 4K views (360/osiris/):
x on front and back, y and z as the mean of the two profiles (the views disagree by up to 0.3 m in height).
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import statue_kit as K  # noqa: E402
from statue_kit import smooth, gauss, table  # noqa: E402

OUT = os.path.join(ROOT, "projetos/divine_triad/gerado/osiris_statue_%s.glb")
FLOOR = 7.92          # top of the pedestal slab

# base body (1.69 m) -> statue: landmarks in z, then scale in x and y
ZMAP = [(0.93, 7.60), (1.011, 8.20), (1.17, 9.50), (1.196, 9.75), (1.385, 11.00), (1.457, 11.55), (1.499, 11.93),
        (1.527, 12.22), (1.572, 12.52), (1.592, 12.72), (1.684, 13.50)]
XSCALE = [(0.93, 8.6), (1.05, 8.8), (1.20, 9.5), (1.40, 9.6), (1.45, 10.4), (1.49, 9.6), (1.68, 9.6)]
YMAP = [(-0.18, -1.60), (-0.164, -1.45), (-0.10, -0.87), (0.0, 0.04), (0.112, 1.30)]


def base_body():
    body, *eyes = K.load_base(["GEO-body_male_realistic", "GEO-body_male_realistic.eye.L", "GEO-body_male_realistic.eye.R"], 3)
    co = K.coords(body)
    a = np.abs(co[:, 0])
    K.delete_verts(body, (co[:, 2] < 0.93) | ((co[:, 2] < 1.02) & (a > 0.22)) | (a > 0.40))
    # arms from the A pose down to the sides: turn about the shoulder, weight rising along the deltoid
    co = K.coords(body)
    a = np.abs(co[:, 0])
    split = np.interp(co[:, 2], [1.02, 1.10, 1.17, 1.21, 1.30, 1.40], [0.205, 0.193, 0.186, 0.176, 0.165, 0.165])
    soft = np.interp(co[:, 2], [1.15, 1.20, 1.36], [0.004, 0.030, 0.075])
    layer = body.data.attributes.new("arm", "FLOAT", "POINT")   # told apart before the arm folds against the ribs
    layer.data.foreach_set("value", (smooth((a - split) / 0.012) * (co[:, 2] < 1.33)).astype(np.float32))
    ang = math.radians(21) * smooth((a - split) / soft) * smooth((1.395 - co[:, 2]) / 0.10)
    px, pz = 0.186, 1.345
    dx, dz = a - px, co[:, 2] - pz
    nx = px + dx * np.cos(ang) + dz * np.sin(ang)           # dz < 0: the hanging arm goes toward the body
    nz = pz - dx * np.sin(ang) + dz * np.cos(ang)
    co[:, 0], co[:, 2] = np.sign(co[:, 0]) * nx, nz
    K.set_coords(body, co)
    for ob in (body, *eyes):
        co = K.coords(ob)
        z = co[:, 2].copy()
        co[:, 0] *= table(z, XSCALE, 0.012)
        co[:, 1] = table(co[:, 1], YMAP, 0.012)
        co[:, 2] = table(z, ZMAP, 0.007)
        if ob is body:                          # colossal deltoids and upper arms: wider and deeper than the base's
            a, z = np.abs(co[:, 0]), co[:, 2]
            k = smooth((a - 1.30) / 0.55) * smooth((11.25 - z) / 0.5)
            co[:, 0] += np.sign(co[:, 0]) * k * np.interp(z, [8.4, 9.4, 10.1, 10.6, 11.2], [0.10, 0.24, 0.30, 0.24, 0.0])
            co[:, 1] += k * ((co[:, 1] - 0.62) * 0.18 + 0.17)
        K.set_coords(ob, co)
    return body, eyes


def grab(co, at, delta, radius, mirror=True):
    """Move the points around `at` by delta, falling off over radius (scalar or per axis)."""
    for s in (1, -1) if mirror else (1,):
        d = (co - np.array(at) * (s, 1, 1)) / np.broadcast_to(radius, 3)
        co += np.exp(-(d ** 2).sum(1))[:, None] * np.array(delta) * (s, 1, 1)


# profile of the face on the midline (z, -y), mean of the two profiles, and how far to each side its correction reaches
FACE = [(13.0, 1.07, .60), (12.88, 1.105, .55), (12.80, 1.14, .45), (12.70, 1.19, .20), (12.60, 1.20, .13), (12.52, 1.25, .13), (12.40, 1.345, .15),
        (12.28, 1.435, .24), (12.22, 1.45, .28), (12.16, 1.41, .28), (12.10, 1.345, .26), (12.04, 1.345, .24), (11.98, 1.375, .24), (11.93, 1.345, .26),
        (11.86, 1.37, .24), (11.80, 1.345, .24), (11.74, 1.31, .24), (11.66, 1.375, .22), (11.56, 1.36, .22), (11.48, 1.28, .24)]


def shape_head(body, eyes):
    """Proportions the scaling cannot give: large almond eyes, big ears, the profile of nose, lips and chin."""
    centre = {math.copysign(1, K.coords(e)[:, 0].mean()): (K.coords(e).min(0) + K.coords(e).max(0))[[0, 2]] / 2 for e in eyes}
    for ob in (body, *eyes):
        co = K.coords(ob)
        for s, c in centre.items():             # skin and eyeball share the field, so the lids still close
            d = co[:, [0, 2]] - c
            g = np.exp(-(np.linalg.norm(d, axis=1) / 0.27) ** 2) * smooth((-co[:, 1] - 0.25) / 0.40)
            co[:, 0] += g * (0.60 * d[:, 0] + s * 0.05)
            co[:, 2] += g * 0.50 * d[:, 1]
        K.set_coords(ob, co)
    co = K.coords(body)
    head = co[:, 2] > 11.3
    h = co[head]
    # ears: grown about their own centre and moved back; the skin around takes up the difference
    for s in (1, -1):
        side = (h[:, 0] * s > 0.70) & (np.abs(h[:, 1] + 0.18) < 0.30) & (np.abs(h[:, 2] - 12.4) < 0.32)
        out = side & (h[:, 0] * s > 0.80)
        c = (h[out].min(0) + h[out].max(0)) / 2
        half = (h[out].max(0) - h[out].min(0))[1:] / 2
        print("EAR %+d centre %s half %s" % (s, c.round(3), half.round(3)))
        q = (h[:, 1:] - c[1:]) / half
        g = smooth((2.1 - np.linalg.norm(q, axis=1)) / 1.0) * smooth((h[:, 0] * s - 0.60) / 0.14)
        h[:, 1] += g * ((h[:, 1] - c[1]) * 0.35 + 0.13)
        h[:, 2] += g * ((h[:, 2] - c[2]) * 0.42 - 0.06)
        h[:, 0] += g * s * np.maximum(h[:, 0] * s - 0.76, 0) * 1.05
    # nose: lower and wider at the wings than the base's
    g = np.exp(-(h[:, 0] / 0.26) ** 4 - ((h[:, 2] - 12.27) / 0.19) ** 2) * (h[:, 1] < -0.9)
    h[:, 2] -= 0.075 * g
    h[:, 0] *= 1 + 0.16 * g
    f = np.array(sorted(FACE))
    mid = (np.abs(h[:, 0]) < 0.02) & (h[:, 1] < -0.7)
    zz = np.linspace(11.4, 13.05, 111)
    now = np.array([h[mid & (np.abs(h[:, 2] - z0) < 0.02), 1].min() for z0 in zz])
    d = gauss(-np.interp(zz, f[:, 0], f[:, 1]) - now, 1.0, 0)
    d = np.interp(h[:, 2], zz, d) * smooth((h[:, 2] - 11.4) / 0.15) * smooth((13.1 - h[:, 2]) / 0.1)
    h[:, 1] += d * np.exp(-(h[:, 0] / np.interp(h[:, 2], f[:, 0], f[:, 2])) ** 2) * smooth((-h[:, 1] - np.interp(h[:, 2], [11.6, 11.95], [0.75, 0.25])) / 0.40)
    # mouth: narrower and fuller, with the edge of the lips drawn
    g = np.exp(-((h[:, 0] / 0.42) ** 4) - ((h[:, 2] - 11.93) / 0.16) ** 4) * (h[:, 1] < -0.8)
    h[:, 0] -= g * 0.13 * h[:, 0]
    x, z = np.abs(h[:, 0]), h[:, 2]
    top = np.interp(x, [0, .045, .09, .18, .29], [12.045, 12.075, 12.070, 12.02, 11.935])
    low = np.interp(x, [0, .10, .20, .29], [11.795, 11.805, 11.855, 11.925])
    split = np.interp(x, [0, .05, .10, .29], [11.925, 11.94, 11.935, 11.930])
    e = smooth((0.31 - x) / 0.06) * (h[:, 1] < -0.8)
    h[:, 1] -= e * (0.030 * np.exp(-((z - (top + split) / 2) / 0.05) ** 2) + 0.040 * np.exp(-((z - (low + split) / 2) / 0.05) ** 2))
    h[:, 1] -= e * 0.014 * (np.exp(-((z - top) / 0.012) ** 2) + 0.6 * np.exp(-((z - low) / 0.014) ** 2))
    h[:, 1] += e * 0.040 * np.exp(-((z - split) / 0.012) ** 2)
    co[head] = h
    K.set_coords(body, co)


def carve_eyes(body, eyes):
    """Lid rims, crease, long outer corner, brow ridge, iris and pupil, drawn on the front view round each eye."""
    co, nrm = K.coords(body), K.normals(body)
    dg = bpy.context.evaluated_depsgraph_get()
    skin = BVHTree.FromObject(body, dg)
    dy = np.zeros(len(co))
    for eye in eyes:
        e = K.coords(eye)
        ball = BVHTree.FromObject(eye, dg)
        c0 = (e.min(0) + e.max(0)) / 2
        sd = math.copysign(1, c0[0])
        c = np.array((c0[0], c0[2]))
        up, lo = [], []
        for u in np.linspace(-0.26, 0.26, 105):     # opening of the lids: where the eyeball is the first hit
            zs = []
            for z in np.linspace(-0.16, 0.16, 129):
                o = Vector((c[0] + sd * u, -4, c[1] + z))
                a, b = ball.ray_cast(o, Vector((0, 1, 0)))[3], skin.ray_cast(o, Vector((0, 1, 0)))[3]
                if a is not None and (b is None or a < b):
                    zs.append(z)
            if zs:
                up.append((u, max(zs)))
                lo.append((u, min(zs)))
        up, lo = np.array(up), np.array(lo)
        print("EYE %+d centre %s opening u %.3f..%.3f z %.3f..%.3f" % (sd, c0.round(3), up[0, 0], up[-1, 0], lo[:, 1].min(), up[:, 1].max()))
        q = np.stack([(co[:, 0] - c[0]) * sd, co[:, 2] - c[1]], 1)
        near = (np.abs(q[:, 0]) < 0.42) & (np.abs(q[:, 1]) < 0.36) & (co[:, 1] < -0.5) & (nrm[:, 1] < 0.3)

        def stroke(pts, w, h, ends=0.12, n=40):
            d, t = K.line_dist(q[near], K.path(pts, n))
            dy[near] -= h * np.exp(-(d / w) ** 2) * smooth(np.minimum(t, 1 - t) / ends + 0.05) * smooth((-nrm[near, 1] - 0.05) / 0.45)
        k = np.linspace(0, len(up) - 1, 7).round().astype(int)
        U, L = up[k], lo[k]
        x1, z1 = U[-1]
        stroke([*(U + (0, 0.018)), (x1 + .04, z1 - .004), (x1 + .085, z1 - .024)], 0.017, 0.030, 0.05)
        stroke(L - (0, 0.014), 0.015, 0.020)
        bow = np.sin(np.linspace(0, math.pi, 7))
        stroke([*(U + np.stack([0 * bow, 0.030 + 0.050 * bow], 1))], 0.012, -0.026)
        stroke([(-.26, .17), (-.14, .215), (0, .24), (.14, .225), (.26, .165), (.34, .07)], 0.036, 0.042, 0.30)
        stroke([(-.24, .135), (-.1, .185), (.04, .20), (.18, .175), (.28, .10)], 0.016, -0.014, 0.25)
        d = np.linalg.norm(e[:, [0, 2]] - (c[0], c[1] + 0.02), axis=1)
        e[:, 1] += (e[:, 1] < c0[1]) * (0.005 * np.exp(-((d - 0.082) / 0.009) ** 2) + 0.022 * smooth((0.030 - d) / 0.015))
        K.set_coords(eye, e)
    co[:, 1] += dy
    K.set_coords(body, co)


ARM = [(8.0, 1.80, 0.70), (9.0, 1.90, 0.80), (9.6, 2.00, 0.82), (10.4, 2.00, 0.77)]     # arm axis: z, |x|, y


def wear(body):
    """The torso as a ruin: the skin of the belly fallen off, arms snapped, cracks, pits, chips."""
    K.refine(body, 0.015)
    co, n = K.coords(body), K.normals(body)
    a, z = np.abs(co[:, 0]), co[:, 2].copy()
    rag = 0.10 * K.fbm(co, 2.2, 21) + 0.05 * K.fbm(co, 7.0, 22, 3)
    d = np.zeros(len(co))                                       # along the normal
    head = smooth((z - 11.35) / 0.3)
    front = smooth((-co[:, 1] - 0.05) / 0.35)
    torso = smooth((1.62 - a) / 0.12)
    # chest plates with a sharp lower edge, groove to the deltoid, furrows of the midline
    fore = smooth((-co[:, 1] - 0.45) / 0.25)
    edge = np.interp(a, [0, .1, .35, .65, 1.0, 1.25, 1.42, 1.6], [9.86, 9.80, 9.70, 9.65, 9.66, 9.78, 9.98, 10.2])
    plate = smooth((z - edge) / 0.10) * smooth((10.22 - z) / 0.45) * smooth((a - 0.01) / 0.10) * smooth((1.55 - a) / 0.25)
    d += (0.085 * plate - 0.035 * np.exp(-((z - edge + 0.01) / 0.035) ** 2) * smooth((1.5 - a) / 0.2)) * fore
    d -= 0.030 * np.exp(-(a / 0.045) ** 2) * smooth((10.35 - z) / 0.2) * smooth((z - 8.9) / 0.2) * fore
    # rib arch, the straight muscle of the belly with its two bands, side line, navel
    arch = np.interp(a, [0, .12, .40, .75, 1.05, 1.35], [9.50, 9.44, 9.16, 8.86, 8.62, 8.45])
    belly = fore * smooth((9.55 - z) / 0.15) * smooth((z - 7.95) / 0.15)
    d += 0.020 * np.exp(-((z - arch - 0.09) / 0.13) ** 2) * smooth((a - 0.10) / 0.2) * smooth((1.45 - a) / 0.2) * belly
    d -= 0.026 * np.exp(-((z - arch + 0.05) / 0.10) ** 2) * smooth((a - 0.10) / 0.2) * smooth((1.45 - a) / 0.2) * belly
    inside = smooth((arch - z) / 0.12) * belly
    d += 0.030 * np.exp(-((a - 0.32) / 0.22) ** 2) * inside - 0.030 * np.exp(-((a - 0.66) / 0.10) ** 2) * inside
    for z0 in (9.08, 8.50):
        d -= 0.026 * np.exp(-((z - z0 + 0.10 * a) / 0.045) ** 2) * smooth((0.66 - a) / 0.1) * smooth((a - 0.03) / 0.08) * inside
    d -= 0.12 * smooth((0.075 - np.hypot(a, 1.3 * (z - 8.27))) / 0.05) * fore
    groove = np.interp(z, [9.7, 10.0, 10.4, 10.7], [1.52, 1.50, 1.36, 1.20])
    d -= 0.055 * np.exp(-((a - groove) / 0.05) ** 2) * smooth((z - 9.6) / 0.2) * smooth((10.75 - z) / 0.3) * smooth((-co[:, 1] + 0.1) / 0.2)
    # back: furrow of the spine between the two long muscles, shoulder blades with their inner and lower edges
    rear = smooth((co[:, 1] - 0.45) / 0.3) * smooth((1.62 - a) / 0.15)
    d += (0.045 * np.exp(-((a - 0.26) / 0.16) ** 2) - 0.075 * np.exp(-(a / 0.075) ** 2)) * smooth((10.5 - z) / 0.3) * smooth((z - 8.1) / 0.4) * rear
    inner = np.interp(z, [9.35, 9.6, 10.0, 10.4], [0.92, 0.72, 0.58, 0.52])
    blade = smooth((a - inner) / 0.16) * smooth((1.42 - a) / 0.35) * smooth((z - 9.38 - 0.25 * (a - 0.9)) / 0.22) * smooth((10.55 - z) / 0.4)
    d += 0.085 * blade * rear
    # fallen layer of the belly: jagged lip, deepest under it
    lip = np.interp(a, [0, 0.45, 0.8, 1.1, 1.4], [8.80, 8.80, 8.76, 8.52, 8.35]) + rag * 1.3
    under = smooth((lip - z) / 0.035)
    d -= 0.15 * under * front * torso * np.interp(lip - z, [0, 0.30, 0.62], [1, 0.75, 0.10])
    # outer face of the arms: a shallow arched break above the snapped end
    ax, ay = table(z, [(r[0], r[1]) for r in ARM], 0.1), table(z, [(r[0], r[2]) for r in ARM], 0.1)
    side = smooth((a - ax + 0.05) / 0.2)
    arch = 10.28 - 0.75 * np.abs(co[:, 1] - 0.85) ** 1.6 + rag * 1.2
    d += (0.05 * K.fbm(co, 4.5, 31, 4) - 0.085) * smooth((arch - z) / 0.03) * side
    # slab lines, plates at different depths, holes
    d += 0.010 * K.plates(co, 1.25, 0.016, 3) * (1 - head)
    d -= (0.034 * K.cracks(co, 1.25, 0.010, 0.42, 3) + 0.020 * K.cracks(co, 2.9, 0.009, 0.40, 9)) * (1 - 0.80 * head)
    d -= (0.075 * K.pits(co, 3.6, 0.048, 0.85, 8) + 0.050 * K.pits(co, 6.5, 0.026, 0.75, 12)) * (1 - 0.55 * head) * (1 - head * smooth((a - 0.62) / 0.08))
    for s in (1, -1):                                           # nipples
        r = np.hypot(co[:, 0] - s * 0.98, z - 9.78)
        d += (0.045 * smooth((0.085 - r) / 0.04) - 0.012 * np.exp(-((r - 0.10) / 0.02) ** 2)) * (co[:, 1] < -0.3)
    co = co + n * d[:, None]
    # snapped end of the arm: the skin turns in toward the axis and the rough core comes out of it
    snap = 9.42 + 0.13 * np.sin(3.1 * co[:, 1] + 1.0) + rag * 2.6 + 0.08 * np.sign(co[:, 0]) + 0.22 * (a - 2.0)
    arm = np.empty(len(co), np.float32)
    body.data.attributes["arm"].data.foreach_get("value", arm)
    k = smooth((snap - z) / 0.05) * arm
    co[:, 0] = np.sign(co[:, 0]) * (np.abs(co[:, 0]) + (ax - np.abs(co[:, 0])) * 0.75 * k)
    co[:, 1] += (ay - co[:, 1]) * 0.75 * k
    K.set_coords(body, co)
    K.delete_verts(body, (z < snap - 0.16) & (arm > 0.5))


def rubble(part):
    """Rough cores under the snapped arms and the broken bed the bust stands on."""
    th = np.linspace(0, 2 * math.pi, 260, endpoint=False)
    zs = np.linspace(FLOOR - 0.05, 9.80, 200)
    # z: |x| inner, outer, y front, back
    prof = np.array([(7.85, 1.0, 2.10, 0.05, 1.32), (8.10, 1.05, 2.00, 0.08, 1.20), (8.35, 1.10, 1.86, 0.12, 1.12),
                     (8.7, 1.12, 1.88, 0.08, 1.18), (9.0, 1.12, 2.08, -0.04, 1.26),
                     (9.3, 1.22, 2.25, -0.16, 1.34), (9.55, 1.40, 2.26, -0.18, 1.28), (9.85, 1.7, 2.0, 0.40, 0.9)])
    c, q = np.cos(th), np.sin(th)
    e = 0.80
    for s in (1, -1):
        rows = []
        for z in zs:
            x0, x1, y0, y1 = (table(z, prof[:, [0, k]], 0.08) for k in range(1, 5))
            rows.append(np.stack([s * ((x0 + x1) / 2 + (x1 - x0) / 2 * np.sign(c) * np.abs(c) ** e),
                                  (y0 + y1) / 2 + (y1 - y0) / 2 * np.sign(q) * np.abs(q) ** e, 0 * th + z], -1))
        P = np.stack(rows, 1)
        N = K.grid_normals(P, True)
        N *= np.sign((N * (P - P.mean(0, keepdims=True)) * (1, 1, 0)).sum())
        g = P.reshape(-1, 3)
        w = g * (1, 1, 0.32) + 0.12 * np.stack([K.fbm(g, 2.4, 50 + k) for k in range(3)], -1)
        f1, f2, val = K.cells(w * 4.6, 61)
        web = smooth((f2 - f1) / 0.38)                          # hollows between thin walls, as in eroded stone
        h = 0.04 - (0.02 + 0.09 * val) * web + 0.05 * K.fbm(g * (1, 1, 0.35), 5.0, 67, 3) + 0.08 * K.fbm(g, 1.7, 65) + 0.045 * K.fbm(g, 9.0, 66, 3)
        P = P + N * h.reshape(P.shape[:2])[..., None]
        ends = [np.repeat(P[:, j:j + 1].mean(0, keepdims=True), len(P), 0) for j in (0, len(zs) - 1)]
        part.solid(np.concatenate([ends[0], P, ends[1]], 1))
    # bed: irregular low slab
    th = np.linspace(0, 2 * math.pi, 900, endpoint=False)
    c, q = np.cos(th), np.sin(th)
    e = 0.36
    out = np.stack([2.27 * np.sign(c) * np.abs(c) ** e, 0.06 + 1.44 * np.sign(q) * np.abs(q) ** e, 0 * th], -1)
    out = out * (1 + 0.045 * K.fbm(out, 1.6, 71)[:, None] + 0.012 * K.fbm(out, 8.0, 72)[:, None])
    lv = [(0, FLOOR - .05), (1.0, FLOOR - .05), (1.0, FLOOR + .02), (.997, FLOOR + .07), (.992, FLOOR + .13), (.982, FLOOR + .17), (.965, FLOOR + .19)]
    lv += [(f, FLOOR + 0.20) for f in np.linspace(0.945, 0.10, 45)] + [(0, FLOOR + 0.2)]
    P = np.stack([out * (f, f, 1) + (0, 0.06 * (1 - f), z) for f, z in lv], 1)
    g = P.reshape(-1, 3)
    P[..., 2] += (0.055 * K.fbm(g, 1.8, 73) + 0.02 * K.fbm(g, 7.0, 74)).reshape(P.shape[:2]) * smooth((P[..., 2] - FLOOR) / 0.08)
    step = smooth((K.fbm(g * (1, 1, 0), 1.1, 77) - 0.02) / 0.05).reshape(P.shape[:2])       # a lower bed in places
    P[..., 2] -= 0.07 * step * smooth((P[..., 2] - FLOOR - 0.05) / 0.05)
    part.solid(P)


# ---------------------------------------------------------------- collar and beard
OUTER = [(0, -1.25, 10.12), (.55, -1.2, 10.18), (1.02, -.95, 10.40), (1.38, -.5, 10.70), (1.60, 0, 10.98), (1.66, .45, 11.05),
         (1.60, .85, 10.92), (1.35, 1.2, 10.62), (.85, 1.4, 10.36), (0, 1.5, 10.24)]
INNER = [(0, -.72, 10.92), (.36, -.62, 10.98), (.60, -.30, 11.12), (.68, .08, 11.28), (.66, .40, 11.36), (.55, .62, 11.40),
         (.40, .75, 11.40), (.25, .85, 11.40), (.1, .9, 11.4), (0, .92, 11.4)]


def ring(half, n):
    p = np.array(half, float)
    return K.path(np.vstack([p, p[-2:0:-1] * (-1, 1, 1)]), n + 1, closed=True)[:-1]


def collar(part, bvh):
    nu, nt = 1500, 121
    o, i = ring(OUTER, nu), ring(INNER, nu)
    t = np.linspace(0, 1, nt)
    A, B = np.arange(0, nu, 4), np.arange(0, nt, 3)             # snapped on a coarse grid, then smoothed
    Q = np.empty((len(A), len(B), 3))
    for a, ia in enumerate(A):
        for b, ib in enumerate(B):
            q = i[ia] + (o[ia] - i[ia]) * t[ib]
            q = q + np.array((q[0], q[1] - 0.1, 0.6)) * 0.12 * math.sin(math.pi * t[ib])
            Q[a, b] = bvh.find_nearest(Vector(q))[0]
    Q = gauss(gauss(Q, 3.0, 0, True), 1.6, 1)
    Q = np.stack([[np.interp(np.arange(nt), B, Q[a, :, k]) for a in range(len(A))] for k in range(3)], -1)
    P = np.stack([np.stack([np.interp(np.arange(nu), np.append(A, nu), np.append(Q[:, b, k], Q[0, b, k])) for b in range(nt)], 1)
                  for k in range(3)], -1)
    N = K.grid_normals(P, True)
    N *= np.sign((N * (P - (0, 0.1, 9.6))).sum(-1, keepdims=True))
    step = np.linalg.norm(np.roll(P, -1, 0) - P, axis=-1)       # along each row, so that tiles keep their width everywhere
    turn = (np.cumsum(step, 0) - step) / step.sum(0)
    edges = np.array([0, .12, .25, .39, .53, .68, .83, .955])
    count = (76, 60, 86, 66, 92, 74, 64)
    lift = np.full((nu, nt), 0.055)
    for k in range(len(edges) - 1):
        v = (t - edges[k]) / (edges[k + 1] - edges[k])
        inside = smooth(np.minimum(v, 1 - v) / 0.16 - 0.55) * ((v > 0) & (v < 1))
        phase = np.abs((turn * count[k]) % 1 - 0.5) * 2        # tiles split by joints; in odd rows each holds a bar
        tile = smooth((0.86 - phase) / 0.12)
        if k % 2:
            tile = tile * (1 - 0.8 * np.exp(-((phase - 0.45) / 0.10) ** 2))
        lift += -0.017 * inside[None] + 0.013 * tile * inside[None]
        lift += (0.013 * np.exp(-((t - edges[k]) / 0.009) ** 2))[None]
    lift += 0.035 * np.exp(-((t - 0.978) / 0.016) ** 2)[None]   # round outer cord
    g = P.reshape(-1, 3)
    lift -= (0.028 * K.cracks(g, 1.3, 0.016, 0.42, 14) + 0.02 * K.pits(g, 3.0, 0.03, 0.2, 15)).reshape(nu, nt)
    sec = np.concatenate([P[:, :1] - N[:, :1] * .08, P + N * lift[..., None], P[:, -1:] + N[:, -1:] * .02, P[:, -1:] - N[:, -1:] * .08], 1)
    part.solid(np.concatenate([sec, sec[:, :1]], 1))


def beard(part):
    n, m = 420, 64
    p = K.path([(0, -1.10, 11.68), (0, -1.11, 11.3), (0, -1.14, 10.9), (0, -1.19, 10.60), (0, -1.29, 10.37)], n)
    t = np.linspace(0, 1, n)
    rings = np.abs(np.sin(math.pi * t * 21.5)) ** 0.6
    r = np.interp(t, [0, .06, .86, .87, .885, .99, 1], [.205, .232, .244, .250, .258, .262, .246])
    r = r * (1 - 0.10 * (1 - rings) * (t < 0.87))
    part.tube(p, r, m, 0.86, (1, 0, 0))


# ---------------------------------------------------------------- crown
# z: half width, y front, y back
CROWN = np.array([(12.45, .82, -.98, 1.00), (12.9, .90, -1.10, 1.06), (13.2, .925, -1.09, 1.09), (13.5, .90, -.98, 1.11), (13.8, .80, -.80, 1.12),
                  (14.0, .70, -.64, 1.12), (14.25, .54, -.40, 1.13), (14.5, .43, -.13, 1.14), (14.75, .36, .16, 1.16),
                  (14.95, .33, .36, 1.18), (15.08, .35, .44, 1.25)])
BALL = (0.0, 0.92, 15.33, 0.455)


def crown_point(th, z, off=0.0):
    """th 0 = front, positive toward the figure's left."""
    w, f, b = (table(z, CROWN[:, [0, k]], 0.07) for k in (1, 2, 3))
    c, d = (f + b) / 2, (b - f) / 2
    return np.stack([(w + off) * np.sin(th), c - (d + off) * np.cos(th), z + 0 * th], -1)


def band_low(th):
    """Lower edge of the brow band: high on the brow, dropping to the nape."""
    c = np.cos(th)
    return 12.60 + 0.32 * np.maximum(c, 0) ** 1.4 + 0.14 * np.maximum(-c, 0) ** 1.4


def _arc(cx, cy, rx, ry, a0=0, a1=360, n=14):
    a = np.radians(np.linspace(a0, a1, n))
    return list(zip(cx + rx * np.cos(a), cy + ry * np.sin(a)))


GLYPHS = [  # strokes in a unit cell (u, v), read as small signs at the band's scale
    [[(.45, .05), (.45, .35)], [(.45, .35), (.25, .6), (.35, .95), (.65, .9), (.62, .5), (.45, .35)]],                    # reed leaf
    [[(.08, .72), (.22, .88), (.36, .72), (.5, .88), (.64, .72), (.78, .88), (.92, .72)], _arc(.5, .28, .3, .22, 0, 180), [(.2, .28), (.8, .28)]],
    [[(.1, .5), (.3, .72), (.6, .74), (.9, .5), (.6, .3), (.3, .3), (.1, .5)], _arc(.5, .52, .09, .10)],                  # eye
    [[(.2, .1), (.35, .1), (.38, .4), (.2, .6), (.3, .85), (.5, .95), (.62, .82), (.5, .7), (.8, .3), (.55, .3), (.55, .1), (.7, .1)]],    # bird
    [_arc(.5, .75, .2, .2), [(.5, .55), (.5, .05)], [(.2, .45), (.8, .45)]],                                                # ankh
    [_arc(.5, .65, .27, .27), _arc(.5, .65, .07, .07)],                                                                    # sun disc
    [[(.12, .3), (.12, .75), (.88, .75), (.88, .3)], [(.35, .3), (.35, .55), (.65, .55), (.65, .3)]],                       # house
    [[(.1, .2), (.3, .35), (.5, .2), (.7, .35), (.9, .25)], [(.7, .35), (.85, .7), (.7, .9)]],                             # horned viper
    [[(.3, .05), (.3, .95), (.7, .8), (.3, .62)], [(.75, .05), (.75, .5)]]]                                                # cloth on a pole


def glyph_row(u, v, cell, seed):
    """Height 0..1 of a row of signs; u in metres along the band, v 0..1 across it, cell = sign width in metres."""
    out = np.zeros(u.shape)
    rng = np.random.default_rng(seed)
    for k in range(int(np.floor(u.min() / cell)), int(np.ceil(u.max() / cell))):
        m = (u >= k * cell) & (u < (k + 1) * cell) & (v > -.2) & (v < 1.2)
        g = GLYPHS[rng.integers(len(GLYPHS))]
        if not m.any():
            continue
        q = np.stack([(u[m] / cell - k) * cell, v[m] * 0.20], 1)
        for s in g:
            d, _ = K.line_dist(q, np.array(s) * (cell, 0.20))
            out[m] = np.maximum(out[m], smooth((0.018 - d) / 0.010))
    return out


def crown(part):
    th = np.linspace(-math.pi, math.pi, 900, endpoint=False)
    zs = np.concatenate([np.linspace(12.40, 13.7, 190), np.linspace(13.71, 15.10, 150)])
    T, Z = np.meshgrid(th, zs, indexing="ij")
    low = band_low(th)[:, None]
    Z = np.maximum(Z, low - 0.012 + 1e-4 * (Z - 12.4))
    P = crown_point(T, Z)
    N = K.grid_normals(crown_point(T, np.broadcast_to(zs[None], T.shape)), True)
    N *= np.sign((N * (P - (0, .1, 13.3)) * (1, 1, 0)).sum())
    v = Z - low
    off = np.where(v < 0.50, 0.035, 0.0) * smooth(v / 0.02)
    off += 0.030 * np.exp(-((v - 0.030) / 0.022) ** 2) + 0.022 * np.exp(-((v - 0.165) / 0.020) ** 2) + 0.030 * np.exp(-((v - 0.485) / 0.022) ** 2)
    zone = smooth((v - 0.19) / 0.02) * smooth((0.455 - v) / 0.02)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(crown_point(th, np.full(len(th), 13.1)), axis=0), axis=1))])[:, None]
    off += zone * (-0.040 + 0.034 * glyph_row(np.broadcast_to(arc, v.shape), (v - 0.21) / 0.225, 0.155, 5))
    q = P.reshape(-1, 3)
    stone = smooth((v - 0.52) / 0.03).reshape(-1)
    # drums of the crown: level joints, a stepped seam up the front, cracks and lost chips along them
    joint = sum(np.exp(-((q[:, 2] - z0 - 0.05 * K.fbm(q, 1.4, 80 + k)) / 0.011) ** 2) for k, z0 in enumerate((14.02, 14.42, 14.86)))
    joint = joint * smooth((K.fbm(q, 1.1, 88) + 0.25) / 0.2)
    seam = np.exp(-((q[:, 0] - 0.02 * K.fbm(q, 5.0, 90)) / 0.009) ** 2) * smooth((K.fbm(q * (0, 0, 1), 2.6, 91) + .1) / .1)
    worn = 0.030 * np.maximum(joint, seam) + 0.030 * K.cracks(q, 1.5, 0.010, 0.56, 27) + 0.05 * K.pits(q, 3.4, 0.042, 0.55, 31)
    for z0 in (13.95, 14.40, 14.72):                            # lozenge holes where seam and joints meet
        worn += 0.07 * smooth((0.075 - np.abs(q[:, 0]) - 1.5 * np.abs(q[:, 2] - z0)) / 0.03)
    P = P + N * (off - (worn * stone).reshape(v.shape))[..., None]
    axis = np.stack([0 * low, 0 * low + 0.1, low], -1)
    top = np.repeat(P[:, -1:].mean(0, keepdims=True), len(P), 0)
    part.solid(np.concatenate([axis * (1, 1, 0) + (0, 0, 12.6), P[:, :1] * (.90, .90, 1), P, top], 1))
    # knob: sphere over a flared cup
    ph = np.linspace(-math.pi / 2, math.pi / 2, 150)
    x, y, z, r = BALL
    prof = np.stack([r * np.cos(ph), r * np.sin(ph)], 1)
    prof[:, 0] += 0.018 * np.exp(-((prof[:, 1] / r + 0.30) / 0.05) ** 2)
    a = np.linspace(0, 2 * math.pi, 260, endpoint=False)
    P = np.stack([x + prof[None, :, 0] * np.cos(a)[:, None], y + prof[None, :, 0] * np.sin(a)[:, None], np.repeat(z + prof[None, :, 1], len(a), 0)], -1)
    q = P.reshape(-1, 3)
    d = 0.030 * K.cracks(q, 1.6, 0.014, 0.45, 28) + 0.05 * K.pits(q, 3.4, 0.045, 0.3, 29)
    d += 0.09 * smooth((0.09 - np.abs(q[:, 0]) - np.abs(q[:, 2] - 15.42)) / 0.04)
    part.solid(P - ((P - (x, y, z)) / r) * d.reshape(P.shape[:2])[..., None])


# front view of the plume on the figure's left: (inner or upper edge x, z, lower or outer edge x, z), base to curl
PLUME = [(.90, 12.60, 1.74, 12.84), (.93, 13.1, 1.67, 13.22), (.86, 13.55, 1.58, 13.62), (.68, 13.95, 1.46, 14.02), (.49, 14.3, 1.34, 14.35),
         (.44, 14.65, 1.30, 14.56), (.56, 14.95, 1.27, 14.66), (.82, 15.19, 1.28, 14.72), (1.2, 15.32, 1.33, 14.76), (1.57, 15.25, 1.38, 14.76),
         (1.80, 15.04, 1.41, 14.75), (1.90, 14.78, 1.40, 14.69), (1.90, 14.56, 1.395, 14.63),
         (1.82, 14.38, 1.385, 14.58), (1.66, 14.29, 1.37, 14.55)]
SLOPE_X, SLOPE_Z = 0.72, 0.34       # the outer edge is swept back and the plume leans with the crown, so it reads in profile


def plume(part, sd):
    n, m = 1300, 110
    k = np.array(PLUME, float)
    c = np.linspace(0, len(k) - 1, 400)
    # same parameter for both edges, so that a barb is the straight line between them
    e = np.stack([table(c, np.stack([np.arange(len(k)), k[:, j]], 1), 0.45) for j in range(4)], 1)
    mid = e[:, :2] * 0.7 + e[:, 2:] * 0.3
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
    q = np.linspace(0, s[-1], n)
    e = np.stack([np.interp(q, s, e[:, j]) for j in range(4)], 1)
    w = np.linspace(0, 1, m)[None]
    X = e[:, :1] + (e[:, 2:3] - e[:, :1]) * w
    Z = e[:, 1:2] + (e[:, 3:4] - e[:, 1:2]) * w
    S = q[:, None]
    nrm = np.array((SLOPE_X, -1.0, SLOPE_Z)) / math.sqrt(1 + SLOPE_X ** 2 + SLOPE_Z ** 2)

    def place(x, z, d):
        y = 0.10 + (x - 0.9) * SLOPE_X + (z - 12.8) * SLOPE_Z
        z = z - 0.20 * smooth(1 - S / 0.9) * np.clip(0.5 - (d + 0 * x) / 0.29, 0, 1) * 0.75      # both cuts slant down to the back
        z = z - 0.07 * smooth(1 - (s[-1] - S) / 0.5) * np.clip(0.5 - (d + 0 * x) / 0.29, 0, 1)
        return (np.stack([x, y, z], -1) + (d + 0 * x)[..., None] * nrm) * (sd, 1, 1)
    flat = place(X, Z, 0 * X).reshape(-1, 3)
    # barbs: narrow grooves between the edges; a rim line near each edge; a raised stem in the middle
    curl = smooth((S - 2.35) / 0.35)
    warp = 0.25 * (w - 0.5) * (1 - curl) + 0.03 * K.fbm(flat, 1.8, 33 + sd).reshape(X.shape)
    ph = np.abs(((S + warp) / 0.092) % 1 - 0.5) * 2
    barb = np.exp(-((1 - ph) / 0.20) ** 2)
    rim = np.exp(-((w - 0.13) / 0.018) ** 2) + np.exp(-((w - 0.89) / 0.020) ** 2) * (1 - curl)
    fade = smooth(S / 0.03) * smooth((s[-1] - S) / 0.05)
    h = (0.034 * (1 - barb) - 0.020 * rim + 0.034 * np.exp(-((w - 0.53 - 0.10 * curl) / 0.022) ** 2) + 0.012 * np.sin(math.pi * w)) * fade
    h = h - (0.030 * K.cracks(flat, 1.2, 0.014, 0.30, 44) + 0.03 * K.pits(flat, 2.6, 0.04, 0.2, 45)).reshape(X.shape)
    thick = 0.145 * np.ones_like(S)
    walls = np.linspace(1, -1, 12)[None, 1:-1]

    def wall(j):
        x, z = X[:, j:j + 1], Z[:, j:j + 1]
        ox, oz = x - X[:, m // 2:m // 2 + 1], z - Z[:, m // 2:m // 2 + 1]
        l = np.maximum(np.hypot(ox, oz), 1e-6)
        b = 0.020 * (np.sqrt(1 - walls ** 4) + 0.4) * (1 - 1.6 * barb[:, j:j + 1]) * fade * smooth(l / 0.1)
        return place(x + ox / l * b, z + oz / l * b, thick * walls)
    F, B = place(X, Z, thick + h), place(X, Z, -thick - h)
    sec = np.concatenate([F, wall(m - 1), B[:, ::-1], wall(0)[:, ::-1]], 1)
    # broken ends: rounded rim, then a rough face whose grooves carry on from the front
    ends = []
    for j, k in ((0, 12), (n - 1, n - 13)):
        c = sec[j].mean(0)
        out = c - sec[k].mean(0)
        out /= np.linalg.norm(out)
        ring = []
        mid = (sec[j, :m] + sec[j, m + 10:2 * m + 10][::-1]) / 2                     # the face closes on the middle line of the slab
        mid = np.concatenate([mid, np.repeat(mid[-1:], 10, 0), mid[::-1], np.repeat(mid[:1], 10, 0)])
        for f, lift in ((.985, .012), (.95, .026), (.88, .034), (.7, .036), (.5, .036), (.3, .036), (.1, .036), (0, .036)):
            q = mid + (sec[j] - mid) * f
            rough = 0.05 * K.fbm(q, 3.0, 47, 4) - 0.04 * np.exp(-((np.abs((q[:, 0] / 0.135) % 1 - 0.5) - 0.5) / 0.07) ** 2)
            ring.append(q + out * (lift + rough * min(1, (1 - f) * 8) * (f > 0))[:, None])
        ends.append(np.stack(ring))
    part.solid(np.concatenate([ends[0][::-1], sec, ends[1]], 0).transpose(1, 0, 2))


def brow_ornament(part):
    """Stylised uraeus over the band, one solid piece: round hollow head, two side volutes, ribbed stem, thick lip below."""
    nz, nu = 340, 150
    zz = np.linspace(12.90, 13.86, nz)
    half = table(zz, np.array([(12.90, .10), (12.93, .150), (13.07, .160), (13.11, .150), (13.15, .165), (13.32, .195), (13.37, .205), (13.41, .250),
                               (13.465, .274), (13.51, .256), (13.55, .200), (13.575, .125), (13.61, .112), (13.65, .150), (13.70, .163), (13.76, .150), (13.80, .122), (13.835, .080), (13.86, .02)]), 0.007)
    face = np.interp(zz, [12.90, 13.05, 13.35, 13.50, 13.60, 13.72, 13.80, 13.86], [-1.25, -1.24, -1.18, -1.12, -1.09, -1.15, -1.155, -1.12])
    u = np.linspace(-1, 1, nu)
    X, Z = u[:, None] * half[None], np.repeat(zz[None], nu, 0)
    a = np.abs(X)
    edge = (half[None] - a) / np.sqrt(1 + np.gradient(half, zz)[None] ** 2)       # distance to the outline
    r_head, r_vol = np.hypot(X, Z - 13.705), np.hypot(a - .195, Z - 13.465)
    h = 0.022 * np.exp(-((edge - 0.028) / 0.020) ** 2)                              # rim
    h -= 0.075 * smooth((0.112 - r_head) / 0.05) + 0.060 * smooth((0.058 - r_vol) / 0.035)
    channel = smooth((0.112 - a) / 0.03) * smooth((Z - 13.09) / 0.02) * smooth((13.70 - Z) / 0.08)
    h -= 0.040 * channel
    h += channel * (0.050 * np.exp(-(X / 0.030) ** 2) + 0.022 * np.exp(-((a - 0.078) / 0.012) ** 2))
    h += 0.055 * np.sqrt(np.clip(1 - ((Z - 13.00) / 0.095) ** 2, 0, 1))             # lip below
    h -= 0.045 * (1 - smooth(edge / 0.03)) + 0.018 * K.pits(np.stack([X, 0 * X, Z], -1).reshape(-1, 3), 6.0, 0.02, 0.3, 77).reshape(X.shape)
    F = np.stack([X, face[None] - h, Z], -1)
    back = F.copy()
    back[..., 0] *= 0.94
    back[..., 1] = face[None] + np.interp(zz, [12.9, 13.3, 13.45, 13.58, 13.72, 13.86], [0.20, 0.25, 0.20, 0.10, 0.10, 0.04])
    walls = [F[-1:] + (back[-1:] - F[-1:]) * q for q in (.15, .4, .7)] + [back[::-1]] + [back[:1] + (F[:1] - back[:1]) * q for q in (.3, .6, .85)]
    sec = np.concatenate([F, *walls], 0)
    ends = [np.repeat(sec[:, j:j + 1].mean(0, keepdims=True), len(sec), 0) for j in (0, nz - 1)]
    part.solid(np.concatenate([ends[0], sec, ends[1]], 1))


# ---------------------------------------------------------------- head cloth
def head_cloth(part, bvh):
    # z: half width, y back, y of the front edge
    prof = np.array([(10.8, 1.10, 1.22, .38), (11.05, 1.06, 1.16, .36), (11.4, 1.0, 1.08, .34), (12.0, .92, .99, .30), (12.4, .86, .95, .28), (12.75, .80, .92, .30)])
    ph = np.linspace(-math.pi / 2, math.pi / 2, 520)
    zs = np.linspace(10.82, 12.78, 460)
    A, Z = np.meshgrid(ph, zs, indexing="ij")
    a, b, f = (table(Z, prof[:, [0, k]], 0.1) for k in (1, 2, 3))
    s, c = np.sin(A), np.cos(A)
    k = (np.abs(s) ** 3 + np.abs(c) ** 3) ** (-1 / 3)

    def place(o):
        return np.stack([(a + o) * s * k, f + (b - f + o) * c * k, Z], -1)
    base = place(0.0)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(base[:, 200], axis=0), axis=1))])[:, None]
    r = (Z - 0.03 * K.fbm(np.stack([arc + 0 * Z, 0 * Z, Z], -1).reshape(-1, 3), 1.3, 95).reshape(Z.shape)) / 0.105
    g = np.exp(-((0.5 - np.abs(r % 1 - 0.5)) / 0.13) ** 2)
    side = smooth((np.abs(A) - 0.80) / 0.05)                   # the wings are woven in squares, the middle is ribbed
    v = np.exp(-((0.5 - np.abs((arc / 0.17) % 1 - 0.5)) / 0.09) ** 2) * side
    h = 0.030 * (1 - np.maximum(g, v)) + 0.010 * side
    h = h - (0.025 * K.cracks(base.reshape(-1, 3), 1.4, 0.014, 0.35, 96)).reshape(h.shape)
    P = place(h)
    # front faces of the wings beside the neck, joined to the outer surface through an inner wall
    t = np.linspace(0, 1, 40)[1:]
    rib = 0.022 * (1 - np.stack([g[0], g[-1]]))
    faces = []
    for j, sd in ((0, -1), (-1, 1)):
        x_in = np.interp(zs, [11.0, 12.8], [0.45, 0.50])
        F = np.stack([np.stack([P[j, :, 0] + (sd * x_in - P[j, :, 0]) * q, P[j, :, 1], zs], -1) for q in t], 0)
        F[..., 1] -= rib[j] * smooth(np.minimum(t, 1 - t) / 0.05)[:, None]
        F[..., 1] += 0.016 * np.exp(-(((0.5 - np.abs((t * 3.2) % 1 - 0.5))) / 0.08) ** 2)[:, None]
        faces.append(F)
    sec = np.concatenate([P, faces[1], faces[0][::-1]], 0)
    ends = [np.repeat(sec[:, j:j + 1].mean(0, keepdims=True), len(sec), 0) for j in (0, len(zs) - 1)]
    part.solid(np.concatenate([ends[0], sec, ends[1]], 1))
    # ribbed queue down the back, over the collar
    n = 900
    k = []                                                      # just clear of the back and the collar on it
    for y, z in ((.98, 12.76), (.98, 12.4), (1.04, 11.9), (1.15, 11.4), (1.24, 11.1), (1.32, 10.8), (1.38, 10.5), (1.42, 10.24)):
        hit = [bvh.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0)))[0] for x in (0, .25, .5)]
        k.append((0, max([y] + [q.y + 0.07 for q in hit if q is not None and z < 11.5]), z))
    print("QUEUE", [round(q[1], 2) for q in k])
    p = K.path(k, n)
    z = p[:, 2]
    half = np.interp(z, [10.2, 11.0, 12.0, 12.8], [0.53, 0.57, 0.65, 0.70])
    rib = np.abs(np.sin(math.pi * (z - 10.2) / 0.0985)) ** 0.55
    u = np.linspace(-1, 1, 90)
    lines = sum(np.exp(-((u - c0) / 0.012) ** 2) for c0 in (-0.78, -0.26, 0.26, 0.78))
    off = (0.04 + 0.040 * rib[None]) * np.sqrt(np.clip(1 - np.abs(u) ** 7, 0, 1))[:, None] - 0.010 * lines[:, None]
    T = np.gradient(p, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    nb = np.stack([0 * z, -T[:, 2], T[:, 1]], 1)                # outward (+y) and square to the path
    F = np.stack([u[:, None] * (half * (0.985 + 0.015 * rib))[None], p[None, :, 1] + off * nb[None, :, 1], p[None, :, 2] + off * nb[None, :, 2]], -1)
    sec = np.concatenate([F, (F - 0.34 * nb[None] * (1, 1, 0.3))[::-1]], 0)
    ends = [np.repeat(sec[:, j:j + 1].mean(0, keepdims=True), len(sec), 0) for j in (0, n - 1)]
    part.solid(np.concatenate([ends[0], sec, ends[1]], 1))


def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    body, eyes = base_body()
    shape_head(body, eyes)
    carve_eyes(body, eyes)
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    reg = K.Part("regalia")
    collar(reg, bvh)
    beard(reg)
    crown(reg)
    plume(reg, 1)
    plume(reg, -1)
    brow_ornament(reg)
    head_cloth(reg, bvh)
    wear(body)
    co = K.coords(body)
    inside = co[:, 2] > band_low(np.arctan2(co[:, 0], -(co[:, 1] - 0.05))) + 0.07
    K.delete_verts(body, inside | (co[:, 2] < FLOOR - 0.05))
    core = K.Part("rubble")
    rubble(core)
    K.export(OUT % "body", [K.decimate(body, 640000), *eyes, core.build()])
    K.export(OUT % "regalia", [K.decimate(reg.build(), 620000)])


main()
