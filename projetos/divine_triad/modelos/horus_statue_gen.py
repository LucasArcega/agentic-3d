# Generates horus_statue.sculta: the accessories of the standalone Horus statue (crown, nemes, collar, pectoral,
# belt, feather kilt, apron, false beard). Run: python horus_statue_gen.py
# Body: horus_statue_body.body.json (MPFB, tools/blender_figure.py); falcon head: horus_statue_head.sculpt.json
# (tools/blender_sculpt.py); pedestal + dorsal pillar: horus_statue_pedestal_gen.py.
# Coordinates: Sculta, m, Z-up, front = -y, origin = centre of the pedestal bottom; feet on z = 2.03.
# Primary form (stage 1) of the sub-plan horus_statue.model.plano.md: every part sized by its box in
# horus_statue.plano.json (P4, P4.1, P4.2, P5.1, P5.2, P8.2, P8.3, P9.1-P9.4). Fine carving (feathers, glyphs, nemes
# stripes as grooves, beard rings) comes later from the relief tools.
import json
import math
import os
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P2 = lambda l: "[" + ",".join("(%.3f,%.3f)" % p for p in l) + "]"
P3 = lambda l: "[" + ",".join("(%.3f,%.3f,%.3f)" % p for p in l) + "]"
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


def body_vertices():
    """Vertices of the MPFB body .glb in Sculta coordinates (glTF (x, y, z) -> Sculta (x, -z, y))."""
    f = open(os.path.join(HERE, "..", "gerado", "horus_statue_body.glb"), "rb").read()
    jl = struct.unpack("<I", f[12:16])[0]
    j = json.loads(f[20:20 + jl])
    b0 = 20 + jl + 8
    out = []
    for nd in j["nodes"]:
        if "mesh" not in nd:
            continue
        t = np.array(nd.get("translation", [0, 0, 0]))
        s = np.array(nd.get("scale", [1, 1, 1]))
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            a = j["accessors"][p["attributes"]["POSITION"]]
            bv = j["bufferViews"][a["bufferView"]]
            v = np.frombuffer(f, np.float32, a["count"] * 3, b0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0))
            out.append(v.reshape(-1, 3) * s + t)
    v = np.concatenate(out)
    v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    return v[v[:, 1] > -0.95]  # drop the raised forearm and hand in front of the chest


BODY = body_vertices()


def body_front(x, z, dx=0.1, dz=0.08):
    """Most forward body y near (x, z): the chest surface the collar and lappets lie on."""
    for k in range(1, 6):
        q = BODY[(np.abs(BODY[:, 0] - x) < dx * k) & (np.abs(BODY[:, 2] - z) < dz)]
        if len(q):
            return float(q[:, 1].min())
    return 0.0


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


def lerp_rows(rows, z):
    for r0, r1 in zip(rows, rows[1:]):
        if z <= r1[0] + 1e-9:
            u = max(0.0, (z - r0[0]) / (r1[0] - r0[0]))
            return [r0[k] + (r1[k] - r0[k]) * u for k in range(len(r0))]
    return list(rows[-1])


def plane_cut(rx, y0, z0, above=True, dz=0.0):
    """Cut everything above (or below) the plane through (y0, z0 + dz) tilted rx degrees about x."""
    return "cut(box(8,8,8, at=(0,0,%d)) | rot(%.3f,0,0) | move(0,%.3f,%.3f))" % (4 if above else -4, rx, y0, z0 + dz)


out = []


def part(name, lines, comment):
    out.append("# " + comment)
    out.append(name + " = " + lines[0])
    for l in lines[1:]:
        out.append("  | " + l)
    out.append(MAT)
    out.append("")


# ---------- P9 double crown (pschent) ----------
# P9.1 band: box 1.78 x 1.88 x 0.65 at (0.03, 0.39), z0 13.2. Level bottom (the views show its full depth at z 13.25)
# and a top plane tilted ~9 deg back (front higher: z 13.85 at the front, ~13.56 at the back), lips at bottom and top.
BX, BY, BZ0, BZF = 0.03, 0.39, 13.2, 13.85
TILT = 9.0
BYF = BY - 0.94  # band front y (lip)


def band_top(y):
    return BZF - (y - BYF) * math.tan(math.radians(TILT))


def band_sec(z, grow):
    return se(BX, BY, 0.86 + grow, 0.91 + grow, n=2.2, N=48)


crown_red = [loft([(BZ0, band_sec(BZ0, 0)), (13.9, band_sec(13.9, 0))]),
             "add(%s)" % loft([(BZ0 - 0.01, band_sec(0, 0.03)), (BZ0 + 0.07, band_sec(0, 0.03))]),
             "add(%s | %s)" % (loft([(13.3, band_sec(0, 0.03)), (13.95, band_sec(0, 0.03))]),
                               plane_cut(-TILT, BYF, BZF, above=False, dz=-0.07)),
             plane_cut(-TILT, BYF, BZF)]
part("crown_red", crown_red, "P9.1 red crown band: level bottom, top tilted ~9 deg back (front higher), lips")
# P9.2 bulb: box 1.68 x 1.31 x 1.25 at (0.04, 0.71), z0 13.8 (visible bottom at the front). Its foot is sunk into the
# tilted band top, so the mesh starts lower at the back (z 13.52). Front almost straight and leaning back, back convex,
# tapering into the neck under the ball.
BULB = [(13.52, 0.04, 0.06, 1.30, 0.80), (13.80, 0.04, 0.055, 1.35, 0.84), (14.10, 0.04, 0.10, 1.365, 0.83),
        (14.40, 0.045, 0.17, 1.33, 0.74), (14.70, 0.05, 0.27, 1.22, 0.56), (14.90, 0.05, 0.36, 1.10, 0.40),
        (15.05, 0.05, 0.45, 0.98, 0.26)]  # (z, centre x, front y, back y, half x)
part("crown_white", [loft([(z, se(cx, (yf + yb) / 2, ax, (yb - yf) / 2, n=2.0, N=48)) for z, cx, yf, yb, ax in BULB])],
     "P9.2 white crown bulb leaning back, tapering into the ball")
part("crown_ball", [ell((0.395, 0.36, 0.385), (0.05, 0.78, 15.335))], "P9.3 ball on top of the white crown")


def bulb_front(z):
    return lerp_rows([(r[0], r[2]) for r in BULB], z)[1]


# P9.4 uraeus and ribbon stalk: box 0.5 x 0.87 x 2.54 at (0.05, -0.18), z0 13.25. Flat ribbon (0.26 wide x 0.16
# thick: a round tube scaled in x, the whole path lies in the plane x = 0) from the band front, rearing hood at
# (0, -0.6, 14.0), S back onto the bulb front up to z ~14.6, then ~0.1 m off the bulb up to a volute in front of the
# ball (top z 15.79). The volute is 0.8 of a turn (two turns of a 0.16 ribbon inside 0.38 would intersect itself).
RIB = 0.08
path = [(-0.53, 13.25), (-0.535, 13.50), (-0.545, 13.75), (-0.50, 13.97), (-0.36, 14.08), (-0.15, 14.12),
        (bulb_front(14.25) - 0.06, 14.25), (bulb_front(14.45) - 0.06, 14.45), (bulb_front(14.62) - 0.07, 14.62),
        (0.12, 14.85), (0.04, 15.05), (-0.03, 15.22)]
VC, VR = (-0.05, 15.55), 0.19  # volute centre (y, z) and outer radius
for k in range(15):
    th = math.radians(270 + 290 * k / 14)
    r = VR - 0.06 * k / 14
    path.append((VC[0] + r * math.cos(th), VC[1] + r * math.sin(th)))
part("uraeus", ["tube(%s, r=%.3f)" % (P3([(0.0, y, z) for y, z in path]), RIB),
                "scale(1.625,1,1)", "move(0.05,0,0)",
                "add(%s)" % ell((0.25, 0.05, 0.17), (0.05, -0.57, 13.95))],
     "P9.4 uraeus: ribbon from the band front, rearing hood, S-stalk up the bulb, volute in front of the ball")

# ---------- P8.3 nemes ----------
# box 2.0 x 2.06 x 2.52 at (0, 0.63), z0 10.78. Bell cut behind the ear (front edge y +0.25 at z 12.1, +0.40 at 13.0),
# widest +-1.0 over the shoulders, sides end at z ~11.9; below that only the back flap (+-0.75) down to z 10.78 onto
# the pillar top (10.82); top tucked into the crown band (z 13.2). Lappets x 0.06 +-(0.41..0.79) from z 12.38 to 11.2:
# they hang at y -0.30 and drape over the collar where the chest comes forward (below z ~11.6), so their front reaches
# y ~-0.8 at the bottom (the plan's -0.40 would bury them in the chest of this body).
HN = 2.4
# (z, half width, ellipse front y, back y): the ellipse wraps round the face and is then cut behind the ear
HOOD = [(10.78, 0.74, 0.45, 1.62), (11.0, 0.75, 0.40, 1.64), (11.5, 0.76, 0.30, 1.64), (11.85, 0.80, 0.10, 1.60),
        (12.0, 1.00, -0.30, 1.56), (12.3, 1.00, -0.45, 1.50), (12.6, 0.95, -0.55, 1.42), (13.0, 0.82, -0.55, 1.22),
        (13.2, 0.74, -0.45, 1.12), (13.30, 0.64, -0.30, 1.02)]
EDGE = [(10.7, 0.20), (11.85, 0.20), (12.0, 0.20), (12.1, 0.25), (12.5, 0.32), (13.0, 0.40), (13.4, 0.42)]  # front edge y


def hood_sec(z):
    _, a, yf, yb = lerp_rows(HOOD, z)
    return 0.0, (yf + yb) / 2, a, (yb - yf) / 2


def collar_off(z):
    """Collar standoff from the chest: thin at the lower edge, standing off the neck at the top."""
    return lerp_rows([(10.8, 0.05), (10.9, 0.05), (11.0, 0.07), (11.2, 0.09), (11.4, 0.14), (11.7, 0.15)], z)[1]


def collar_front(x, z):
    return body_front(x, z) - collar_off(z)


wig = [loft([(z, se(*hood_sec(z), n=HN, N=64)) for z, *_ in HOOD]),
       "cut(%s)" % loft([(z, [(-2.0, -3.0), (2.0, -3.0), (2.0, y), (-2.0, y)]) for z, y in EDGE])]
LX = (0.41, 0.79)
for sx in (1, -1):
    x0, x1 = 0.06 + sx * LX[0], 0.06 + sx * LX[1]
    xs = [x0 + (x1 - x0) * i / 4 for i in range(5)]
    lap = [(12.38, -0.02, 0.40), (12.15, -0.25, 0.25), (11.9, -0.30, -0.20)]  # (z, front y, back y)
    for z in (11.75, 11.6, 11.5, 11.4, 11.3, 11.2):
        f = min(-0.30, min(collar_front(x, z) for x in xs) - 0.04)
        lap.append((z, f, f + 0.10))
    wig.append("add(%s)" % loft([(z, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)][::sx]) for z, y0, y1 in lap]))
part("wig", wig, "P8.3 nemes: bell behind the ears ending over the shoulders, back flap, lappets on the collar")
# bands: horizontal raised ribs round the bell (existing; the plan turns them into grooves at the carving stage)
bands = []
for k in range(15):
    z = 11.0 + k * 0.15
    cx, cy, a, b = hood_sec(z)
    ycut = lerp_rows(EDGE, z)[1]
    pts = []
    for i in range(73):
        t = -math.pi / 2 + 2 * math.pi * i / 72
        c, s_ = math.cos(t), math.sin(t)
        y = cy + math.copysign(abs(s_) ** (2 / HN), s_) * b
        if y < ycut + 0.03:
            if pts:
                break
            continue
        pts.append((cx + math.copysign(abs(c) ** (2 / HN), c) * a, y, z))
    if len(pts) >= 2:
        bands.append(("add(" if bands else "") + "tube(%s, r=0.035)" % P3(pts) + (")" if bands else ""))
part("wig_bands", bands, "nemes bands: horizontal raised ribs round the bell")

# ---------- P8.2 false beard ----------
# box 0.34 x 0.6 x 1.15 at (0, -0.55), z0 11.35; axis ~25 deg forward from (0, -0.38, 12.1) under the chin to the tip
# (0, -0.72, 11.4); above z 12.1 it runs up inside the head. Horizontal sections of the slanted shaft, tip a little
# wider than the shaft.
def beard_y(z):
    return -0.72 + 0.34 * (min(z, 12.1) - 11.4) / 0.7


BEARD = [(11.35, 0.165, 0.125), (11.42, 0.17, 0.135), (11.55, 0.155, 0.135), (11.8, 0.145, 0.135),
         (12.1, 0.14, 0.135), (12.5, 0.13, 0.135)]  # (z, half x, half y)
part("beard", [loft([(z, se(0.0, beard_y(z), rx, ry, n=2.0, N=32)) for z, rx, ry in BEARD])],
     "P8.2 false beard under the beak, slanted ~25 deg forward")

# ---------- P5.1 broad collar ----------
# box 2.5 x 1.5 x 0.8 at (0, -0.05), z0 10.85: shell over the measured chest (front contour from the body mesh, 5 cm
# proud at the lower edge, ~15 cm at the neck), clipped at x +-1.25 (the deltoids come out through it) and at y 0.72
# behind (inside the shoulders; the nemes flap covers the back). Lower edge in a shallow V (10.85 at the sternum).
CXS = [-1.25 + 0.125 * i for i in range(21)]


def collar_sec(z, extra=0.0, yb=0.72):
    front = [(x, collar_front(x, z) - extra) for x in CXS]
    return front + [(CXS[-1], yb), (CXS[0], yb)]


CZ = (10.80, 11.0, 11.2, 11.4, 11.55, 11.65)
col = [loft([(z, collar_sec(z)) for z in CZ])]
for z in (11.0, 11.15, 11.3, 11.45):  # existing raised stripes
    col.append("add(%s)" % loft([(z, collar_sec(z, 0.025, 0.68)), (z + 0.05, collar_sec(z + 0.05, 0.025, 0.68))]))
for sg in (-1, 1):  # V lower edge: cut below z = 10.85 + 0.36|x|
    col.append("cut(box(6,6,6, at=(0,0,-3)) | rot(0,%.2f,0) | move(0,0,10.85))" % (-sg * 20))
part("collar", col, "P5.1 broad collar: shell over the chest and shoulders, V lower edge, raised stripes")

# ---------- P5.2 pectoral: ankh over open wings ----------
# Scale from the front study. Fit the mount to the posed skin instead of letting it
# disappear into the raised pectorals. The wing tips sweep up toward the collar.
PZ = 10.055
mount = max(-body_front(x, z) for x in [-0.65, -0.4, -0.2, 0, .2, .4, .65]
            for z in [10.4, 10.53, 10.66, 10.79]) + .042


def plaque(points, near, far, holes=()):
    """Extrude in the anterior direction, X/Z drawing plane."""
    loops = ", holes=[%s]" % ",".join(P2(loop) for loop in holes) if holes else ""
    return "extrude2d(%s, %.3f, %.3f%s) | rot(90,0,0)" % (P2(points), near, far, loops)


# The base follows the fan, so no rectangular ledge appears below the feathers.
wing = [(0.025, 10.42), (0.23, 10.405), (0.39, 10.43), (0.53, 10.50),
        (0.67, 10.645), (0.755, 10.843), (0.58, 10.758), (0.39, 10.706),
        (0.20, 10.70), (0.025, 10.612)]
for sign, side in ((1, "left"), (-1, "right")):
    def mirror(points):
        return [(sign * x, z) for x, z in points[::sign]]

    layers = [plaque(mirror(wing), .58, mount)]
    # Primaries fan out from the shoulder of each wing, separated by fine valleys.
    for i in range(6):
        t = i / 5
        x, z = .207 + .091 * i, 10.39 + .25 * t ** 2
        root = (.115 + .079 * i, 10.59 + .128 * t)
        vane = [(x-.035, z+.023), (x-.018, z), (x+.02, z+.002),
                (x+.038, z+.034), (root[0]+.024, root[1]), (root[0]-.022, root[1])]
        part(f"feather_{side}_{i}", [plaque(mirror(vane), mount-.061-.003*i, mount+.035+.005*i)], "P5.2 primary")
    part("wing_rim_"+side, [plaque(mirror([(.08,10.59),(.24,10.552),(.42,10.59),(.59,10.682),
                                               (.75,10.83),(.56,10.746),(.31,10.68),(.18,10.69)]),
                                      mount-.025, mount+.079)], "P5.2 leading edge")
    part("wing_"+side, layers, "P5.2 swept feather tiers")

# Flared foot, shouldered crossbar and open teardrop loop.
ankh = [(-.075,0),(.075,0),(.047,.496),(.20,.477),(.20,.583),(.074,.575)]
ankh += [(.163*math.sin(a),.774-.212*math.cos(a)) for a in
         [math.radians(27 + 306*i/32) for i in range(33)]]
ankh += [(-.074,.575),(-.20,.583),(-.20,.477),(-.047,.496)]
eye = [(.098*math.sin(a), PZ+.786+.129*math.cos(a)) for a in [2*math.pi*i/24 for i in range(24)]]
part("ankh", [plaque([(x,PZ+z) for x,z in ankh], .625, mount+.14, [eye])], "P5.2 loop and tapered pendant")

# ---------- P4.2 belt with sun disc ----------
# box 2.16 x 1.65 x 0.38 at (0, 0.02), z0 8.98; dips ~0.15 m to the front. Band 0.22 high, superellipse
# x +-1.06 (body +-0.93 round x 0.05), y -0.725..0.825 (the back runs into the dorsal pillar); disc r 0.15 at the front.
BLT = (0.04, 0.05, 9.17)
BANG = math.degrees(math.atan(0.15 / 1.55))
part("belt", ["%s | rot(%.3f,0,0) | move(%.3f,%.3f,%.3f)" % (loft([(-0.11, se(0, 0, 1.06, 0.775, n=2.8)),
                                                                   (0.11, se(0, 0, 1.06, 0.775, n=2.8))]),
                                                             BANG, *BLT),
              "add(cyl(0.15, 0.14, axis=y, at=(0.000,-0.750,9.120)))"],
     "P4.2 belt dipping to the front, sun disc at the front")

# ---------- P4 feather kilt (shendyt) ----------
# box 2.84 x 1.85 x 3.5 at (0, 0.02), z0 5.55: half width 1.40 at z 6 -> 1.05 at z 9, top tucked under the belt.
# Outer feather layer cut in an inverted V at the front (apex z 6.9 over the apron) over a recessed pleated inner layer;
# at the back an inverted V (apex z 6.9) opens onto the dorsal pillar.
KS = [(5.55, 0.02, 0.02, 1.42, 0.925), (6.0, 0.02, 0.02, 1.40, 0.92), (7.0, 0.03, 0.06, 1.28, 0.89),
      (8.0, 0.04, 0.12, 1.17, 0.83), (8.6, 0.04, 0.15, 1.10, 0.79), (9.17, 0.04, 0.16, 1.04, 0.76)]
REC = [(5.58, 0.17), (6.0, 0.15), (7.0, 0.06), (8.0, 0.04), (9.12, 0.04)]  # inner layer: front set back by d


def kilt_inner(z):
    _, cx, cy, a, b = lerp_rows(KS, z)
    d = lerp_rows(REC, z)[1]
    yf, yb = cy - b + d, cy + b - 0.03
    return se(cx, (yf + yb) / 2, a - 0.04, (yb - yf) / 2, n=2.6, N=64)


kilt = [loft([(z, se(cx, cy, a, b, n=2.6, N=64)) for z, cx, cy, a, b in KS]),
        "cut(extrude2d(%s, 0, 3) | rot(90,0,0))" % P2([(-1.10, 5.0), (1.10, 5.0), (0.0, 6.9)]),
        "add(%s)" % loft([(z, kilt_inner(z)) for z, _ in REC]),
        "cut(extrude2d(%s, -3, -0.45) | rot(90,0,0))" % P2([(-1.0, 5.0), (1.0, 5.0), (0.0, 6.9)])]
part("kilt", kilt, "P4 feather kilt: outer layer with a front V over a pleated inner layer, back V onto the pillar")
# P4.1 apron: box 0.8 x 0.43 x 1.45 at (-0.05, -0.77), z0 4.95, hanging from under the front V
part("apron", ["box(0.8,0.43,1.45, at=(-0.050,-0.770,0), z0=4.95)", "bevel(all, 0.01)"],
     "P4.1 apron panel hanging from under the front V of the kilt")

hdr = ["# horus_statue: accessories of the standalone Horus statue: crown, uraeus, nemes, beard, collar, pectoral,",
       "# belt, feather kilt, apron. GENERATED by horus_statue_gen.py (front contours read from",
       "# gerado/horus_statue_body.glb and .sections.json); edit the generator, not this file.",
       "# Sculta m, Z-up, front = -y, origin = centre of the pedestal bottom; the feet stand on z = 2.03.", ""]
src = "\n".join(hdr + out)
open(os.path.join(HERE, "horus_statue.sculta"), "w", encoding="utf-8", newline="\n").write(src)
print("ok", len(src))
