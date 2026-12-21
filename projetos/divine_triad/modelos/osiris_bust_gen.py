"""Generate osiris_bust.sculta (P6: bust of Osiris with atef crown).

Global plan coordinates: Sculta Z-up, front = -y, bust axis at (x=0, y=10), slab top at z=20.
Run: python osiris_bust_gen.py  -> writes osiris_bust.sculta next to this file.
"""
import math
import os
import random

CX, CY = 0.0, 10.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "osiris_bust.sculta")
MAT = 'mat("sandstone", color=(0.79,0.58,0.31), roughness=0.86)'
MAT_FACE = 'mat("sandstone", color=(0.81,0.60,0.33), roughness=0.72)'


def f(v):
    return f"{v:.3f}"


def pt2(p):
    return f"({f(p[0])},{f(p[1])})"


def pt3(p):
    return f"({f(p[0])},{f(p[1])},{f(p[2])})"


def lst2(ps):
    return "[" + ",".join(pt2(p) for p in ps) + "]"


def lst3(ps):
    return "[" + ",".join(pt3(p) for p in ps) + "]"


def catmull(keys, n_per):
    """Densify a list of tuples (first item is the parameter) with Catmull-Rom."""
    out = []
    k = len(keys)
    for i in range(k - 1):
        p0 = keys[max(i - 1, 0)]
        p1 = keys[i]
        p2 = keys[i + 1]
        p3 = keys[min(i + 2, k - 1)]
        for s in range(n_per):
            t = s / n_per
            t2, t3 = t * t, t * t * t
            row = []
            for j in range(len(p1)):
                v = 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                           + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)
                row.append(v)
            out.append(tuple(row))
    out.append(tuple(keys[-1]))
    return out


def section(a, bf, bb, yc, n=2.6, segs=36, x0=CX):
    """Superellipse cross-section: half-width a, front depth bf (toward -y), back depth bb."""
    pts = []
    for i in range(segs):
        t = 2 * math.pi * i / segs
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** (2 / n), c)
        u = math.copysign(abs(s) ** (2 / n), s)
        y = yc + (bb * u if u > 0 else bf * u)
        pts.append((x0 + x, y))
    return pts


def front_y(a, bf, yc, x, n=2.6):
    if abs(x) >= a:
        return None
    return yc - bf * (1 - abs(x / a) ** n) ** (1 / n)


def jagged(cx, cz, rx, rz, seed, n=11):
    """Irregular flake outline in (x, z)."""
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        t = 2 * math.pi * (i + rnd.uniform(-0.25, 0.25)) / n
        k = rnd.uniform(0.72, 1.12)
        pts.append((cx + rx * k * math.cos(t), cz + rz * k * math.sin(t)))
    return pts


def prism_y(poly, y0, y1):
    """Extrude an (x, z) outline between y0 and y1 (rot(90,0,0) maps local z -> -y)."""
    return f"extrude2d({lst2(poly)}, {f(-y1)}, {f(-y0)}) | rot(90,0,0)"


# ---------------------------------------------------------------- torso (P6.1, P6.2, P6.11)
# keys: z, half-width, front depth, back depth, center y. Sloping shoulders (narrowing fast above z 27.3),
# sides narrowing toward the slab; the arms/deltoids carry the 12 m shoulder width.
TORSO_KEYS = [
    (19.90, 4.15, 2.45, 2.45, 10.15),
    (21.00, 4.20, 2.50, 2.45, 10.15),
    (22.50, 4.40, 2.62, 2.50, 10.10),
    (24.00, 4.70, 2.80, 2.55, 10.05),
    (25.30, 4.95, 2.90, 2.60, 10.05),
    (26.40, 5.05, 2.85, 2.62, 10.10),
    (27.30, 4.95, 2.60, 2.55, 10.15),
    (28.00, 4.55, 2.30, 2.40, 10.20),
    (28.60, 3.85, 2.00, 2.20, 10.25),
    (28.95, 2.95, 1.75, 1.95, 10.30),   # lower trapezius line next to the neck
    (29.20, 1.95, 1.45, 1.60, 10.30),
]
TORSO = catmull(TORSO_KEYS, 6)
TORSO_N = 2.6


def smoothstep(e0, e1, v):
    t = min(max((v - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def front_bump(x, z):
    """Anatomy carved into the loft (fused, no seams): broad pectorals with a defined lower edge, sternum
    groove, 3 pairs of rectus abdominis, faint obliques."""
    ax = abs(x)
    b = 0.0
    if 24.85 < z < 27.6:   # pectorals
        amp = 0.34 * smoothstep(24.85, 25.25, z) * (1 - smoothstep(26.6, 27.6, z))
        b += amp * math.exp(-((ax - 2.35) / 1.75) ** 2)
        b -= 0.08 * smoothstep(24.85, 25.3, z) * (1 - smoothstep(27.0, 27.6, z)) * math.exp(-(x / 0.28) ** 2)
    if 21.3 < z < 24.8:    # rectus abdominis, 3 rows
        row = 0.5 - 0.5 * math.cos(2 * math.pi * (z - 21.3) / 1.166)
        b += 0.13 * row ** 0.7 * math.exp(-((ax - 0.80) / 0.50) ** 2)
    if 21.0 < z < 24.4:    # obliques
        b += 0.07 * math.sin(math.pi * (z - 21.0) / 3.4) * math.exp(-((ax - 3.3) / 0.7) ** 2)
    return b


def torso_section(z, a, bf, bb, yc, off=0.0, segs=48):
    n = TORSO_N
    pts = []
    for i in range(segs):
        t = 2 * math.pi * i / segs
        c, s_ = math.cos(t), math.sin(t)
        x = (a + off) * math.copysign(abs(c) ** (2 / n), c)
        u = math.copysign(abs(s_) ** (2 / n), s_)
        if u > 0:
            y = yc + (bb + off) * u
        else:
            y = yc + (bf + off) * u - front_bump(x, z) * (-u) ** 1.5
        pts.append((CX + x, y))
    return pts


TORSO_REF = [(z, torso_section(z, a, bf, bb, yc)) for (z, a, bf, bb, yc) in TORSO]


def torso_at(z):
    for i in range(len(TORSO) - 1):
        if TORSO[i][0] <= z <= TORSO[i + 1][0]:
            t = (z - TORSO[i][0]) / (TORSO[i + 1][0] - TORSO[i][0])
            return tuple(TORSO[i][j] + (TORSO[i + 1][j] - TORSO[i][j]) * t for j in range(5))
    return TORSO[-1] if z > TORSO[-1][0] else TORSO[0]


def torso_front(x, z):
    _, a, bf, bb, yc = torso_at(z)
    n = TORSO_N
    if abs(x) >= a:
        return None
    c = (abs(x) / a) ** (n / 2)
    u = (1 - c * c) ** 0.5
    u = u ** (2 / n)
    return yc - bf * u - front_bump(x, z) * u ** 1.5


def torso_loft(off=0.0, z_lo=None, z_hi=None):
    secs = []
    for (z, a, bf, bb, yc) in TORSO:
        if z_lo is not None and z < z_lo:
            continue
        if z_hi is not None and z > z_hi:
            continue
        secs.append((z, torso_section(z, a, bf, bb, yc, off)))
    return "loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in secs) + "])"


def ellipsoid(rx, ry, rz, c):
    return f"sphere(1) | scale({f(rx)},{f(ry)},{f(rz)}) | move({f(c[0])},{f(c[1])},{f(c[2])})"


def torso_part():
    L = [f"osiris_torso = {torso_loft()}"]
    # neck (into the raised head)
    # neck leaning forward into the advanced head (top stays inside the head volume)
    L.append(f"  | add(cone(1.50,1.20,3.05, segs=36, at=(0,0,0), z0=0) | rot(22,0,0) | move({f(CX)},10.05,28.45))")
    # nipples (small, on the fused pectorals)
    for sx in (-1, 1):
        fy = torso_front(sx * 2.4, 25.6)
        L.append(f"  | add(sphere(0.15, at=({f(sx*2.4)},{f(fy + 0.06)},25.60)))")
    # arms: rounded deltoid + upper arm tilted inward toward the slab (forearms hidden)
    tilt = math.degrees(math.atan2(0.40, 7.4))
    for sx in (-1, 1):
        L.append(f"  | add(cone(0.93,1.10,7.40, segs=30, at=(0,0,0), z0=0) | rot(0,{f(sx*tilt)},0)"
                 f" | move({f(sx*4.35)},10.15,19.88))")
        L.append(f"  | add({ellipsoid(1.33, 1.37, 1.52, (sx*4.65, 10.14, 26.88))})")
    # P6.11 exfoliation: many shallow plates (3-10 cm steps, irregular edges), denser on the right chest (-x)
    rnd = random.Random(611)
    flakes = [(-2.5, 25.6, 0.9, 0.6), (-1.6, 24.7, 0.7, 0.45), (-3.4, 24.3, 0.6, 0.7), (-2.2, 26.6, 0.7, 0.35),
              (-0.9, 23.5, 0.6, 0.4), (0.6, 22.9, 0.9, 0.45), (1.6, 23.8, 0.55, 0.4), (-1.3, 22.1, 0.8, 0.4),
              (0.4, 21.3, 0.7, 0.35), (2.7, 25.1, 0.6, 0.45), (3.4, 22.7, 0.5, 0.6), (-3.6, 21.7, 0.6, 0.55),
              (1.9, 26.4, 0.5, 0.3), (-0.2, 24.5, 0.45, 0.3)]
    for i, (x, z, rx, rz) in enumerate(flakes):
        fy = torso_front(x, z)
        d1 = rnd.uniform(0.03, 0.07)
        L.append(f"  | cut({prism_y(jagged(x, z, rx, rz, 100 + i), fy - 1.0, fy + d1)})")
        if i % 2 == 0:  # second, smaller plate one step deeper
            d2 = d1 + rnd.uniform(0.03, 0.05)
            L.append(f"  | cut({prism_y(jagged(x + 0.1 * rx, z - 0.1 * rz, rx * 0.55, rz * 0.55, 200 + i), fy - 1.0, fy + d2)})")
    # left shoulder loss (+x): deeper break at the front-top of the deltoid
    sh = [(4.10, 28.95), (4.75, 29.05), (5.55, 28.75), (6.25, 28.05), (6.30, 27.05), (5.80, 26.75), (5.35, 27.15),
          (4.90, 27.55), (4.40, 28.05), (4.05, 28.50)]
    L.append(f"  | cut({prism_y(sh, 6.0, 9.20)})")
    sh2 = [(4.60, 28.80), (5.45, 28.60), (6.10, 27.95), (5.95, 27.45), (5.35, 27.70), (4.85, 28.15)]
    L.append(f"  | cut({prism_y(sh2, 6.0, 9.55)})")
    L.append(f"  | smooth(40)")
    L.append(f"  | {MAT}")
    return "\n".join(L)


# ---------------------------------------------------------------- collar (P6.3)
def collar_part():
    zc = 29.52
    inner = (1.62, 1.00)   # ax, az of the neck opening (front view)
    outer = (4.30, 2.65)   # reaches z = 26.9 at the center
    rows = 6
    L = []
    for i in range(rows):
        t0, t1 = i / rows, (i + 1) / rows
        a0 = (inner[0] + (outer[0] - inner[0]) * t0, inner[1] + (outer[1] - inner[1]) * t0)
        a1 = (inner[0] + (outer[0] - inner[0]) * t1, inner[1] + (outer[1] - inner[1]) * t1)
        if i > 0:  # tiny overlap between rows so they fuse
            a0 = (a0[0] - 0.03, a0[1] - 0.03)
        ring = []
        n = 28
        for k in range(n + 1):
            th = math.pi + math.pi * k / n          # lower half, left to right
            ring.append((a1[0] * math.cos(th), zc + a1[1] * math.sin(th)))
        for k in range(n + 1):
            th = 2 * math.pi - math.pi * k / n      # back, right to left
            ring.append((a0[0] * math.cos(th), zc + a0[1] * math.sin(th)))
        # close the top a bit above zc so the ends cover the shoulders
        ring = [(x, z) for (x, z) in ring]
        off = 0.11 if i % 2 == 0 else 0.07
        prism = f"extrude2d({lst2(ring)}, -3.5, 3.5) | rot(90,0,0) | move(0,{f(CY)},0)"
        shell = torso_loft(off=off, z_lo=26.4)
        L.append(f"{shell} | intersect({prism})")
    s = "osiris_collar = " + L[0] + "\n" + "\n".join(f"  | add({e})" for e in L[1:])
    s += f"\n  | {MAT}"
    return s


# ---------------------------------------------------------------- head (P6.4)
# keys: z, half-width, front depth, back depth, center y  (front y = yc - bf)
HEAD_KEYS = [
    (30.78, 0.55, 0.80, 0.55, 9.20),
    (30.90, 0.95, 0.95, 1.00, 9.35),
    (31.20, 1.40, 1.05, 1.75, 9.50),
    (31.70, 1.62, 1.10, 2.00, 9.55),
    (32.25, 1.76, 1.15, 2.10, 9.60),
    (32.80, 1.82, 1.08, 2.15, 9.60),
    (33.30, 1.85, 1.13, 2.15, 9.60),
    (33.80, 1.86, 1.13, 2.12, 9.60),
    (34.35, 1.84, 1.10, 2.05, 9.60),
]
HEAD = catmull(HEAD_KEYS, 3)
HEAD_DZ = 0.40  # whole head group (head, band, uraeus) raised: longer visible neck


def head_at(z):
    for i in range(len(HEAD) - 1):
        if HEAD[i][0] <= z <= HEAD[i + 1][0]:
            t = (z - HEAD[i][0]) / (HEAD[i + 1][0] - HEAD[i][0])
            return tuple(HEAD[i][j] + (HEAD[i + 1][j] - HEAD[i][j]) * t for j in range(5))
    return HEAD[-1] if z > HEAD[-1][0] else HEAD[0]


def head_front(x, z):
    _, a, bf, bb, yc = head_at(z)
    return front_y(a, bf, yc, x, n=2.4)


def head_part():
    secs = [(z, section(a, bf, bb, yc, n=2.4, segs=40)) for (z, a, bf, bb, yc) in HEAD]
    L = ["osiris_head = loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in secs) + "])"]
    # nose: straight, triangular loft from the bridge to the base
    zb, zt = 32.02, 32.95
    yb, yt = head_front(0, zb), head_front(0, zt)
    nose = [
        (zb, [(-0.34, yb + 0.25), (0.34, yb + 0.25), (0.06, yb - 0.50), (-0.06, yb - 0.50)]),
        (zb + 0.18, [(-0.30, yb + 0.20), (0.30, yb + 0.20), (0.07, yb - 0.52), (-0.07, yb - 0.52)]),
        (zt, [(-0.17, yt + 0.20), (0.17, yt + 0.20), (0.05, yt - 0.06), (-0.05, yt - 0.06)]),
    ]
    L.append("  | add(loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in nose) + "]))")
    for sx in (-1, 1):  # nostril wings
        L.append(f"  | add({ellipsoid(0.17, 0.20, 0.15, (sx*0.27, yb - 0.08, zb + 0.10))})")
    # eyes: almond socket, eyeball, marked upper lid, brow ridge
    ze = 32.78
    for sx in (-1, 1):
        x = sx * 0.66
        fy = head_front(x, ze)
        L.append(f"  | cut({ellipsoid(0.46, 0.22, 0.24, (x, fy - 0.06, ze))})")
        L.append(f"  | add({ellipsoid(0.34, 0.16, 0.12, (x, fy + 0.04, ze - 0.01))})")
        lid = []
        for k in range(7):
            u = -1 + 2 * k / 6
            xx = x + sx * 0.40 * u
            zz = ze + 0.10 * (1 - u * u) + 0.03
            lid.append((xx, head_front(xx, zz) + 0.02, zz))
        L.append(f"  | add(tube({lst3(lid)}, r=0.055))")
        brow = []
        for k in range(7):
            u = -1 + 2 * k / 6
            xx = sx * (0.70 + 0.52 * u)
            zz = 33.13 + 0.08 * (1 - u * u) - 0.03 * u * sx * sx
            brow.append((xx, head_front(xx, zz) + 0.03, zz))
        L.append(f"  | add(tube({lst3(brow)}, r=0.075))")
    # lips with a slight smile
    zm = 31.50
    fy = head_front(0, zm)
    L.append(f"  | add({ellipsoid(0.52, 0.17, 0.12, (0, fy + 0.04, zm + 0.10))})")
    L.append(f"  | add({ellipsoid(0.44, 0.17, 0.12, (0, fy + 0.06, zm - 0.12))})")
    mouth = []
    for k in range(9):
        u = -1 + 2 * k / 8
        xx = 0.55 * u
        zz = zm + 0.06 * u * u
        mouth.append((xx, head_front(xx, zz) - 0.12, zz))
    L.append(f"  | cut(tube({lst3(mouth)}, r=0.03))")
    for sx in (-1, 1):  # smile corners
        L.append(f"  | cut(sphere(0.06, at=({f(sx*0.56)},{f(head_front(sx*0.56, zm+0.06) - 0.02)},{f(zm + 0.06)})))")
    # chin pad
    L.append(f"  | add({ellipsoid(0.45, 0.25, 0.25, (0, head_front(0, 31.0) + 0.12, 31.0))})")
    # large exposed ears
    for sx in (-1, 1):
        x = sx * 1.82
        L.append(f"  | add({ellipsoid(0.30, 0.48, 0.72, (x, 10.05, 32.55))})")
        L.append(f"  | cut({ellipsoid(0.16, 0.28, 0.46, (x + sx*0.25, 9.98, 32.60))})")
    L.append(f"  | move(0,0,{f(HEAD_DZ)})")
    L.append("  | smooth(40)")
    L.append(f"  | {MAT_FACE}")
    return "\n".join(L)


# ---------------------------------------------------------------- neck (with the Blender head)
def neck_part():
    """Neck column under the planar head (it has none; the MPFB neck is dropped): final coordinates, no group scale."""
    # front reaches y ~6.6: it must cover the open top of the MPFB neck stump (seen as a dark hole beside the jaw)
    secs = [(z, section(rx, bf, bb, yc, n=2.2, segs=36)) for z, rx, bf, bb, yc in
            ((28.6, 2.10, 2.55, 1.95, 9.15), (29.6, 1.95, 2.45, 1.75, 9.05), (30.6, 1.85, 2.30, 1.70, 9.00),
             (31.6, 1.75, 2.00, 1.80, 9.10))]
    return ("osiris_neck = loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in secs) + "])\n"
            "  | smooth(20)\n"
            f"  | {MAT}")


# ---------------------------------------------------------------- beard (P6.5)
def beard_part():
    """Osirian beard: ~1.3 wide, 3.0 long, 9 ring ridges, tip curving forward (loft sheared along -y)."""
    z_top, length, rings = 31.55, 3.0, 9
    secs = []
    n = rings * 8
    for i in range(n + 1):
        s_ = i / n                                  # 0 at the chin, 1 at the tip
        z = z_top - length * (s_ - 0.10 * s_ ** 6)  # tip flattens while it swings forward (curl)
        yc = 8.78 - 0.12 * s_ - 0.95 * s_ ** 3.5    # hangs almost vertical, tip curves forward
        ridge = 0.5 - 0.5 * math.cos(2 * math.pi * s_ * rings)
        k = 1.0 + 0.07 * ridge ** 2
        rx = (0.66 - 0.12 * s_) * k                # slight taper toward the tip
        ry = (0.52 - 0.08 * s_) * k
        secs.append((z, section(rx, ry, ry, yc, n=2.3, segs=32)))
    secs.reverse()                                  # loft wants increasing z
    return ("osiris_beard = loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in secs) + "])\n"
            f"  | {MAT}")


# ---------------------------------------------------------------- hair lappets (P6.6)
LAPPET_KEYS = [
    # final coordinates (after the head moved 1 m forward and +10%): z, x_in, x_out, y_front, y_back
    (28.55, 1.75, 2.75, 8.80, 10.90),   # resting on the shoulder
    (30.00, 1.60, 2.50, 9.00, 10.80),
    (31.50, 1.75, 2.35, 9.25, 10.70),   # hugging the jaw/temple side, behind the ear
    (33.00, 1.85, 2.38, 9.40, 10.65),
    (34.55, 1.80, 2.30, 9.25, 10.60),   # tucked under the crown band
]


def lappet_section(x_in, x_out, yf, yb, sx):
    """Rectangle-like section with corrugated front and outer faces (vertical stripes along the loft)."""
    g = 0.06
    pts = []
    nf = 6
    for k in range(nf + 1):                     # front face, inner -> outer
        x = x_in + (x_out - x_in) * k / nf
        pts.append((x, yf + (g if k % 2 else 0.0)))
    no = 8
    for k in range(1, no + 1):                  # outer face, front -> back
        y = yf + (yb - yf) * k / no
        pts.append((x_out - (g if k % 2 else 0.0), y))
    pts.append((x_in, yb))                      # back, inner edge closes to the start
    pts = [(sx * x, y) for x, y in pts]
    return pts if sx > 0 else pts[::-1]


def lappets_part():
    """Striped lappets falling flush along the sides of the head, behind the ears, onto the shoulders."""
    L = []
    for sx in (1, -1):
        secs = [(z, lappet_section(xi, xo, yf, yb, sx)) for (z, xi, xo, yf, yb) in LAPPET_KEYS]
        loft = "loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in secs) + "])"
        L.append(f"osiris_lappets = {loft}" if sx > 0 else f"  | add({loft})")
    L.append(f"  | {MAT}")
    return "\n".join(L)


# ---------------------------------------------------------------- crown band (P6.7)
def band_part():
    z0, z1 = 33.62, 34.28
    off = 0.15
    secs = []
    for z in (z0, z1):
        _, a, bf, bb, yc = head_at(z)
        secs.append((z, section(a + off, bf + off, bb + off, yc, n=2.4, segs=40)))
    L = ["osiris_band = loft([" + ",".join(f"({f(z)},{lst2(p)})" for z, p in secs) + "])"]
    # geometric pattern: alternating squares and lozenges on the front
    pts_sq, pts_dm = [], []
    for k in range(-5, 6):
        x = k * 0.30
        _, a, bf, bb, yc = head_at(33.95)
        fy = front_y(a + off, bf + off, yc, x, n=2.4)
        if fy is None:
            continue
        (pts_sq if k % 2 == 0 else pts_dm).append((x, fy, 33.95))
    L.append(f"  | cut(box(0.17,0.10,0.17, at={lst3(pts_sq)}))")
    L.append(f"  | cut(box(0.15,0.10,0.15, at={lst3(pts_dm)}, rot=(0,45,0)))")
    L.append(f"  | move(0,0,{f(HEAD_DZ)})")
    L.append(f"  | {MAT}")
    return "\n".join(L)


# ---------------------------------------------------------------- white crown (P6.8)
CROWN_PROFILE = [(0.0, 34.12), (2.08, 34.12), (2.18, 34.45), (2.20, 35.00), (2.14, 35.60), (1.96, 36.25),
                 (1.66, 36.90), (1.30, 37.50), (0.96, 38.08), (0.72, 38.55), (0.60, 38.90), (0.0, 38.98)]


def crown_r(z):
    p = CROWN_PROFILE[1:-1]
    for i in range(len(p) - 1):
        if p[i][1] <= z <= p[i + 1][1]:
            t = (z - p[i][1]) / (p[i + 1][1] - p[i][1])
            return p[i][0] + (p[i + 1][0] - p[i][0]) * t
    return p[-1][0]


SY = 0.91  # crown depth scale (4.0 / 4.4)


CROWN_Z0 = 34.12 + HEAD_DZ
CROWN_K = 5.72 / 5.84   # slight vertical squash so the knob top stays <= 40.3


def crown_z(z_profile):
    return CROWN_Z0 + (z_profile - 34.12) * CROWN_K


def crown_part():
    loc = [(r, z - 34.12) for r, z in CROWN_PROFILE]
    L = [f"osiris_crown = revolve({lst2(loc)}, segs=40)",
         f"  | add(torus({f(crown_r(36.9))},0.13, at=(0,0,{f(36.90 - 34.12)})))",
         f"  | add(sphere(0.68, at=(0,0,{f(39.28 - 34.12)})))",
         f"  | scale(1,{SY},{f(CROWN_K)}) | move({f(CX)},{f(CY)},{f(CROWN_Z0)})"]
    # vertical crack on the shaft, slightly off the front axis
    ang = math.radians(12)
    path = []
    for k in range(8):
        z = 35.2 + 3.0 * k / 7
        r = crown_r(z)
        path.append((CX + r * math.sin(ang) + 0.04 * math.sin(k * 1.7), CY - r * math.cos(ang) * SY, crown_z(z)))
    L.append(f"  | cut(tube({lst3(path)}, r=0.014))")
    L.append(f"  | {MAT}")
    return "\n".join(L)


# ---------------------------------------------------------------- uraeus (P6.10)
def uraeus_part():
    yf = CY - crown_r(34.5) * SY  # crown front near the base
    hood = [(-0.32, 0.0), (-0.40, 0.35), (-0.36, 0.70), (-0.22, 0.95), (-0.10, 1.05), (0.10, 1.05), (0.22, 0.95),
            (0.36, 0.70), (0.40, 0.35), (0.32, 0.0), (0.12, -0.12), (-0.12, -0.12)]
    hood = [(x, 34.05 + z) for x, z in hood]
    L = [f"osiris_uraeus = extrude2d({lst2(hood)}, -0.08, 0.08) | rot(90,0,0) | move({f(CX)},{f(yf - 0.06)},0)"]
    L.append(f"  | add({ellipsoid(0.13, 0.17, 0.11, (CX, yf - 0.20, 35.25))})")
    # coiled body resting on the crown band (band front y ~8.32) and rising into the hood
    yb = 8.12
    body = [(CX, yf - 0.02, 34.20), (CX + 0.05, yb - 0.02, 34.02), (CX + 0.24, yb, 33.88),
            (CX + 0.05, yb - 0.02, 33.74), (CX - 0.25, yb, 33.82), (CX - 0.40, yb + 0.04, 34.00)]
    L.append(f"  | add(tube({lst3(body)}, r=0.10))")
    L.append(f"  | cut(box(0.06,0.10,0.55, at=({f(CX)},{f(yf - 0.15)},34.55)))")  # hood ventral groove
    L.append(f"  | move(0,0,{f(HEAD_DZ)})")
    L.append(f"  | {MAT}")
    return "\n".join(L)


# ---------------------------------------------------------------- ostrich plumes (P6.9)
def plume_outline():
    """Right plume outline in (x, z): inner edge up, curled tip outward, outer edge down."""
    inner = [(2.10, 34.60), (2.15, 35.80), (2.25, 37.00), (2.45, 38.20), (2.80, 39.30), (3.30, 40.20),
             (3.90, 40.75)]
    top = [(4.50, 40.85), (5.00, 40.65), (5.25, 40.25), (5.25, 39.75), (5.05, 39.45), (4.80, 39.45)]
    notch = [(4.70, 39.62), (4.60, 39.40)]
    outer = [(4.70, 38.60), (4.78, 37.60), (4.72, 36.50), (4.55, 35.50), (4.30, 34.60)]   # convex outer edge
    return inner + top + notch + outer


def inset(poly, d):
    """Crude inward offset (polygon assumed roughly convex locally): move each vertex toward the centroid
    along the bisector of its edges."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2
    sgn = 1 if area > 0 else -1
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        def nrm(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            l = math.hypot(dx, dy)
            return (-dy / l * sgn, dx / l * sgn)   # inward normal for CCW (sgn fixes CW)
        n1, n2 = nrm(p0, p1), nrm(p1, p2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = math.hypot(bx, by)
        cosh = (bx * n1[0] + by * n1[1]) / bl if bl > 1e-9 else 1
        k = d / max(cosh, 0.4)
        out.append((p1[0] + bx / bl * k, p1[1] + by / bl * k))
    return out


def hole_span(hole, z):
    xs = []
    n = len(hole)
    for i in range(n):
        a, b = hole[i], hole[(i + 1) % n]
        if (a[1] - z) * (b[1] - z) < 0:
            t = (z - a[1]) / (b[1] - a[1])
            xs.append(a[0] + (b[0] - a[0]) * t)
    xs.sort()
    return (xs[0], xs[-1]) if len(xs) >= 2 else None


def plumes_part():
    L = []
    poly = plume_outline()
    # hand-placed inset (~0.22) of the outline; keeps clear of the curl notch
    hole = [(2.32, 34.82), (2.36, 35.80), (2.46, 37.00), (2.65, 38.15), (2.98, 39.20), (3.43, 40.00), (3.95, 40.52),
            (4.48, 40.62), (4.88, 40.45), (5.03, 40.18), (4.90, 39.92), (4.50, 39.88), (4.42, 39.40),
            (4.50, 38.60), (4.57, 37.60), (4.51, 36.50), (4.34, 35.50), (4.08, 34.82)]
    for sx in (1, -1):
        P = [(sx * x, z) for x, z in poly]
        H = [(sx * x, z) for x, z in hole]
        if sx < 0:
            P, H = P[::-1], H[::-1]
        base = f"extrude2d({lst2(P)}, -0.30, 0.30) | rot(90,0,0) | move({f(CX)},{f(CY)},0)"
        rim = f"extrude2d({lst2(P)}, -0.40, 0.40, holes=[{lst2(H)}]) | rot(90,0,0) | move({f(CX)},{f(CY)},0)"
        # one part per side, swung back 22 deg about the crown axis (coplanar plates read as flat blades)
        if sx == -1:
            L.append(f"  | move(0,{f(-CY)},0) | rot(0,0,22) | move(0,{f(CY)},0)")
            L.append(f"  | {MAT}")
            L.append("")
        L.append(f"osiris_plumes{'_r' if sx < 0 else ''} = {base}")
        L.append(f"  | add({rim})")
        # ~25 barbs as slanted grooves on the front face
        cuts = []
        for k in range(25):
            z = 34.95 + k * (39.30 - 34.95) / 24
            span = hole_span([(x, zz) for x, zz in hole], z) if sx == 1 else hole_span([(-x, zz) for x, zz in H], z)
            if not span:
                continue
            x0, x1 = span
            w = (x1 - x0) * 0.92
            xc = sx * (x0 + x1) / 2
            cuts.append((xc, CY - 0.30, z, w))
        for (xc, y, z, w) in cuts:
            L.append(f"  | cut(box({f(w)},0.24,0.09, at=({f(xc)},{f(y)},{f(z)}), rot=(0,{-14*sx},0)))")  # 12 cm deep
    L.append(f"  | move(0,{f(-CY)},0) | rot(0,0,-22) | move(0,{f(CY)},0)")
    L.append(f"  | {MAT}")
    return "\n".join(L)


BLENDER_BODY = True
# face/ears (P6.4) from tools/blender_face.py (osiris_head.face.json -> gerado/osiris_head.glb, planar human head)
BLENDER_HEAD = True


def main():
    # Head group placement (volta 3): head, lappets, band and uraeus scaled +10% about the band top
    # (pivot y=10, z=34.68) and brought 1.0 m forward (-y) so the face sits near the chest plane (y~7);
    # crown and plumes only move forward (keeps the knob/plume tops <= 40.9); beard follows the chin.
    head_t = "  | move(0,-10,-34.68) | scale(1.1,1.1,1.1) | move(0,9.0,34.68)"
    fwd = "  | move(0,-1.0,0)"
    beard_t = "  | move(0,-1.75,-0.97)"  # -0.63 more: the MPFB chest swallowed the beard; -0.66: top under the chin ball of the planar face
    uraeus_t = head_t + " | move(0,0.2,0)"   # back onto the (unscaled) crown front

    def place(part, t):
        out = []
        for block in part.split("\n\n"):  # a generator may return several parts separated by a blank line
            lines = block.split("\n")
            out.append("\n".join(lines[:-1] + [t, lines[-1]]))  # transform before the final mat(...)
        return "\n\n".join(out)

    # torso and collar come from tools/blender_figure.py (osiris_body.body.json -> gerado/osiris_body.glb)
    body = [] if BLENDER_BODY else [torso_part(), collar_part()]
    # level-4 audit: the reference's head and atef are larger against the MPFB chest; the whole head group grows
    # 22% about the chin (0, 9, 30.5) and the plumes get thicker (they read as thin blades)
    G = " | move(0,-9,-30.5) | scale(1.22,1.22,1.22) | move(0,9,30.5)"
    thick = " | move(0,-9,0) | scale(1,2.0,1) | move(0,9,0)"
    head = [neck_part()] if BLENDER_HEAD else [place(head_part(), head_t + G)]
    parts = body + head + [place(beard_part(), beard_t + G),
             place(lappets_part(), G), place(band_part(), head_t + G), place(crown_part(), fwd + G),
             place(uraeus_part(), uraeus_t + G), place(plumes_part(), fwd + thick + G)]
    header = (
        "# osiris_bust (P6): colossal bust of Osiris with atef crown, on the pedestal slab (top z=20).\n"
        "# GENERATED by osiris_bust_gen.py (lofts, organic features, barbs, flakes); edit the generator, not by hand.\n"
        "# Global plan coordinates: axis (0,10), Sculta Z-up, front = -y.\n"
        "# Parts: torso+arms+erosion (P6.1/P6.2/P6.11), collar (P6.3), head/face/ears (P6.4), beard (P6.5),\n"
        "# hair lappets (P6.6), crown band (P6.7), white crown + crack (P6.8), plumes (P6.9), uraeus (P6.10).\n\n"
    )
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(header + "\n\n".join(parts) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
