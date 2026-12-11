"""Generate isis_colossus.sculta (P8: Isis-Hathor colossus, right side of the terrace).

Global plan coordinates (Sculta, m, Z-up, front = -y). Terrace top z = 3.8.
Run: python isis_colossus_gen.py  -> writes isis_colossus.sculta next to this file.
"""
import math
import os
import random

random.seed(11)
Z0 = 3.8          # terrace top
BX = 24.4         # body axis x
HX = 24.3         # head axis x
HY = 4.95         # head center y
MAT = 'mat("sandstone", color=(0.80,0.59,0.32), roughness=0.86)'
MAT_FACE = 'mat("sandstone", color=(0.82,0.61,0.34), roughness=0.72)'


def f3(p):
    return "(%.3f,%.3f,%.3f)" % p


def L3(ps):
    return "[" + ",".join(f3(p) for p in ps) + "]"


def L2(ps):
    return "[" + ",".join("(%.3f,%.3f)" % p for p in ps) + "]"


def circle(r, n=14):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


# ---------------------------------------------------------------- body (dress + torso)
# rows: z above terrace, half-width a, front y, back y
BODY = [  # round 2: thin waist, wide curved hips, defined bust, slight hem flare
    (-0.05, 4.70, 3.00, 7.60),
    (0.80, 4.50, 3.15, 7.55),
    (3.00, 4.28, 3.45, 7.45),
    (6.00, 4.25, 3.50, 7.40),
    (8.50, 4.60, 3.35, 7.40),
    (10.50, 4.95, 3.25, 7.40),
    (12.00, 5.00, 3.25, 7.35),
    (13.40, 4.30, 3.25, 7.15),
    (14.60, 3.30, 3.40, 6.90),
    (15.60, 2.60, 3.50, 6.70),
    (16.80, 2.60, 3.55, 6.65),
    (18.00, 2.90, 3.60, 6.75),
    (19.20, 3.20, 3.60, 6.85),
    (20.40, 3.55, 3.60, 6.90),
    (21.40, 3.95, 3.70, 6.90),
    (22.40, 3.90, 3.95, 6.80),
    (23.05, 2.60, 4.30, 6.40),
    (23.55, 1.25, 4.60, 6.00),
]
NEXP = 2.5

# With the Blender body, the dress above the hips hugs the body's measured sections (tools/blender_figure.py writes
# gerado/isis_body.sections.json): 0.12 m outside it, so the dress edge under the bust sits on the skin.
SECTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gerado", "isis_body.sections.json")
HUG_FROM = 12.5   # terrace-relative: old hip rows below this, body-hugging rows from HUG_START up
HUG_START = 14.2
if os.path.exists(SECTIONS):
    import json
    PAD = 0.12
    hug = []
    for z, x0, x1, y0, y1 in json.load(open(SECTIONS))["rows"]:
        if hug and y1 - y0 < 2.5:   # sparse band (back missed): keep the row below's back
            y1 = hug[-1][3] - PAD
        hug.append((z - Z0, (x1 - x0) / 2 + PAD, y0 - PAD, y1 + PAD))
    hug = [r for r in hug if r[0] >= HUG_START]
    # 3-row moving average: single sections are noisy (sparse vertices) and Catmull-Rom turns noise into ledges
    hug = [(hug[i][0],) + tuple(sum(hug[j][c] for j in range(max(i - 1, 0), min(i + 2, len(hug))))
                                / (min(i + 2, len(hug)) - max(i - 1, 0)) for c in (1, 2, 3)) for i in range(len(hug))]
    BODY = [r for r in BODY if r[0] < HUG_FROM] + hug[::2]


def catmull(rows, z):
    """Smooth interpolation of the body table at height z (per column)."""
    zs = [r[0] for r in rows]
    if z <= zs[0]:
        return rows[0][1:]
    if z >= zs[-1]:
        return rows[-1][1:]
    i = max(k for k in range(len(zs) - 1) if zs[k] <= z)
    p0 = rows[max(i - 1, 0)]
    p1 = rows[i]
    p2 = rows[i + 1]
    p3 = rows[min(i + 2, len(rows) - 1)]
    t = (z - p1[0]) / (p2[0] - p1[0])
    out = []
    for c in range(1, 4):
        a0, a1, a2, a3 = p0[c], p1[c], p2[c], p3[c]
        v = 0.5 * ((2 * a1) + (-a0 + a2) * t + (2 * a0 - 5 * a1 + 4 * a2 - a3) * t * t
                   + (-a0 + 3 * a1 - 3 * a2 + a3) * t ** 3)
        out.append(v)
    return out


def sec_pts(a, yf, yb, n=40, wave=0.0):
    yc = (yf + yb) / 2
    b = (yb - yf) / 2
    pts = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        c, s = math.cos(ang), math.sin(ang)
        k = 1 + wave * math.sin(9 * ang)  # soft waves at the hem
        x = a * k * math.copysign(abs(c) ** (2 / NEXP), c)
        y = yc + b * k * math.copysign(abs(s) ** (2 / NEXP), s)
        pts.append((BX + x, y))
    return pts


def front_y(dx, zr, inset=0.0):
    """Front surface y of the body at x offset dx and height zr (above terrace)."""
    a, yf, yb = catmull(BODY, zr)
    yc = (yf + yb) / 2
    b = (yb - yf) / 2
    u = min(abs(dx) / a, 0.999)
    return yc - b * (1 - u ** NEXP) ** (1 / NEXP) + inset


body_zs = [BODY[0][0]] + [0.4 + i * 0.6 for i in range(38)] + [BODY[-1][0]]
body_zs = sorted(set(round(z, 3) for z in body_zs if z <= BODY[-1][0]))
body_secs = []
for z in body_zs:
    a, yf, yb = catmull(BODY, z)
    wv = 0.03 * max(0.0, 1 - max(z, 0) / 2.5)
    body_secs.append("(%.3f,%s)" % (Z0 + z, L2(sec_pts(a, yf, yb, wave=wv))))
body_loft = "loft([" + ",".join(body_secs) + "])"

# navel, hip cavity (missing block, inner-left hip), shallow exfoliation plates on thighs
navel = (BX, front_y(0, 15.9) + 0.05, Z0 + 15.9)
hip_dx = -3.2
hip_y = front_y(hip_dx, 11.3)
hip_ang = math.degrees(math.atan2(front_y(hip_dx + 0.1, 11.3) - front_y(hip_dx - 0.1, 11.3), 0.2))
plates = []
for dx, zr, w, h in ((-1.6, 8.6, 0.9, 0.7), (1.9, 7.2, 0.7, 1.0), (-1.2, 5.6, 0.6, 0.5), (1.4, 9.8, 0.5, 0.45)):
    plates.append((dx, zr, w, h, front_y(dx, zr)))

# crack grooves: thin boxes on thighs/hips, branching downwards
cracks = []
for (x0, z0, x1, z1) in ((-2.9, 12.2, -2.2, 10.6), (-2.2, 10.6, -2.6, 8.9), (-2.2, 10.6, -1.5, 9.4),
                         (2.6, 11.8, 2.0, 10.0), (2.0, 10.0, 2.4, 8.2), (2.0, 10.0, 1.2, 9.0),
                         (-0.7, 7.8, -1.0, 6.0), (0.9, 6.4, 1.3, 4.6), (-3.3, 9.0, -3.0, 7.2)):
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    ln = math.hypot(x1 - x0, z1 - z0)
    ang = math.degrees(math.atan2(x1 - x0, z1 - z0))  # tilt in xz (rot about y: +ang moves top to +x)
    cracks.append((mx, mz, ln, -ang, front_y(mx, mz)))

body_ops = []  # navel cut dropped: a round pit on the dress read as a pin hole (level-4 audit)
# missing block on the inner hip: irregular 7-sided outline, 2-step floor (0.13 / 0.25 m), chipped rim.
# Cutters are extrude2d prisms in a local (u, v) plane, rot(90,0,0) turns local +z into world -y (outward),
# then rot about z aligns them with the surface tangent and move puts them on the surface point.
LOSS_OUT = [(-0.50, -0.30), (-0.18, -0.42), (0.30, -0.36), (0.52, -0.05), (0.40, 0.30), (-0.05, 0.40), (-0.44, 0.18)]
LOSS_IN = [(-0.30, -0.18), (0.10, -0.26), (0.30, -0.02), (0.16, 0.22), (-0.20, 0.20)]
CHIPS = [[(0.40, 0.22), (0.62, 0.20), (0.55, 0.42), (0.36, 0.40)],
         [(-0.62, -0.22), (-0.45, -0.46), (-0.30, -0.30)],
         [(-0.15, 0.36), (0.12, 0.36), (0.0, 0.55)]]


def loss_cut(poly, depth, k=1.25):
    poly = [(u * k, v * k) for u, v in poly]
    return "| cut(extrude2d(%s, %.3f, 0.5) | rot(90,0,0) | rot(0,0,%.1f) | move(%.3f,%.3f,%.3f))" % (
        L2(poly), -depth, hip_ang, BX + hip_dx, hip_y, Z0 + 11.3)


# the hip loss read as a polygonal plug at gate distance (level-4 audit): left to the material's spall
# body_ops += [loss_cut(LOSS_OUT, 0.13), loss_cut(LOSS_IN, 0.25)] + [loss_cut(c, 0.06) for c in CHIPS]
for dx, zr, w, h, y in plates[:0]:  # exfoliation plates read as rectangles: left to the material
    body_ops.append("| cut(box(%.2f,0.08,%.2f, at=(%.3f,%.3f,%.3f)))" % (w, h, BX + dx, y - 0.01, Z0 + zr))
for mx, mz, ln, ang, y in cracks:
    body_ops.append("| cut(box(0.025,0.1,%.2f, at=(%.3f,%.3f,%.3f), rot=(0,%.1f,0)))" % (ln, BX + mx, y, Z0 + mz, ang))

# ---------------------------------------------------------------- dress reliefs
def surface_path(fn, n=24):
    return [fn(i / (n - 1)) for i in range(n)]


def ring_at(zr, inset=0.02, n=40):
    a, yf, yb = catmull(BODY, zr)
    pts = sec_pts(a + inset, yf - inset, yb + inset, n)
    pts = pts + [pts[0]]
    return [(x, y, Z0 + zr) for x, y in pts]


bust_edge = ring_at(18.9)
vline = []
for i in range(21):
    t = -1 + 2 * i / 20
    a = catmull(BODY, 15.5)[0]
    dx = t * (a - 0.05)
    zr = 14.6 + 1.6 * abs(t) ** 1.2
    vline.append((BX + dx, front_y(dx, zr, -0.02), Z0 + zr))
fold = []
for i in range(16):
    t = i / 15
    zr = 12.2 - t * 12.15
    dx = -1.3 + 0.45 * t
    fold.append((BX + dx, front_y(dx, zr, 0.22), Z0 + zr))  # r=0.3 centred 0.22 inside: ~8 cm relief
fold = [p for p in fold if p[2] > Z0 + 0.04][::-1]  # bottom -> top so the sweep tapers out at the hip
# short soft folds at the flared hem
hem_folds = []
for dx0, lean in ((-3.1, -0.25), (-2.1, -0.15), (0.5, 0.1), (1.7, 0.18), (2.9, 0.28)):
    pts = []
    for i in range(8):
        t = i / 7
        zr = 2.6 - t * 2.45
        dx = dx0 + lean * t
        pts.append((BX + dx, front_y(dx, zr, 0.12), Z0 + zr))  # r=0.18 centred 0.12 inside: ~6 cm
    hem_folds.append(pts[::-1])

# ---------------------------------------------------------------- breasts
BR_Z = 19.95
br = []
for s in (-1, 1):
    dx = 1.6 * s
    y = front_y(dx, BR_Z) + 0.45
    br.append((BX + dx, y, Z0 + BR_Z))
nip = [(x, y - 1.18, z - 0.05) for x, y, z in br]

# ---------------------------------------------------------------- collar and pendant
collar = []
for k in range(4):
    pts = []
    for i in range(21):
        t = -1 + 2 * i / 20
        dx = 2.45 * t
        zr = 22.85 - 1.05 * (1 - t * t) - k * 0.2
        pts.append((HX + dx, front_y(dx, zr, -0.03), Z0 + zr))
    collar.append(pts)
pend_z = 21.2
pend = (HX, front_y(0, 21.6) - 0.12, Z0 + pend_z)

# ---------------------------------------------------------------- arms
def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def add3(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def mul(a, s):
    return tuple(x * s for x in a)


def norm(a):
    l = math.sqrt(sum(x * x for x in a))
    return tuple(x / l for x in a)


def G(x, y, zr):
    return (x, y, Z0 + zr)


# raised arm (her right, our left, -x)
S1, E1, W1 = G(20.45, 5.15, 22.35), G(17.0, 4.55, 16.2), G(15.05, 4.2, 22.3)
# pendant arm (her left, our right, +x)
S2, E2, W2 = G(28.35, 5.2, 22.35), G(29.6, 5.4, 15.2), G(30.45, 5.15, 8.6)

R_SH, R_EL, R_WR = 1.15, 0.92, 0.62


def seg_sweep(a, b, r0, r1, bulge=(0, 0, 0)):
    m = add3(lerp(a, b, 0.5), bulge)
    return "sweep(%s, bezier(%s, segs=12), scale_end=%.3f)" % (L2(circle(r0, 16)), L3([a, m, b]), r1 / r0)


def band(a, b, t, r, length):
    d = norm(sub(b, a))
    c = lerp(a, b, t)
    p0 = add3(c, mul(d, -length / 2))
    p1 = add3(c, mul(d, length / 2))
    return "sweep(%s, bezier(%s, segs=2))" % (L2(circle(r, 18)), L3([p0, p1]))


def arm_r(t, r0, r1):
    return r0 + (r1 - r0) * t


# hands
def hand(wrist, udir, side, fwd, palm_len, finger_len, curl, spread):
    """Palm as a loft-free scaled sphere + 4 fingers + thumb, all sweeps. Returns sculta lines."""
    u = norm(udir)
    pc = add3(wrist, mul(u, palm_len * 0.5))
    lines = []
    fingers = []
    for k, off in enumerate((-0.33, -0.11, 0.11, 0.33)):
        ln = finger_len * (0.9, 1.0, 0.97, 0.8)[k]
        base = add3(add3(wrist, mul(u, palm_len * 0.85)), mul(side, off * (1 + spread)))
        mid = add3(add3(base, mul(u, ln * 0.55)), mul(fwd, curl * 0.4))
        tip = add3(add3(add3(base, mul(u, ln)), mul(fwd, curl)), mul(side, off * spread))
        fingers.append(seg3(base, mid, tip, 0.176, 0.127))
    # thumb
    tb = add3(add3(wrist, mul(u, palm_len * 0.25)), mul(side, 0.42))
    tm = add3(add3(tb, mul(side, 0.38)), mul(u, 0.38))
    tt = add3(add3(add3(tm, mul(side, 0.28)), mul(u, 0.5)), mul(fwd, curl * 0.5))
    fingers.append(seg3(tb, tm, tt, 0.19, 0.13))
    return pc, fingers


def seg3(a, m, b, r0, r1):
    return "sweep(%s, bezier(%s, segs=10), scale_end=%.3f)" % (L2(circle(r0, 10)), L3([a, m, b]), r1 / r0)


def palm_expr(pc, sx, sy, sz, rx, ry, rz):
    return "sphere(1) | scale(%.3f,%.3f,%.3f) | rot(%.1f,%.1f,%.1f) | move(%.3f,%.3f,%.3f)" % (
        sx, sy, sz, rx, ry, rz, pc[0], pc[1], pc[2])


# raised hand: up and slightly outward, palm forward, fingers bent back a bit
u1 = norm((-0.33, -0.05, 1.0))
side1 = norm((1.0, 0, 0.33))      # toward the head (thumb side)
fwd1 = (0, 1.0, 0)                # fingers lean back (+y): palm opens forward/up
pc1, fing1 = hand(W1, u1, side1, fwd1, 1.6, 1.55, 0.3, 0.25)
palm1 = palm_expr(pc1, 0.73, 0.29, 0.92, -12, -18, 0)
# pendant hand: down, palm toward the thigh (-x), fingers curl slightly forward/inward
u2 = norm((0.05, -0.03, -1.0))
side2 = (0, -1.0, 0)              # thumb forward
fwd2 = (-1.0, 0, 0)               # curl toward the thigh
pc2, fing2 = hand(W2, u2, side2, fwd2, 1.55, 1.55, 0.38, 0.08)
palm2 = palm_expr(pc2, 0.3, 0.7, 0.88, 0, 5, 0)

# armbands (upper arm) and bracelets (3 rings at wrist)
def arm_bands(S, E, W):
    t_band = 0.32
    rb = arm_r(t_band, R_SH, R_EL)
    up = [band(S, E, t_band, rb + 0.08, 0.6),
          band(S, E, t_band - 0.055, rb + 0.13, 0.08),
          band(S, E, t_band + 0.055, rb + 0.13, 0.08)]
    br_ = [band(E, W, 0.93 - k * 0.04, R_WR + 0.11 + 0.01 * k, 0.12) for k in range(3)]
    return up, br_


bands1, brace1 = arm_bands(S1, E1, W1)
bands2, brace2 = arm_bands(S2, E2, W2)

# ---------------------------------------------------------------- head
HZ = Z0 + 26.7
# eyes, brows
eyes = [(HX + s * 0.47, 3.68, HZ + 0.25) for s in (-1, 1)]
lid = []
brow = []
for s in (-1, 1):
    lid.append([(HX + s * (0.47 + 0.32 * t), 3.67 + 0.12 * abs(t) ** 2, HZ + 0.33 + 0.07 * (1 - t * t))
                for t in [-1 + 2 * i / 8 for i in range(9)]])
    brow.append([(HX + s * (0.47 + 0.42 * t), 3.70 + 0.16 * abs(t) ** 2, HZ + 0.62 + 0.10 * (1 - t * t))
                 for t in [-1 + 2 * i / 8 for i in range(9)]])
nose = "loft([(%.3f,%s),(%.3f,%s),(%.3f,%s)])" % (
    HZ - 0.5, L2([(HX - 0.3, 3.62), (HX + 0.3, 3.62), (HX, 3.04)]),
    HZ - 0.05, L2([(HX - 0.19, 3.62), (HX + 0.19, 3.62), (HX, 3.25)]),
    HZ + 0.45, L2([(HX - 0.13, 3.62), (HX + 0.13, 3.62), (HX, 3.48)]))

# ---------------------------------------------------------------- wig
WIG = [  # z above terrace, half-width, front y, back y; rounded dome following the skull
    (22.5, 2.60, 4.60, 6.70),
    (23.8, 2.95, 4.50, 6.90),
    (25.3, 3.00, 4.45, 6.95),
    (26.6, 2.75, 4.45, 6.90),
    (27.6, 2.35, 4.40, 6.70),
    (28.3, 1.85, 4.45, 6.45),
    (28.85, 1.30, 4.65, 6.15),
    (29.2, 0.70, 4.95, 5.80),
]
wig_secs = []
for z, a, yf, yb in WIG:
    pts = [(x - BX + HX, y) for x, y in sec_pts(a, yf, yb, 40)]
    wig_secs.append("(%.3f,%s)" % (Z0 + z, L2(pts)))
wig_loft = "loft([" + ",".join(wig_secs) + "])"


def wig_sec(zr):
    zr = min(max(zr, WIG[0][0]), WIG[-1][0])
    for q in range(len(WIG) - 1):
        if WIG[q][0] <= zr <= WIG[q + 1][0]:
            t = (zr - WIG[q][0]) / (WIG[q + 1][0] - WIG[q][0])
            return [WIG[q][c] + (WIG[q + 1][c] - WIG[q][c]) * t for c in (1, 2, 3)]


def wig_front(dx, zr):
    a, yf, yb = wig_sec(zr)
    yc, b = (yf + yb) / 2, (yb - yf) / 2
    u = min(abs(dx) / a, 0.999)
    return yc - b * (1 - u ** NEXP) ** (1 / NEXP)


# lappet braids: relief tubes following the wig dome, falling over the shoulders onto the chest.
# Two rows (separate parts); tubes inside a row do not touch (spacing 0.26 > 2r), so add() is safe.
BR_R = 0.12
lappet_rows = [[], []]
beads = []
for s in (-1, 1):
    for row in (0, 1):
        for i in range(6):
            o = 1.40 + i * 0.26 + row * 0.13
            prof = [(28.05 - 0.45 * (o - 1.4), 0.9), (26.8, 1.0), (25.3, 1.04), (24.0, 1.07),
                    (23.0, 1.10), (22.1, 1.12), (21.45, 1.12)]
            pts = []
            for zr, k in prof:
                dx = o * k
                y = wig_front(dx, zr) - 0.05
                if zr < 23.9:
                    y = min(y, front_y(dx, zr) - 0.13)
                y += row * 0.16
                pts.append((HX + s * dx, y, Z0 + zr))
            lappet_rows[row].append(pts)
            if row == 0:
                beads.append((pts[-1][0], pts[-1][1], pts[-1][2] - 0.12))
# back braids around the rear half of the wig (texture of the mass)
back_b = []
a, yf, yb = wig_sec(24.8)
for i in range(26):
    ang = math.pi * (0.06 + 0.88 * i / 25)  # rear half
    c, s_ = math.cos(ang), math.sin(ang)
    x = (a + 0.02) * math.copysign(abs(c) ** (2 / NEXP), c)
    y = (yf + yb) / 2 + ((yb - yf) / 2 + 0.02) * math.copysign(abs(s_) ** (2 / NEXP), s_)
    back_b.append((HX + x, y, Z0 + 24.8))

# vulture-cap stripes: short curved ribs on the wig crown sides, under the modius
stripes = []
for s in (-1, 1):
    for k in range(10):
        az = math.radians(205 + k * 13) if s < 0 else math.radians(-25 - k * 13)
        pts = []
        for j in range(5):
            zr = 28.55 - j * 0.28
            a_, yf_, yb_ = 0.0, 0.0, 0.0
            # interpolate wig section
            for q in range(len(WIG) - 1):
                if WIG[q][0] <= zr <= WIG[q + 1][0]:
                    t = (zr - WIG[q][0]) / (WIG[q + 1][0] - WIG[q][0])
                    a_ = WIG[q][1] + (WIG[q + 1][1] - WIG[q][1]) * t
                    yf_ = WIG[q][2] + (WIG[q + 1][2] - WIG[q][2]) * t
                    yb_ = WIG[q][3] + (WIG[q + 1][3] - WIG[q][3]) * t
            c, s2 = math.cos(az), math.sin(az)
            x = a_ * math.copysign(abs(c) ** (2 / NEXP), c)
            y = (yf_ + yb_) / 2 + (yb_ - yf_) / 2 * math.copysign(abs(s2) ** (2 / NEXP), s2)
            pts.append((HX + x, y, Z0 + zr))
        stripes.append(pts)

# ---------------------------------------------------------------- modius, uraeus, disc, horns
MY = 5.25
MZ = 28.35
frieze = []
for i in range(28):
    ang = 2 * math.pi * i / 28
    frieze.append((HX + 1.66 * math.cos(ang), MY + 1.66 * math.sin(ang), Z0 + MZ + 0.6))
uraeus_body = [(HX, MY - 1.62, Z0 + MZ + 0.15), (HX, MY - 1.95, Z0 + MZ + 0.7),
               (HX, MY - 1.75, Z0 + MZ + 1.15), (HX, MY - 1.95, Z0 + MZ + 1.55)]
DZ = 32.9
DR = 2.6
dimples = []
for i in range(90):
    # random points on the front/side hemisphere of the disc
    th = random.uniform(-math.pi * 0.95, -math.pi * 0.05)  # azimuth in xz plane around y... use spherical
    ph = random.uniform(-1.3, 1.3)
    u = random.uniform(0, 2 * math.pi)
    v = random.uniform(-0.95, 0.95)
    x = math.sqrt(1 - v * v) * math.cos(u)
    z = math.sqrt(1 - v * v) * math.sin(u)
    y = -abs(v)  # front half
    dimples.append((HX + DR * x, MY + 1.5 * y, Z0 + DZ + DR * z))
dimple_sizes = {}
for p in dimples:
    r = random.choice((0.05, 0.08, 0.11))
    dimple_sizes.setdefault(r, []).append(p)

horns = []
for s in (-1, 1):
    pts = [(1.15, MZ + 1.05), (2.55, MZ + 1.6), (3.3, MZ + 3.3), (3.15, MZ + 5.6),
           (3.55, MZ + 7.4), (4.6, MZ + 8.1), (5.55, MZ + 7.85)]
    horns.append([(HX + s * px, MY, Z0 + pz) for px, pz in pts])


# ---------------------------------------------------------------- write
def tube_line(pts, r):
    return "tube(%s, r=%.3f)" % (L3(pts), r)


out = []
w = out.append
w("# isis_colossus: P8 Isis-Hathor colossus (right). GENERATED by isis_colossus_gen.py; edit the generator, not by hand.")
w("# Global plan coordinates (Sculta, Z-up, front = -y); terrace top z=3.8, body axis x=%.1f." % BX)
w("# Organic forms: lofts of superellipse sections (body, wig), sweeps (arms, horns, fingers), scaled spheres (head).")
w("")
w("# P8.1 lower block (dress fused into it) + dorsal pillar")
blk = [(21.6, 6.3), (27.2, 6.3), (28.4, 7.5), (28.4, 9.5), (20.4, 9.5), (20.4, 7.5)]
w("base_block = extrude2d(%s, 3.75, 15.8) | bevel(all, 0.08) | %s" % (L2(blk), MAT))
w("back_pillar = box(3.6, 3.0, 14.6, at=(24.4, 8.0, 0), z0=15.6) | bevel(all, 0.06) | " + MAT)
w("")
w("# P8.2 + P8.3 body: sheath dress and female torso in one loft; navel, hip cavity, exfoliation plates, cracks")
w("body = " + body_loft)
for o in body_ops:
    w("  " + o)
w("  | smooth(50) | " + MAT)
w("")
w("# P8.2 dress reliefs: upper edge under the bust, V waistline, thin relief lines")
w("dress_edge = " + tube_line(bust_edge, 0.05))
w("  | add(" + tube_line(vline, 0.045) + ")")
w("  | " + MAT)
w("# P8.2 broad soft pleat on the inner side + soft folds at the hem (tapered sweeps, fade into the dress)")
w("dress_pleat = sweep(%s, nurbs(%s, segs=24), scale_end=0.72)" % (L2(circle(0.3, 16)), L3(fold)))
for hf in hem_folds:
    w("  | add(sweep(%s, nurbs(%s, segs=12), scale_end=0.6))" % (L2(circle(0.18, 12)), L3(hf)))
w("  | smooth(60) | " + MAT)
w("")
w("# P8.3 breasts with nipples")
w("breasts = sphere(1) | scale(1.45,1.2,1.3) | move%s" % f3(br[0]))
w("  | add(sphere(1) | scale(1.45,1.2,1.3) | move%s)" % f3(br[1]))
w("  | add(sphere(0.13, at=%s))" % L3(nip))
w("  | smooth(50) | " + MAT)
w("")
w("# neck")
w("neck = cyl(1.02, 2.9, segs=28, at=(%.3f, 5.05, 0), z0=%.3f) | smooth(50) | %s" % (HX, Z0 + 22.8, MAT))
w("")
w("# P8.8 broad collar (4 bands) + elongated pendant")
w("collar = " + tube_line(collar[0], 0.1))
for c in collar[1:]:
    w("  | add(" + tube_line(c, 0.1) + ")")
w("  | add(sphere(1) | scale(0.2,0.12,0.6) | move%s)" % f3(pend))
w("  | " + MAT)
w("")
w("# P8.4 raised arm (her right): shoulder cap, upper arm, elbow, forearm, palm, fingers")
w("arm_raised = sphere(%.2f, at=%s)" % (R_SH, f3(add3(S1, (0.15, 0, -0.2)))))
w("  | add(" + seg_sweep(S1, E1, R_SH, R_EL, (-0.1, 0, 0.1)) + ")")
w("  | add(sphere(%.2f, at=%s))" % (R_EL + 0.05, f3(E1)))
w("  | add(" + seg_sweep(E1, W1, R_EL, R_WR, (0.1, 0, 0)) + ")")
w("  | smooth(50) | " + MAT)
w("hand_raised = " + palm1)
for f in fing1:
    w("  | add(" + f + ")")
w("  | smooth(50) | " + MAT)
w("")
w("# P8.5 pendant arm (her left)")
w("arm_pendant = sphere(%.2f, at=%s)" % (R_SH, f3(add3(S2, (-0.15, 0, -0.2)))))
w("  | add(" + seg_sweep(S2, E2, R_SH, R_EL, (0.15, 0, 0)) + ")")
w("  | add(sphere(%.2f, at=%s))" % (R_EL + 0.05, f3(E2)))
w("  | add(" + seg_sweep(E2, W2, R_EL, R_WR, (0.05, -0.05, 0)) + ")")
w("  | smooth(50) | " + MAT)
w("hand_pendant = " + palm2)
for f in fing2:
    w("  | add(" + f + ")")
w("  | smooth(50) | " + MAT)
w("")
w("# P8.6 armbands (band + two rims) and P8.7 bracelets (3 rings)")
allb = bands1 + bands2 + brace1 + brace2
w("bands = " + allb[0])
for b in allb[1:]:
    w("  | add(" + b + ")")
w("  | " + MAT)
w("")
w("# P8.9 head and face (smooth stone): skull, jaw, chin, nose, lips, eyes, lids, brows, ears, earrings")
w("head = sphere(1) | scale(1.2,1.45,1.75) | move(%.3f,%.3f,%.3f)" % (HX, HY, HZ))
w("  | add(sphere(1) | scale(0.95,1.05,0.92) | move(%.3f,4.55,%.3f))" % (HX, HZ - 0.78))
w("  | add(sphere(1) | scale(0.45,0.38,0.38) | move(%.3f,3.70,%.3f))" % (HX, HZ - 1.33))
for sx in (-1, 1):  # cheekbones
    w("  | add(sphere(1) | scale(0.42,0.26,0.34) | move(%.3f,3.97,%.3f))" % (HX + sx * 0.6, HZ - 0.2))
w("  | smooth(50) | " + MAT_FACE)
w("face = " + nose)
w("  | add(sphere(1) | scale(0.34,0.18,0.14) | move(%.3f,3.34,%.3f))" % (HX, HZ - 0.43))
w("  | add(sphere(1) | scale(0.4,0.16,0.11) | move(%.3f,3.45,%.3f))" % (HX, HZ - 0.74))
w("  | add(sphere(1) | scale(0.36,0.17,0.13) | move(%.3f,3.47,%.3f))" % (HX, HZ - 0.93))
for e in eyes:
    w("  | add(sphere(1) | scale(0.3,0.1,0.13) | move%s)" % f3(e))
for p in lid + brow:
    w("  | add(" + tube_line(p, 0.05) + ")")
w("  | smooth(50) | " + MAT_FACE)
w("ears = sphere(1) | scale(0.2,0.3,0.5) | move(%.3f,4.55,%.3f)" % (HX - 1.22, HZ - 0.1))
w("  | add(sphere(1) | scale(0.2,0.3,0.5) | move(%.3f,4.55,%.3f))" % (HX + 1.22, HZ - 0.1))
w("  | add(cyl(0.09, 0.4, segs=12, at=[(%.3f,4.5,%.3f),(%.3f,4.5,%.3f)]))" % (HX - 1.3, HZ - 0.82, HX + 1.3, HZ - 0.82))
w("  | smooth(50) | " + MAT_FACE)
w("")
w("# P8.10 tripartite wig: mass, lappet braids (two rows of relief tubes), beads, rear braids")
w("wig = " + wig_loft + " | smooth(50) | " + MAT)
for row, name in ((0, "braids_front"), (1, "braids_rear")):
    rows = lappet_rows[row]
    w("%s = tube(nurbs(%s, segs=16), r=%.2f)" % (name, L3(rows[0]), BR_R))
    for pts in rows[1:]:
        w("  | add(tube(nurbs(%s, segs=16), r=%.2f))" % (L3(pts), BR_R))
    w("  | " + MAT)
w("braid_beads = sphere(0.13, segs=8, at=%s) | %s" % (L3(beads), MAT))
w("braids_back = cyl(0.12, 3.4, segs=8, at=%s) | %s" % (L3(back_b), MAT))
w("")
w("# P8.10.a vulture cap: radial striped ribs on the crown under the modius")
w("cap_stripes = " + tube_line(stripes[0], 0.035))
for p in stripes[1:]:
    w("  | add(" + tube_line(p, 0.035) + ")")
w("  | " + MAT)
w("")
w("# P8.11 modius with frieze and uraeus")
w("modius = cone(1.55, 1.7, 1.25, segs=40, at=(%.3f,%.3f,0), z0=%.3f)" % (HX, MY, Z0 + MZ))
w("  | add(torus(1.66, 0.07, at=(%.3f,%.3f,%.3f)))" % (HX, MY, Z0 + MZ + 0.1))
w("  | add(torus(1.72, 0.07, at=(%.3f,%.3f,%.3f)))" % (HX, MY, Z0 + MZ + 1.15))
w("  | add(cyl(0.07, 0.6, segs=8, at=%s))" % L3(frieze))
w("  | " + MAT)
w("uraeus = " + tube_line(uraeus_body, 0.12))
w("  | add(sphere(1) | scale(0.34,0.08,0.45) | move(%.3f,%.3f,%.3f))" % (HX, MY - 1.88, Z0 + MZ + 1.25))
w("  | add(sphere(0.16, at=(%.3f,%.3f,%.3f)))" % (HX, MY - 2.0, Z0 + MZ + 1.62))
w("  | " + MAT)
w("")
w("# P8.13 solar disc (pitted) on a socket; P8.12 cow horns (lyre)")
w("disc = sphere(1) | scale(%.2f,1.5,%.2f) | move(%.3f,%.3f,%.3f)" % (DR, DR, HX, MY, Z0 + DZ))
# pitting is left to the material: 90 sphere cuts on the disc were slow and non-manifold
w("  | add(cyl(1.0, 1.1, segs=24, at=(%.3f,%.3f,0), z0=%.3f))" % (HX, MY, Z0 + MZ + 1.1))
w("  | smooth(50) | " + MAT)
w("horns = sweep(%s, nurbs(%s, segs=28), scale_end=0.222)" % (L2(circle(0.45, 16)), L3(horns[0])))
w("  | add(sweep(%s, nurbs(%s, segs=28), scale_end=0.222))" % (L2(circle(0.45, 16)), L3(horns[1])))
w("  | smooth(50) | " + MAT)

# Torso, arms, neck and head come from the Blender body (tools/blender_figure.py, isis_body.body.json ->
# gerado/isis_body.glb); the dress loft is cut under the bust. Set False to get the old loft/sweep body back.
BLENDER_BODY = True
DRESS_TOP = Z0 + 19.3
if BLENDER_BODY:
    SKIP = {"breasts", "neck", "arm_raised", "hand_raised", "arm_pendant", "hand_pendant", "head", "face", "ears", "bands", "back_pillar", "dress_edge"}  # dress_edge: thin tubes read as loose wires (level-4 audit)  # the 360 board has no dorsal pillar
    kept, drop = [], False
    for line in out:
        if line and not line.startswith(" ") and not line.startswith("#"):
            drop = line.split(" = ")[0] in SKIP
        if not drop:
            kept.append(line)
    out = kept
    i = out.index("  | smooth(50) | " + MAT, out.index("body = " + body_loft))
    out.insert(i, "  | cut(box(40, 20, 30, at=(%.3f, 5, 0), z0=%.3f))" % (BX, DRESS_TOP))
    out.append("# P8.9.a earrings (the Blender head brings the ears)")
    out.append("earrings = cyl(0.09, 0.4, segs=12, at=[(%.3f,4.5,%.3f),(%.3f,4.5,%.3f)]) | %s"
               % (HX - 1.3, HZ - 0.82, HX + 1.3, HZ - 0.82, MAT_FACE))

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "isis_colossus.sculta")
with open(path, "w", encoding="utf-8") as fh:
    fh.write("\n".join(out) + "\n")
print("wrote", path)
