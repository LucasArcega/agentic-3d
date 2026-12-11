# Generates horus_colossus.sculta (P7). Run: python horus_colossus_gen.py
# Global plan coordinates (Sculta, m, Z-up, front = -y). Terrace top z=3.8, body axis x=-24, y=6.
import json
import math, os, random
random.seed(11)

F = lambda v: "%.3f" % v
P2 = lambda l: "[" + ",".join("(%.3f,%.3f)" % p for p in l) + "]"
P3 = lambda l: "[" + ",".join("(%.3f,%.3f,%.3f)" % p for p in l) + "]"
T3 = lambda p: "(%.3f,%.3f,%.3f)" % p
MAT = '  | mat("sandstone", color=(0.80,0.59,0.32), roughness=0.86)'

CX, CY, ZT = -24.0, 6.0, 3.8

def superellipse(cx, cy, a, b, n=2.6, N=48, ripple=0.0, ripple_n=0):
    pts = []
    for i in range(N):
        t = 2 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        k = 1.0 - (ripple if ripple_n and (i % 2) else 0.0)
        x = math.copysign(abs(c) ** (2 / n), c) * a * k
        y = math.copysign(abs(s) ** (2 / n), s) * b * k
        pts.append((cx + x, cy + y))
    return pts

def loft(sections):
    return "loft([" + ",".join("(%.3f,%s)" % (z, P2(p)) for z, p in sections) + "])"

def circle(r, N=16):
    return [(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N)) for i in range(N)]

def sweep(r0, r1, path):
    return "sweep(%s, bezier(%s, segs=12), scale_end=%.3f)" % (P2(circle(r0)), P3(path), r1 / r0)

def ell(r3, at):
    return "sphere(1) | scale(%.3f,%.3f,%.3f) | move(%.3f,%.3f,%.3f)" % (r3 + at)

out = []
# Torso and arms come from the Blender body (tools/blender_figure.py, horus_body.body.json -> gerado/horus_body.glb);
# set False to get the old loft/sweep body back.
BLENDER_BODY = True
SKIP = {"torso", "arm_right", "arm_left", "bands", "collar", "lappets", "head", "back_pillar"} if BLENDER_BODY else set()
# Measured front of the Blender torso (gerado/horus_body.sections.json): chest pieces sit on it, not inside it.
SECTIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gerado", "horus_body.sections.json")
_SEC = json.load(open(SECTIONS))["rows"] if BLENDER_BODY and os.path.exists(SECTIONS) else None
def front(z, old):
    """Chest front y at height z (old = value used with the old loft body)."""
    if not _SEC:
        return old
    rows = sorted(_SEC)
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return a[3] + (b[3] - a[3]) * t
    return (rows[0] if z < rows[0][0] else rows[-1])[3]
def part(name, lines, comment):
    if name in SKIP:
        return
    out.append("# " + comment)
    out.append(name + " = " + lines[0])
    for l in lines[1:]:
        out.append("  | " + l)
    out.append(MAT)
    out.append("")

# ---------- P7.1 legs: two pillar legs (his left, +x, 1 m forward), back web, front reliefs ----------
RL = (-28.0, -24.5, 4.2, 9.0)   # right leg x0,x1,y0,y1
LL = (-23.5, -20.0, 3.2, 8.2)   # left leg
LEG_TOP = 11.5   # then cut 0.7 m above the tilted kilt hem so the legs stay hidden under the kilt
def boxc(x0, x1, y0, y1, z0, z1):
    return "box(%.3f,%.3f,%.3f, at=(%.3f,%.3f,%.3f))" % (x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
leg = [boxc(*RL, ZT - 0.1, LEG_TOP) + " | bevel(\"vertical\", 0.5, segs=2)",
       "add(" + boxc(*LL, ZT - 0.1, LEG_TOP) + " | bevel(\"vertical\", 0.5, segs=2))",
       "add(" + boxc(-27.5, -20.5, 5.1, 8.9, ZT - 0.1, LEG_TOP - 0.2) + ")"]
# relief figures (standing, striding) on each leg front, extruded 0.07 proud, rotated to face -y
fig = [(-.16, 0), (.2, 0), (.17, .9), (.21, 1.2), (.2, 1.55), (.1, 1.58), (.13, 1.72), (.08, 1.88), (-.08, 1.9),
       (-.14, 1.75), (-.1, 1.58), (-.2, 1.55), (-.19, 1.2), (-.17, .9)]
staff = [(.32, 0), (.4, 0), (.4, 1.75), (.32, 1.75)]
arm = [(.15, 1.4), (.36, 1.42), (.36, 1.3), (.15, 1.25)]
def relief(poly, x, y_front, z0, s=1.1, d=0.07):
    p = [(x + px * s, z0 + pz * s) for px, pz in poly]
    # extrude local z in [-y_front-? ] -> after rot(90,0,0) local z maps to world -y
    return "add(extrude2d(%s, %.3f, %.3f) | rot(90,0,0))" % (P2(p), -y_front - 0.04, -y_front + d)
for (x0, x1, y0, _), xs in ((RL, (-27.4, -25.6)), (LL, (-22.6, -20.6))):
    for x in xs:
        for poly in (fig, staff, arm):
            leg.append(relief(poly, x, y0, ZT + 0.6))
    # glyph column between the two figures
    gx = (xs[0] + xs[1]) / 2
    pts = [(gx, y0 - 0.03, ZT + 0.7 + 0.42 * i) for i in range(6)]
    leg.append("add(box(0.34,0.12,0.26, at=%s))" % P3(pts))
    leg.append("cut(box(0.05,0.08,2.8, at=[(%.3f,%.3f,%.3f),(%.3f,%.3f,%.3f)]))" %
               (gx - 0.3, y0, ZT + 1.9, gx + 0.3, y0, ZT + 1.9))
# glyph column on the outer side (-x) of the right leg
pts = [(RL[0] - 0.03, 5.6, ZT + 0.8 + 0.42 * i) for i in range(10)]
leg.append("add(box(0.12,0.34,0.26, at=%s))" % P3(pts))
# sand erosion: chipped lower corners
leg.append("cut(box(0.5,0.5,1.2, at=(%.3f,%.3f,%.3f)) | rot(0,0,0))" % (RL[0], RL[2], ZT + 0.4))
leg.append("cut(box(0.45,0.45,0.9, at=(%.3f,%.3f,%.3f)))" % (LL[1], LL[2], ZT + 0.3))
th = math.degrees(math.atan2(2.0, 9.8))   # kilt hem tilt: z 9.6 at x=-28.9 down to 7.6 at x=-19.1
leg.append("cut(box(30,30,10, at=(0,0,5)) | rot(0,%.3f,0) | move(%.3f,%.3f,%.3f))" % (th, CX, CY, 8.6 + 0.7))
part("legs", leg, "P7.1 legs: two pillar legs joined by a back web, gap between them; reliefs and glyph columns")

# ---------- P7.2 back pillar ----------
part("back_pillar", [boxc(-25.5, -22.5, 7.5, 9.45, ZT - 0.1, 33.6) + " | bevel(\"vertical\", 0.06)"],
     "P7.2 back pillar (assumed, plan section 10)")

# ---------- P7.3 kilt: 48 deep pleats (sweep keeps the dense profile), diagonal hem, apron ----------
def pleated(a, b, n=3.5, pleats=48, d=0.026):
    # 4 points per pleat: ridge, flank, groove, flank -> ~12 cm deep at the hem, ~9 cm at the waist
    prof = [0.0, 0.45, 1.0, 0.45]
    pts = []
    N = pleats * 4
    for i in range(N):
        t = 2 * math.pi * i / N
        c, s_ = math.cos(t), math.sin(t)
        k = 1.0 - d * prof[i % 4]
        pts.append((math.copysign(abs(c) ** (2 / n), c) * a * k, math.copysign(abs(s_) ** (2 / n), s_) * b * k))
    return pts
# loft resamples dense sections, so the pleated profile goes through sweep (profile x -> world y, so swap)
th = math.degrees(math.atan2(2.0, 9.8))
if BLENDER_BODY:
    # wrap kilt (both references): smooth body + raised pleats; in front they fan out from under the belt
    # towards the sides, at the back they run diagonally like the wrapped cloth
    KA, KB, KN, KZ0, KZ1, KS = 4.95, 3.45, 3.5, 7.0, 18.75, 0.72
    def ksurf(t, z, lift=0.0):
        k = 1.0 + (KS - 1.0) * (z - KZ0) / (KZ1 - KZ0)
        c, s_ = math.cos(t), math.sin(t)
        x = math.copysign(abs(c) ** (2 / KN), c) * KA * k
        y = math.copysign(abs(s_) ** (2 / KN), s_) * KB * k
        n = math.hypot(x, y) or 1.0
        return (CX + x * (1 + lift / n), CY + y * (1 + lift / n), z)
    def hem(x):
        return 8.6 - math.tan(math.radians(th)) * (x - CX)
    ribs = []
    ZT0 = 18.2
    for i in range(31):  # front fan
        u = -1.0 + 2.0 * i / 30
        pts = []
        for j in range(12):
            f = j / 11
            z = ZT0 - f * (ZT0 - 6.4)
            t = 1.5 * math.pi + u * (0.34 * math.pi + 0.36 * math.pi * f)
            pts.append(ksurf(t, z))
        pts = [q for q in pts if q[2] > hem(q[0]) + 0.35]
        if len(pts) >= 3:
            ribs.append(pts)
    for i in range(22):  # back, diagonal wrap
        t0 = 0.08 * math.pi + 0.68 * math.pi * i / 21
        pts = []
        for j in range(12):
            f = j / 11
            z = ZT0 - f * (ZT0 - 6.4)
            pts.append(ksurf(t0 + 0.24 * math.pi * f, z))
        pts = [q for q in pts if q[2] > hem(q[0]) + 0.35]
        if len(pts) >= 3:
            ribs.append(pts)
    kp = [(y, x) for x, y in superellipse(0, 0, KA, KB, n=KN, N=96)]
    ks = "sweep(%s, [(%.3f,%.3f,%.3f),(%.3f,%.3f,%.3f)], scale_end=%.3f)" % (P2(kp), CX, CY, KZ0, CX, CY, KZ1, KS)
    PLEATS = ribs  # separate parts below: overlapping, not fused (a union of crossing tubes breaks the CSG)
else:
    kp = [(y, x) for x, y in pleated(4.95, 3.45)]
    ks = "sweep(%s, [(%.3f,%.3f,7.0),(%.3f,%.3f,18.75)], scale_end=0.72)" % (P2(kp), CX, CY, CX, CY)
kilt = [ks,
        "cut(box(30,30,10, at=(0,0,-5)) | rot(0,%.3f,0) | move(%.3f,%.3f,%.3f))" % (th, CX, CY, 8.6),
        # diagonal crack across the pleats
        "cut(box(5.0,0.6,0.04, at=(0,0,0)) | rot(0,-28,0) | move(%.3f,%.3f,%.3f))" % (CX + 1.4, 2.9, 14.2)]
part("kilt", kilt, "P7.3 shendyt kilt: 48 deep pleats (~12 cm at the hem), diagonal hem, one diagonal crack")
if BLENDER_BODY:
    for i, r in enumerate(PLEATS):
        part("pleat_%02d" % i, ["tube(%s, r=0.1)" % P3(r)], "kilt pleat (fan in front, diagonal wrap at the back)")

# apron hanging in front between the legs (trapezoid, vertical grooves)
ap = [(18.6, [(CX - 0.6, 3.45), (CX + 0.6, 3.45), (CX + 0.6, 3.85), (CX - 0.6, 3.85)]),
      (12.0, [(CX - 0.95, 2.62), (CX + 0.95, 2.62), (CX + 0.95, 3.02), (CX - 0.95, 3.02)]),
      (6.8, [(CX - 1.2, 2.52), (CX + 1.2, 2.52), (CX + 1.2, 2.92), (CX - 1.2, 2.92)])]
gro = [(CX + dx, 2.52, 9.0) for dx in (-0.8, -0.4, 0.0, 0.4, 0.8)]
part("apron", [loft(ap), "cut(box(0.06,0.1,4.2, at=%s))" % P3(gro),
               "cut(box(2.6,0.1,0.06, at=[(%.3f,2.52,7.4),(%.3f,2.52,7.7)]))" % (CX, CX)],
     "P7.3 front apron hanging between the legs")

# ---------- P7.4 belt ----------
belt = [loft([(18.35, superellipse(CX, CY, 3.72, 2.55, n=3.5, N=48)),
              (19.15, superellipse(CX, CY, 3.68, 2.51, n=3.5, N=48))]),
        "add(cyl(0.47, 0.24, axis=y, at=(%.3f,%.3f,18.75)))" % (CX, CY - 2.55 - 0.04),
        "cut(cyl(0.3, 0.1, axis=y, at=(%.3f,%.3f,18.75)))" % (CX, CY - 2.55 - 0.16)]
if BLENDER_BODY:  # winged sun disc on the buckle (360 board, belt detail)
    bw = [(0.5, 0.05), (0.8, 0.2), (1.25, 0.26), (1.75, 0.18), (1.7, 0.02), (1.25, -0.08), (0.8, -0.14), (0.5, -0.22)]
    YB = CY - 2.55 - 0.1
    for sg in (1, -1):
        wpts = [(CX + sg * x, 18.75 + z) for x, z in (bw if sg > 0 else list(reversed(bw)))]
        belt.append("add(extrude2d(%s, %.3f, %.3f) | rot(90,0,0))" % (P2(wpts), -(YB + 0.3), -YB))
part("belt", belt, "P7.4 belt with round buckle medallion (winged disc in the 360 version)")

# ---------- P7.5 torso: broad shoulders, narrow waist ----------
ts = []
for z, a, b, yc in ((18.2, 3.4, 2.2, 6.0), (20.0, 3.45, 2.25, 6.0), (21.5, 3.9, 2.35, 6.0), (23.0, 4.7, 2.5, 6.0),
                    (24.5, 5.4, 2.6, 6.0), (25.8, 5.7, 2.5, 6.05), (26.8, 5.3, 2.25, 6.1), (27.5, 3.8, 1.9, 6.15),
                    (28.0, 1.8, 1.5, 6.2)):
    ts.append((z, superellipse(CX, yc, a, b, n=2.5, N=48)))
torso = [loft(ts),
         "add(%s)" % ell((2.3, 0.7, 1.3), (CX - 2.2, 3.95, 24.4)),
         "add(%s)" % ell((2.3, 0.7, 1.3), (CX + 2.2, 3.95, 24.4)),
         "add(%s)" % ell((1.7, 1.5, 1.7), (CX - 5.6, 6.0, 26.0)),
         "add(%s)" % ell((1.7, 1.5, 1.7), (CX + 5.6, 6.0, 26.0)),
]
for z in (20.4, 21.5, 22.6):
    for dx in (-0.8, 0.8):
        torso.append("add(%s)" % ell((0.7, 0.28, 0.5), (CX + dx, 3.85, z)))
torso.append("cut(sphere(0.24, at=(%.3f,%.3f,19.6)))" % (CX, 3.72))
# exfoliation plates on his right pectoral and abdomen (shallow cuts)
torso.append("cut(%s)" % ell((0.7, 0.1, 0.5), (CX - 2.8, 3.27, 24.6)))
torso.append("cut(%s)" % ell((0.45, 0.1, 0.35), (CX - 1.9, 3.3, 23.6)))
torso.append("cut(%s)" % ell((0.45, 0.14, 0.32), (CX + 1.5, 3.62, 21.2)))
part("torso", torso, "P7.5 torso: superellipse loft + pectorals, deltoids, 6 abdominal pads, navel, flaked spots")

# ---------- P7.6 hanging right arm (his right = -x) ----------
sh = (-30.0, 6.0, 26.0); el = (-30.45, 6.15, 19.7); wr = (-30.6, 5.85, 11.9)
R_UP = (1.3, 0.95); R_FO = (1.05, 0.68)
arm_r = [sweep(R_UP[0], R_UP[1], [sh, (-30.25, 6.1, 22.9), el]),
         "add(%s)" % ell((0.9, 0.95, 1.6), (-30.25, 5.45, 23.2)),
         "add(sphere(0.97, at=%s))" % T3(el),
         "add(%s)" % sweep(R_FO[0], R_FO[1], [el, (-30.55, 6.0, 16.0), wr]),
         "add(%s)" % ell((0.95, 0.95, 1.5), (-30.5, 5.9, 18.0)),
         "add(%s)" % ell((0.7, 0.95, 1.45), (-30.6, 5.85, 10.85)),
         "add(sphere(0.32, at=%s))" % P3([(-30.6, 4.95, z) for z in (10.1, 10.6, 11.1, 11.6)]),
         "add(tube(%s, r=0.26))" % P3([(-30.05, 5.05, 12.1), (-29.95, 4.95, 11.3), (-30.1, 5.0, 10.7)]),
         # missing block on the outer forearm
         "cut(box(0.7,0.8,1.1, at=(-31.45,5.6,16.8)))"]
part("arm_right", arm_r, "P7.6 hanging right arm with closed fist; fingertips z~9.4; missing block on forearm")

# ---------- P7.7 raised left arm (his left = +x) ----------
sh2 = (-18.2, 6.0, 26.0); el2 = (-15.2, 5.6, 20.7); wr2 = (-14.1, 5.3, 27.0)
hx, hz = wr2[0] + 0.15, 28.0
fingers = []
for i, dx in enumerate((-0.6, -0.2, 0.2, 0.6)):
    L = (1.25, 1.5, 1.45, 1.15)[i]
    ang = math.radians((-8, 4, 14, 26)[i])
    b = (hx + dx, 5.2, hz + 0.65)
    m = (b[0] + 0.55 * L * math.sin(ang), 5.12, b[2] + 0.55 * L * math.cos(ang))
    t = (b[0] + L * math.sin(ang), 4.92, b[2] + 0.97 * L * math.cos(ang))
    fingers.append("add(tube(%s, r=0.22))" % P3([b, m, t]))
    fingers.append("add(sphere(0.22, at=%s))" % T3(t))
arm_l = [sweep(R_UP[0], R_UP[1], [sh2, (-16.6, 5.85, 23.2), el2]),
         "add(%s)" % ell((0.95, 0.9, 1.3), (-16.75, 5.45, 23.45)),
         "add(sphere(0.97, at=%s))" % T3(el2),
         "add(%s)" % sweep(1.1, 0.75, [el2, (-14.6, 5.45, 23.9), wr2]),
         "add(%s)" % ell((0.95, 0.95, 1.7), (-14.9, 5.5, 22.7)),
         "add(%s)" % ell((0.95, 0.34, 1.0), (hx, 5.2, hz)),
         "add(tube(%s, r=0.27))" % P3([(hx - 0.75, 5.15, 27.7), (hx - 1.3, 5.0, 28.2), (hx - 1.55, 4.9, 28.75)])] + fingers
arm_l.append("cut(box(0.03,2.4,1.8, at=(0,0,0)) | rot(0,-35,0) | move(-14.75,5.0,23.6))")
part("arm_left", arm_l, "P7.7 raised left arm, elbow ~90 deg, open hand palm forward, fanned curved fingers; diagonal crack on forearm")

# ---------- P7.8 armbands + P7.9 bracelets ----------
def along(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
def band(a, b, t0, t1, rr, extra):
    r = rr[0] + (rr[1] - rr[0]) * (t0 + t1) / 2 + extra
    return "tube(%s, r=%.3f)" % (P3([along(a, b, t0), along(a, b, t1)]), r)
jew = []
for (a, b) in ((sh, el), (sh2, el2)):
    Lu = math.dist(a, b)
    jew.append(("add(%s)" if jew else "%s") % band(a, b, 0.30, 0.30 + 0.7 / Lu, R_UP, 0.12))
    jew.append("add(%s)" % band(a, b, 0.29, 0.29 + 0.12 / Lu, R_UP, 0.17))
    jew.append("add(%s)" % band(a, b, 0.29 + 0.6 / Lu, 0.29 + 0.72 / Lu, R_UP, 0.17))
for (a, b, rr) in ((el, wr, R_FO), (el2, wr2, (1.1, 0.75))):
    Lf = math.dist(a, b)
    jew.append("add(%s)" % band(a, b, 1 - 0.9 / Lf, 1 - 0.3 / Lf, rr, 0.07))
    for k in range(3):
        t = 1 - (0.85 - 0.2 * k) / Lf
        jew.append("add(%s)" % band(a, b, t, t + 0.1 / Lf, rr, 0.12))
part("bands", jew, "P7.8 armbands (rimmed) and P7.9 bracelets (3 rings each)")

# ---------- P7.11 broad collar (striped crescent, revolve) ----------
prof = []
rin, rout = 1.3, 3.1
zin, zout = 0.75, -1.35
NS = 6
top = []
for i in range(NS * 2 + 1):
    t = i / (NS * 2)
    r = rin + (rout - rin) * t
    z = zin + (zout - zin) * t + (0.1 if i % 2 else 0.0)
    top.append((r, z))
bot = [(r, z - 0.2) for r, z in reversed(top)]
prof = top + bot
SY = max(1.0, (6.0 - (front(26.0, 3.0) - 0.15)) / rout)   # stretch forward until the collar lies on the chest
part("collar", ["revolve(%s, segs=48) | scale(1.4,%.3f,1.0) | move(%.3f,%.3f,27.05)" % (P2(prof), SY, CX, 6.0)],
     "P7.11 broad collar: sloped ring with 6 raised stripes, elliptic to fit the shoulders")

# ---------- P7.10 winged ankh pectoral ----------
ankh = [(-0.12, 0), (0.12, 0), (0.12, 0.95), (0.6, 0.95), (0.6, 1.2), (0.16, 1.2)]
loop = [(0.16 + 0.0, 1.2)]
# loop outline: ellipse above crossbar
lo = [(0.36 * math.sin(a), 1.2 + 0.5 - 0.5 * math.cos(a)) for a in [math.pi * k / 10 for k in range(1, 20)]]
outer = [(-0.12, 0), (0.12, 0), (0.12, 0.95), (0.6, 0.95), (0.6, 1.2), (0.2, 1.2)] + \
        [(0.42 * math.sin(a), 1.2 + 0.5 - 0.5 * math.cos(a) * 1.0 + 0.0) for a in [math.pi * (k / 10) for k in range(2, 19)]] + \
        [(-0.2, 1.2), (-0.6, 1.2), (-0.6, 0.95), (-0.12, 0.95)]
hole = [(0.2 * math.sin(a), 1.68 - 0.3 * math.cos(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]
hole = list(reversed(hole))
az0 = 22.7
def tr(poly, s=1.0, dx=0.0, dz=0.0):
    return [(CX + dx + x * s, dz + z * s) for x, z in poly]
outer_g = tr(outer, 1.0, 0, az0)
hole_g = tr(hole, 1.0, 0, az0)
wing = [(0.15, 0.0), (0.55, 0.18), (1.0, 0.22), (1.5, 0.12), (1.45, -0.05), (1.0, -0.12), (0.5, -0.2), (0.15, -0.3)]
wz = az0 + 2.0
wr_ = [(CX + x, wz + z) for x, z in wing]
wl_ = [(CX - x, wz + z) for x, z in reversed(wing)]
YF = min(3.2, front(23.7, 3.3) - 0.08)
pect = ["extrude2d(%s, %.3f, %.3f, holes=[%s]) | rot(90,0,0)" % (P2(outer_g), -(YF + 0.5), -YF, P2(hole_g)),
        "add(extrude2d(%s, %.3f, %.3f) | rot(90,0,0))" % (P2(wr_), -(YF + 0.4), -YF + 0.02),
        "add(extrude2d(%s, %.3f, %.3f) | rot(90,0,0))" % (P2(wl_), -(YF + 0.4), -YF + 0.02)]
part("pectoral", pect, "P7.10 winged ankh pectoral (ankh 2.2 tall, wingspan 3.0) under the collar")

# ---------- P7.12 falcon head (enlarged ~12%) ----------
head = ["cyl(1.45, 2.6, at=(%.3f,%.3f,27.6))" % (CX, 5.9),
        "add(%s)" % ell((1.95, 2.1, 2.35), (CX, 5.5, 30.4)),
        "add(%s)" % ell((1.55, 1.5, 1.45), (CX, 4.7, 29.3)),
        # cere + strong hooked beak + lower mandible
        "add(%s)" % ell((0.62, 0.75, 0.48), (CX, 3.6, 30.7)),
        "add(%s)" % sweep(0.7, 0.08, [(CX, 4.0, 30.55), (CX, 2.75, 30.45), (CX, 2.56, 29.25)]),
        "add(%s)" % ell((0.5, 0.6, 0.3), (CX, 3.35, 29.75)),
        # brow ridges over the eyes
        "add(%s)" % ell((0.65, 0.35, 0.22), (CX - 1.2, 4.1, 31.5)),
        "add(%s)" % ell((0.65, 0.35, 0.22), (CX + 1.2, 4.1, 31.5)),
        # large eyes and eye rims turned 30 deg outward
        "add(sphere(0.48, at=[(%.3f,4.05,31.0),(%.3f,4.05,31.0)]))" % (CX - 1.3, CX + 1.3),
        "add(torus(0.55,0.1) | rot(90,0,0) | rot(0,0,-30) | move(%.3f,3.98,31.0))" % (CX - 1.3),
        "add(torus(0.55,0.1) | rot(90,0,0) | rot(0,0,30) | move(%.3f,3.98,31.0))" % (CX + 1.3),
        # falcon "tear" marks under the eyes
        "add(tube(%s, r=0.13))" % P3([(CX - 1.25, 4.0, 30.45), (CX - 1.35, 4.0, 29.9), (CX - 1.25, 3.85, 29.4)]),
        "add(tube(%s, r=0.13))" % P3([(CX + 1.25, 4.0, 30.45), (CX + 1.35, 4.0, 29.9), (CX + 1.25, 3.85, 29.4)]),
        # human ears in front of the headcloth edge
        "add(%s)" % ell((0.32, 0.35, 0.65), (CX - 1.9, 5.0, 30.4)),
        "add(%s)" % ell((0.32, 0.35, 0.65), (CX + 1.9, 5.0, 30.4))]
part("head", head, "P7.12 falcon head: round skull, cheeks, cere, hooked beak, big eyes with rims and tear marks, human ears, no cheek feathers (invisible at 85 m)")

# ---------- P7.13 divine beard ----------
BY = min(3.3, front(26.0, 3.65) - 0.35)
beard = ["cone(0.42, 0.5, 3.5, at=(%.3f,%.3f,26.85))" % (CX, BY),
         "add(cyl(0.52, 0.14, at=%s))" % P3([(CX, BY, 25.35 + 0.46 * i) for i in range(7)])]
part("beard", beard, "P7.13 divine beard with 7 rings")

# ---------- P7.14 nemes / tripartite wig ----------
if BLENDER_BODY:
    # 360 board: the wig falls down the back to the shoulder blades as a finely pleated panel
    # (ripple = vertical strands); the back of the body is at y ~7.5-8 there
    RW = dict(N=60)
    hood = [(24.2, superellipse(CX, 7.15, 2.3, 0.95, n=3.2, **RW)),
            (25.5, superellipse(CX, 7.0, 2.6, 1.25, n=3.4, **RW)),
            (27.0, superellipse(CX, 6.6, 2.9, 1.7, n=3.4, **RW)),
            (29.0, superellipse(CX, 6.3, 2.45, 1.75, n=3.0, **RW)),
            (31.0, superellipse(CX, 6.0, 2.15, 1.7, n=2.6, **RW)),
            (32.6, superellipse(CX, 5.8, 2.05, 1.6, n=2.4, **RW))]
else:
    hood = [(27.0, superellipse(CX, 6.5, 3.3, 1.8, n=3.5, N=40)),
            (29.0, superellipse(CX, 6.5, 2.7, 1.5, n=3.0, N=40)),
            (31.0, superellipse(CX, 6.5, 2.2, 1.35, n=2.6, N=40)),
            (32.6, superellipse(CX, 6.2, 2.05, 1.5, n=2.4, N=40))]
wig = [loft(hood)]
if BLENDER_BODY:
    # strands over the back panel: loft resamples dense sections, so the ripple is lost -> real tubes
    LV = [(24.2, 7.15, 2.3, 0.95, 3.2), (25.5, 7.0, 2.6, 1.25, 3.4), (27.0, 6.6, 2.9, 1.7, 3.4),
          (29.0, 6.3, 2.45, 1.75, 3.0), (31.0, 6.0, 2.15, 1.7, 2.6), (32.4, 5.8, 2.05, 1.6, 2.4)]
    for i in range(17):
        u = -0.92 + 1.84 * i / 16
        pts = []
        for z, cy, a, b, n in LV:
            x = u * a
            y = cy + b * max(0.0, 1 - abs(x / a) ** n) ** (1 / n)
            pts.append((CX + x, y - 0.04, z))
        wig.append("add(tube(%s, r=0.13))" % P3(pts))
part("wig", wig, "P7.14 headcloth hood behind the head, strands down the back to the shoulder blades")
LY1 = min(3.85, front(26.3, 3.65) + 0.2)   # back face just inside the chest surface
LY0 = LY1 - 0.85
lap = []
for s_ in (-1, 1):
    x = CX + s_ * 2.1
    lap.append(("add(" if lap else "") + boxc(x - 0.6, x + 0.6, LY0, LY1, 24.6, 29.0) + " | bevel(\"vertical\", 0.3, segs=2)" + (")" if lap else ""))
grooves = [(CX + s_ * 2.1, LY0, 24.85 + 0.3 * i) for s_ in (-1, 1) for i in range(14)]
lap.append("cut(box(1.4,0.1,0.08, at=%s))" % P3(grooves))
part("lappets", lap, "P7.14 wig lappets in front of the shoulders and collar, horizontally striped")

# ---------- P7.15 red crown, P7.16 khabet spiral, P7.17 white crown, P7.18 uraeus ----------
CY2 = 5.6
rprof = [(0.0, 32.2), (2.36, 32.2), (2.52, 35.45), (2.46, 35.68), (2.3, 35.8), (1.9, 35.86), (0.0, 35.86)]
red = ["revolve(%s, segs=48) | move(%.3f,%.3f,0)" % (P2(rprof), CX, CY2),
       "add(cyl(2.62, 0.4, at=(%.3f,%.3f,32.45)))" % (CX, CY2)]
part("crown_red", red, "P7.15 red crown: smooth slightly flared cylinder, rounded lip, rim band")
wprof = [(0.0, 35.5), (1.75, 35.5), (1.8, 36.2), (1.72, 37.0), (1.5, 37.7), (1.12, 38.35), (0.72, 38.8), (0.45, 39.05), (0.0, 39.1)]
part("crown_white", ["revolve(%s, segs=48) | move(%.3f,%.3f,0)" % (P2(wprof), CX, CY2),
                     "add(sphere(0.72, at=(%.3f,%.3f,39.05)))" % (CX, CY2)],
     "P7.17 white crown: smooth elongated bulb with knob on top (top z~39.8)")
sp = [(CX + 1.6, 4.0, 35.4), (CX + 1.9, 4.1, 36.5), (CX + 2.1, 4.2, 37.6)]
c0 = (CX + 2.1 + 0.6, 38.2)
for k in range(1, 15):
    a = math.pi - k * (1.6 * math.pi / 14)
    r = 0.6 - 0.3 * k / 14
    sp.append((c0[0] + r * math.cos(a), 4.2, c0[1] + r * math.sin(a) - 0.05 * (1 - k / 14)))
part("khabet", ["tube(%s, r=0.25)" % P3(sp)], "P7.16 khabet: rod (0.5 thick) rising from the red crown ending in a curl")
ur = ["tube(%s, r=0.14)" % P3([(CX, 3.08, 32.3), (CX, 2.92, 32.8), (CX, 2.88, 33.3)]),
      "add(%s)" % ell((0.36, 0.12, 0.48), (CX, 2.85, 33.45)),
      "add(sphere(0.15, at=(%.3f,2.72,33.95)))" % CX]
ur.append("cut(box(0.05,0.1,0.05, at=%s))" % P3([(CX + dx, 2.73, 33.25 + dz) for dx in (-0.15, 0.0, 0.15) for dz in (0.0, 0.25, 0.5)]))
part("uraeus", ur, "P7.18 uraeus cobra with raised hood and scale notches on the crown front")

hdr = ["# horus_colossus (P7): falcon-headed standing colossus, raised left arm, kilt, double crown.",
       "# GENERATED by horus_colossus_gen.py; edit the generator, not this file.",
       "# Global plan coordinates (Sculta, m, Z-up, front = -y): body axis x=-24, y=6, terrace top z=3.8, top z~39.8.",
       ""]
src = "\n".join(hdr + out)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "horus_colossus.sculta"), "w", encoding="utf-8", newline="\n").write(src)
print("ok", len(src))
