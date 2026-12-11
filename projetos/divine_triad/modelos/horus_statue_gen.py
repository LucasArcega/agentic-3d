# Generates horus_statue.sculta: the accessories of the standalone Horus statue of the 360 model sheet
# (first matched to the old single sheet, now deleted; references are the 4K views in 360/horus/). Run: python horus_statue_gen.py
# Body: horus_statue_body.body.json (MPFB, tools/blender_figure.py); falcon head: horus_statue_head.sculpt.json
# (tools/blender_sculpt.py); pedestal: horus_statue_pedestal_gen.py.
# Coordinates: Sculta, m, Z-up, front = -y, origin = centre of the pedestal bottom; feet on z = 1.85.
# Sizes come from the sheet views cut by tools/sheet_views.py (40 px = 1 m): see the table in horus_statue.plano.md.
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = lambda l: "[" + ",".join("(%.3f,%.3f)" % p for p in l) + "]"
P3 = lambda l: "[" + ",".join("(%.3f,%.3f,%.3f)" % p for p in l) + "]"
T3 = lambda p: "(%.3f,%.3f,%.3f)" % p
MAT = '  | mat("sandstone", color=(0.80,0.59,0.32), roughness=0.86)'

# measured torso of the MPFB body: rows [z, xmin, xmax, ymin, ymax] (front = ymin)
SEC = json.load(open(os.path.join(HERE, "..", "gerado", "horus_statue_body.sections.json")))["rows"]


def torso(z):
    """Interpolated torso section at height z -> (xmin, xmax, ymin, ymax)."""
    rows = sorted(SEC)
    if z <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return [a[k] + (b[k] - a[k]) * t for k in range(1, 5)]
    return rows[-1][1:]


def se(cx, cy, a, b, n=2.6, N=48):
    """Superellipse section, centre (cx, cy), half axes a (x) and b (y)."""
    pts = []
    for i in range(N):
        t = 2 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        pts.append((cx + math.copysign(abs(c) ** (2 / n), c) * a, cy + math.copysign(abs(s) ** (2 / n), s) * b))
    return pts


def loft(sections):
    return "loft([" + ",".join("(%.3f,%s)" % (z, P2(p)) for z, p in sections) + "])"


def ell(r3, at):
    return "sphere(1) | scale(%.3f,%.3f,%.3f) | move(%.3f,%.3f,%.3f)" % (tuple(r3) + tuple(at))


out = []


def part(name, lines, comment):
    out.append("# " + comment)
    out.append(name + " = " + lines[0])
    for l in lines[1:]:
        out.append("  | " + l)
    out.append(MAT)
    out.append("")


# ---------- double crown (pschent) ----------
# Measured on the four sheet views (silhouette runs per height, 40 px/m; front/back give x, the profiles give y):
#   band   z 13.1-13.6, x +-0.82, y -0.42..1.18, tilted (front lower)
#   bulb   z 14.0: x -0.72..0.85, y -0.40..1.15 | 14.4: x -0.55..0.80, y -0.35..1.00 | 14.8: y 0.0..0.8
#          15.2: x 0.10..0.50, y 0.42..0.90 (neck) | ball on top at (0.25, 0.68), top z 15.8: the bulb leans to his
#          left and back and tapers into the ball
#   leaf   a second petal on the bulb's left front (x ~0.68): y -0.28..0.0 at z 14.4, 0.03..0.38 at 15.2, ending
#          in a curl that rolls forward (y -0.3..0.3, top z ~15.7)
# Stage-2 history: r15 = cylinder + cone + rod behind (inner line F1 0.19); s2_3 = smooth bulb, blade read from the
# front view only (0.29).
RC = (0.0, 0.38)
TILT = ["move(0,%.3f,-13.35)" % -RC[1], "rot(8,0,0)", "move(0,%.3f,13.35)" % RC[1]]
part("crown_red", [loft([(13.05, se(*RC, 0.80, 0.78, n=2.2)), (13.62, se(*RC, 0.83, 0.81, n=2.2))]),
                   "add(%s)" % loft([(13.05, se(*RC, 0.85, 0.83, n=2.2)), (13.2, se(*RC, 0.85, 0.83, n=2.2))]),
                   "add(%s)" % loft([(13.5, se(*RC, 0.86, 0.84, n=2.2)), (13.62, se(*RC, 0.86, 0.84, n=2.2))])] + TILT,
     "red crown: thin flared band with a lip at its bottom and top, tilted back")
BULB = [(13.45, 0.03, 0.39, 0.78, 0.76), (13.7, 0.05, 0.40, 0.80, 0.80), (14.0, 0.07, 0.40, 0.78, 0.78),
        (14.4, 0.12, 0.42, 0.67, 0.62), (14.8, 0.18, 0.48, 0.45, 0.42), (15.1, 0.23, 0.60, 0.26, 0.27),
        (15.35, 0.25, 0.66, 0.18, 0.20)]  # (z, centre x, y, half x, half y)
part("crown_white", [loft([(z, se(cx, cy, ax, ay, n=2.0, N=48)) for z, cx, cy, ax, ay in BULB]),
                     "add(sphere(0.26, at=(0.250,0.680,15.52)))"],
     "white crown: teardrop bulb leaning to his left and back, tapering into the ball (top z ~15.8)")
LEAF = [(13.6, 0.62, -0.10, 0.14, 0.32), (14.4, 0.66, -0.12, 0.12, 0.22), (14.8, 0.66, 0.02, 0.11, 0.20),
        (15.2, 0.68, 0.20, 0.10, 0.17), (15.4, 0.69, 0.22, 0.10, 0.14)]
c0 = (0.69, 0.02, 15.42)
curl = [(c0[0], c0[1] + (0.20 - 0.09 * k / 12) * math.cos(a), c0[2] + (0.20 - 0.09 * k / 12) * math.sin(a))
        for k, a in [(k, 1.4 * math.pi * k / 12) for k in range(13)]]
part("khabet", [loft([(z, se(x, y, ax, ay, n=2.4, N=24)) for z, x, y, ax, ay in LEAF]),
                "add(tube(%s, r=0.11))" % P3(curl)],
     "khabet: petal on the bulb's left front ending in a curl that rolls forward")
part("uraeus", ["tube(%s, r=0.06)" % P3([(0.0, -0.47, 13.25), (0.0, -0.53, 13.45), (0.0, -0.52, 13.65)]),
                "add(%s)" % ell((0.11, 0.05, 0.15), (0.0, -0.55, 13.7))],
     "uraeus cobra on the crown front")

# ---------- nemes / tripartite wig ----------
# One hood hugging the head from under the crown band down to the chest and shoulder blades, with a face opening
# that is wide at the eyes and narrows to the neck, so the front lappets are the hood itself (sheet: ~1.45 m wide
# under the crown, ~2 m over the chest; in profile its front edge runs from behind the eye down to the chest).
# Stage-2 history: r15 = flat back slab + two thin strips (lines F1 0.27); s2_1 = wide bell with a narrow straight
# channel, which hid the head (0.20).
HN = 2.4
HOOD = [(10.6, 0.0, 0.05, 0.95, 1.02), (11.4, 0.0, 0.08, 0.95, 1.0), (12.3, 0.0, 0.2, 0.84, 0.86),
        (13.2, 0.0, 0.32, 0.74, 0.72)]
FACE = [(10.5, 0.30), (11.6, 0.36), (12.4, 0.62), (13.3, 0.66)]  # (z, half width of the face opening)


def face_half(z):
    for (z0, w0), (z1, w1) in zip(FACE, FACE[1:]):
        if z <= z1:
            return w0 + (w1 - w0) * max(0.0, (z - z0) / (z1 - z0))
    return FACE[-1][1]


wig = [loft([(z, se(cx, cy, a, b, n=HN, N=64)) for z, cx, cy, a, b in HOOD]),
       "cut(%s)" % loft([(z, [(-w, -2.0), (w, -2.0), (w, 0.0), (-w, 0.0)]) for z, w in FACE])]
part("wig", wig, "nemes hood: hugs the head, face opening wide at the eyes and narrow at the neck")
# strands: vertical ribs around the hood, stopping where they would enter the face opening (separate part: ribs
# that only touch the hood need no union)
strands = []
for i in range(48):
    t = 2 * math.pi * (i + 0.5) / 48
    c, s_ = math.cos(t), math.sin(t)
    pts = []
    for k in range(14):
        f = k / 13
        z = HOOD[0][0] + f * (HOOD[-1][0] - HOOD[0][0])
        for h0, h1 in zip(HOOD, HOOD[1:]):
            if z <= h1[0] + 1e-6:
                u = (z - h0[0]) / (h1[0] - h0[0])
                _, cx, cy, a, b = [h0[j] + (h1[j] - h0[j]) * u for j in range(5)]
                break
        x = cx + math.copysign(abs(c) ** (2 / HN), c) * (a - 0.01)
        y = cy + math.copysign(abs(s_) ** (2 / HN), s_) * (b - 0.01)
        if abs(x) < face_half(z) + 0.06 and y < 0.06:
            break
        pts.append((x, y, z))
    if len(pts) >= 2:
        strands.append(("add(" if strands else "") + "tube(%s, r=0.04)" % P3(pts) + (")" if strands else ""))
part("wig_strands", strands, "wig strands: raised vertical ribs on the hood")

# ---------- broad collar on the shoulders and chest ----------
# shell over the measured torso (7-10 cm proud), lower edge in a shallow V (sheet: z ~10.6 at the sternum, ~11.0 at
# the shoulders), raised stripes as thin rings
def collar_sec(z, off, n=2.2):
    x0, x1, yf, yb = torso(z)
    return se((x0 + x1) / 2, (yf + yb) / 2, (x1 - x0) / 2 + off, (yb - yf) / 2 + off, n=n, N=64)
col = [loft([(z, collar_sec(z, 0.07)) for z in (10.3, 10.65, 11.0, 11.3)])]
for k in range(4):  # stripes
    z = 10.72 + 0.14 * k
    col.append("add(%s)" % loft([(z, collar_sec(z, 0.1)), (z + 0.05, collar_sec(z + 0.05, 0.1))]))
for sg in (-1, 1):  # V lower edge: cut below z = 10.6 + 0.36|x| on each side
    col.append("cut(box(6,6,6, at=(0,0,-3)) | rot(0,%.2f,0) | move(0,0,10.6))" % (-sg * 20))
part("collar", col, "broad collar: shell over the chest and shoulders, V lower edge, raised stripes")
# ankh pendant on the chest (sheet: x ~0.2, z 9.8-10.8)
AX, AZ = 0.12, 9.75
ankh = [(-0.05, 0), (0.05, 0), (0.05, 0.55), (0.22, 0.55), (0.22, 0.65), (0.07, 0.65)] + \
       [(0.17 * math.sin(a), 0.65 + 0.2 - 0.2 * math.cos(a)) for a in [math.pi * k / 10 for k in range(2, 19)]] + \
       [(-0.07, 0.65), (-0.22, 0.65), (-0.22, 0.55), (-0.05, 0.55)]
hole = list(reversed([(0.08 * math.sin(a), 0.86 - 0.12 * math.cos(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]))
YA = torso(10.2)[2] + 0.04
part("ankh", ["extrude2d(%s, %.3f, %.3f, holes=[%s]) | rot(90,0,0)" % (
    P2([(AX + x, AZ + z) for x, z in ankh]), -(YA + 0.06), -YA + 0.12, P2([(AX + x, AZ + z) for x, z in hole])),
    "add(tube(%s, r=0.025))" % P3([(AX, YA - 0.04, AZ + 1.07), (AX - 0.15, YA - 0.02, AZ + 1.2)])],
     "ankh pendant hanging from the collar")

# ---------- belt with round buckle ----------
x0, x1, yf, yb = torso(8.6)
BC = ((x0 + x1) / 2, (yf + yb) / 2)
BA, BB = (x1 - x0) / 2 + 0.1, (yb - yf) / 2 + 0.1
part("belt", [loft([(8.42, se(*BC, BA, BB, n=2.8)), (8.82, se(*BC, BA - 0.02, BB - 0.02, n=2.8))]),
              "add(cyl(0.22, 0.12, axis=y, at=(%.3f,%.3f,8.62)))" % (BC[0], BC[1] - BB - 0.03),
              "cut(cyl(0.13, 0.06, axis=y, at=(%.3f,%.3f,8.62)))" % (BC[0], BC[1] - BB - 0.09)],
     "belt with round buckle medallion")

# ---------- shendyt: wrap kilt, short in front, long at the back ----------
# sheet: hem from the front (y ~-0.4, z ~5.5) down to the ankles (z ~2.2) behind the legs; ~2.65 m wide below the hips
KS = [(8.5, BC[0], BC[1] + 0.02, BA - 0.02, BB - 0.02),
      (7.6, 0.06, 0.06, 1.36, 1.0),
      (6.4, 0.0, 0.08, 1.33, 0.98),
      (4.6, -0.06, 0.33, 1.285, 0.94),
      (1.9, -0.08, 0.5, 1.27, 0.82)]
kilt = [loft([(z, se(cx, cy, a, b, n=2.6, N=64)) for z, cx, cy, a, b in KS])]
# slanted hem plane, from the front edge in profile (sheet: y -0.9 at z 6.3, falling 3.4 m per metre) down to the
# ankles (z 1.9) at y ~0.4, so the whole back half reaches the base (back view)
HY, HZ, HS = -0.9, 6.3, 3.4
ang = math.degrees(math.atan(HS))
kilt.append("cut(box(8,8,8, at=(0,0,-4)) | rot(%.3f,0,0) | move(0,%.3f,%.3f))" % (-ang, HY, HZ))
# front opening: the shins show between the side flaps (sheet front: hem in a shallow inverted V, ~z 6.4 at the
# apron, ~5.6 at x +-1.0; the flaps beside the shins and the back panel fall to the ankles)
OX0, OX1, OY = -0.98, 1.08, 0.05
def vline(x):
    return 6.4 - 0.8 * abs(x - (OX0 + OX1) / 2)
def opened(x, y, z):
    return OX0 < x < OX1 and y < OY and z < vline(x)
kilt.append("cut(extrude2d(%s, %.3f, 3.0) | rot(90,0,0))" % (
    P2([(OX0, 1.0), (OX1, 1.0), (OX1, vline(OX1)), ((OX0 + OX1) / 2, 6.4), (OX0, vline(OX0))]), -OY))
# Stage-2 history: two diagonal wrap layers cut by a tilted plane were tried (s2_5, s2_6: inner line F1 0.34 -> 0.28,
# edges 10-13 px off, a plane does not follow the curved cloth edge); the wrap edges come from the projected relief.
# pleats: raised ribs fanning from the belt; in front they radiate to the sides, at the back they run diagonally
for i in range(44):
    t = 2 * math.pi * i / 44
    pts = []
    for j, (z, cx, cy, a, b) in enumerate(KS):
        tt = t + (0.25 * j / 4 if math.sin(t) > 0 else 0.0)  # back: diagonal wrap
        c, s = math.cos(tt), math.sin(tt)
        x = cx + math.copysign(abs(c) ** (2 / 2.6), c) * a
        y = cy + math.copysign(abs(s) ** (2 / 2.6), s) * b
        hz = HZ - HS * (y - HY)
        if z <= hz + 0.08 or opened(x, y, z - 0.08):
            break
        pts.append((x, y, min(z, 8.38)))  # start under the belt, not on the loft's top face
    if len(pts) >= 2:
        kilt.append("add(tube(%s, r=0.035))" % P3(pts))
part("kilt", kilt, "shendyt wrap kilt: short in front, falling to the ankles at the back, raised pleats")
# apron: narrow panel hanging between the knees from the belt, pointed end at z ~3.45
yf = torso(8.0)[2]
ap = [(8.45, [(-0.28, yf - 0.06), (0.32, yf - 0.06), (0.32, yf + 0.1), (-0.28, yf + 0.1)]),
      (5.6, [(-0.26, -0.66), (0.3, -0.66), (0.3, -0.52), (-0.26, -0.52)]),
      (3.9, [(-0.18, -0.5), (0.22, -0.5), (0.22, -0.38), (-0.18, -0.38)]),
      (3.45, [(-0.02, -0.45), (0.06, -0.45), (0.06, -0.38), (-0.02, -0.38)])]
part("apron", [loft(ap), "cut(box(0.025,0.1,4.6, at=%s))" % P3([(dx, -0.69, 6.0) for dx in (-0.12, 0.02, 0.16)])],
     "front apron hanging between the legs")

hdr = ["# horus_statue: accessories of the standalone Horus statue (360 model sheet): crown, nemes, collar, ankh,",
       "# belt, wrap kilt, apron. GENERATED by horus_statue_gen.py; edit the generator, not this file.",
       "# Sculta m, Z-up, front = -y, origin = centre of the pedestal bottom; the feet stand on z = 1.85.", ""]
src = "\n".join(hdr + out)
open(os.path.join(HERE, "horus_statue.sculta"), "w", encoding="utf-8", newline="\n").write(src)
print("ok", len(src))
