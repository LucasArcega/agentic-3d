"""Builds the Fractal Core models from contours traced on the 2000 px album cover (numpy, scipy, under a minute).

    python projetos/fractal_core/modelos/fractal_core_gen.py [core mantles blades shards lettering]

Every point is written as (cover pixel, depth) and unprojected through the cover camera, so each layer keeps its place
in the picture whatever depth it gets; moving the camera is what separates the layers.
World: origin at the light point of the core, 1 unit = 100 cover px at z = 0, +z towards the camera.
The hair strokes of the core come from the cover itself (class Strokes), so assets/external/fractal_core/cover.png must
exist to rebuild core.glb.
Outputs (gerado/): core.glb, mantles.glb, blades.glb, shards.glb, lettering.glb, veil.png and veil_far.png (light of the glass sheets)
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, gaussian_filter, map_coordinates, percentile_filter

COVER = Path(__file__).resolve().parents[3] / "assets/external/fractal_core/cover.png"
OUT = Path(__file__).resolve().parents[1] / "gerado"
AXIS, HORIZON = 1005.0, 975.0  # cover px of the light point (mirror axis and centre)
STROKE_CONTRAST = 1.6  # painted strokes against the local contrast of the cover
CAM = np.array([-0.05, -0.25, 27.475])  # 20 units tall at z = 0 with fov 40 (same numbers in fractal_core.gd)


def world(px, z):
    """Cover pixels (..., 2) + depth -> world point on the ray of that pixel."""
    px = np.asarray(px, float)
    z = np.broadcast_to(np.asarray(z, float), px.shape[:-1])
    flat = np.stack([(px[..., 0] - AXIS) / 100, (HORIZON - px[..., 1]) / 100, np.zeros(px.shape[:-1])], -1)
    t = (CAM[2] - z) / CAM[2]
    return CAM + (flat - CAM) * t[..., None]


def cover_px(pos):
    """World points -> cover pixels (inverse of world)."""
    t = CAM[2] / (CAM[2] - pos[:, 2])
    flat = CAM[:2] + (pos[:, :2] - CAM[:2]) * t[:, None]
    return np.stack([AXIS + flat[:, 0] * 100, HORIZON - flat[:, 1] * 100], -1)


def crop(points, dx, dy):
    return np.asarray(points, float) + [dx, dy]


def core_px(points):
    return crop(points, 360, 680)


def top_px(points):
    return crop(points, 400, 0)


def bottom_px(points):
    return crop(points, 400, 1200)


def mirrored(points):
    p = np.array(points, float)
    p[..., 0] = 2 * AXIS - p[..., 0]
    return p


def spline(points, n, closed=False):
    """Centripetal-free Catmull-Rom through the points, resampled by arc length."""
    p = np.asarray(points, float)
    if closed:
        p = np.vstack([p[-1], p, p[0], p[1]])
    else:
        p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, 24, endpoint=False)[:, None]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    out = np.vstack(out + [p[-2][None]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, out[:, k]) for k in range(2)], -1)


def funnel(px):
    """Depth of the tunnel that swallows the core: 0 at the rim, ~-11 at the light point."""
    r = np.hypot((px[..., 0] - AXIS) / 100, (px[..., 1] - HORIZON) / 85)
    return -11.0 * np.exp(-r / 0.95)


def radius(px):
    return np.hypot(px[..., 0] - AXIS, px[..., 1] - HORIZON) / 100


def fibres(u, v, across, seed, amp):
    """Strands that run along u: a few octaves of 1D noise across v, drifting slowly with u."""
    rng = np.random.default_rng(seed)
    out = np.zeros(np.broadcast(u, v).shape)
    for octave in range(3):
        f = across * 2**octave
        for _ in range(3):
            ph, k, drift, wob = rng.uniform(0, 6.28), rng.uniform(.75, 1.3), rng.uniform(-3, 3), rng.uniform(2, 5)
            out += np.sin(v * f * k * 6.28 + ph + drift * u + .9 * np.sin(u * wob * 3 + ph)) / 2**octave
    return out * amp / 5


BLOTS = [(667, 997, 20), (717, 929, 12)]  # spheres painted at the same place on both halves (cover px, radius): the mirror keeps them


def heal(half, x0, y0):
    """Fills the blots of a half image (rows, columns[, channels]) with what surrounds them."""
    rows, cols = np.mgrid[0:half.shape[0], 0:half.shape[1]]
    hole = np.zeros(half.shape[:2], bool)
    for x, y, r in BLOTS:
        hole |= np.hypot(cols + x0 - x, rows + y0 - y) < r
    if not hole.any():
        return half
    out = half.copy()
    keep = (~hole).astype(float)
    weight = np.maximum(gaussian_filter(keep, 7), 1e-6)
    for plane in (np.moveaxis(out, -1, 0) if out.ndim == 3 else [out]):  # views: edits land in out
        plane[hole] = (gaussian_filter(plane * keep, 7) / weight)[hole]
    return out


class Strokes:
    """Height map of the painted strokes over the core. The core is mirror-symmetric and the glass, blades and stray
    spheres in front of it are not: the darker of the two halves drops most of them. Averaging along the local stroke
    direction then drops the round spheres and leaves the hair."""
    X0, Y0, X1, Y1 = 480, 700, 1006, 1270

    def __init__(self, x0=X0, fine=.8, coarse=4.5, reach=7, fade=(.35, .95), rows=(Y0, Y1)):
        self.X0, self.fade = x0, fade
        self.Y0, self.Y1 = rows
        im = np.asarray(Image.open(COVER).convert("L"), float) / 255
        xs = np.arange(self.X0, self.X1)
        rows = im[self.Y0:self.Y1]
        half = heal(np.minimum(rows[:, xs], rows[:, int(2 * AXIS) + 1 - xs]), self.X0, self.Y0)
        band = gaussian_filter(half, fine) - gaussian_filter(half, coarse)
        self.contrast = np.sqrt(gaussian_filter(band**2, 16))
        band = np.clip(band / (self.contrast + .006), -2, 2)
        gy, gx = np.gradient(gaussian_filter(half, 1.2))
        weight = 1 / (gx**2 + gy**2 + 1e-4)  # strong outlines must not outvote the hair around them
        xx, yy, xy = (gaussian_filter(a * weight, 9) for a in (gx * gx, gy * gy, gx * gy))
        along = .5 * np.arctan2(2 * xy, xx - yy) + np.pi / 2
        c, k = np.cos(along), np.sin(along)
        iy, ix = np.mgrid[0:half.shape[0], 0:half.shape[1]].astype(float)
        total = np.zeros_like(band)
        for step in range(-reach, reach + 1):
            total += map_coordinates(band, [iy + k * step, ix + c * step], order=1, mode="nearest") * (1 - abs(step) / (reach + 1))
        total = gaussian_filter(total / (reach + 1), fine + .1)
        self.height = np.clip(total / total.std(), -2.2, 2.2)

    def __call__(self, px):
        x = AXIS - np.abs(px[..., 0] - AXIS)
        h = map_coordinates(self.height, [px[..., 1] - self.Y0, x - self.X0], order=1, mode="nearest")
        return h * np.clip((radius(px) - self.fade[0]) / (self.fade[1] - self.fade[0]), 0, 1)


class Paint(Strokes):
    """Vertex colour of the core: tone of the cover without the spheres and blades in front, plus the painted strokes."""

    def __init__(self, rows=(Strokes.Y0, Strokes.Y1)):
        super().__init__(370, .7, 3.2, 5, rows=rows)  # finer than the relief: colour carries the single hairs
        im = np.asarray(Image.open(COVER).convert("RGB"), float) / 255
        xs = np.arange(self.X0, self.X1)
        a = im[self.Y0:self.Y1][:, xs]
        b = im[self.Y0:self.Y1][:, int(2 * AXIS) + 1 - xs]
        half = heal(np.where((a.sum(-1) < b.sum(-1))[..., None], a, b), self.X0, self.Y0)
        # low percentile: bright dots on a dark ground vanish, broad light stays
        self.tone = np.stack([gaussian_filter(percentile_filter(half[..., k], 42, size=13), 2.5) for k in range(3)], -1)
        self.detail = self.height * self.contrast * STROKE_CONTRAST

    def colours(self, mesh):
        """RGBA in 0..1 (sRGB encoded) for a mesh tuple; faces turned away from the cover camera get a dim plain tone."""
        pos, nor = mesh[0], mesh[1]
        px = cover_px(pos)
        at = [px[:, 1] - self.Y0, AXIS - np.abs(px[:, 0] - AXIS) - self.X0]
        rgb = np.stack([map_coordinates(self.tone[..., k], at, order=1, mode="nearest") for k in range(3)], -1)
        view = CAM - pos
        front = smooth((nor * view).sum(1) / np.linalg.norm(view, axis=1), -.45, -.05)[:, None]
        front = front * smooth(px[:, 1], -40, 5)[:, None]  # above the cover there is nothing to read: plain tone
        rgb = rgb * (.6 + .4 * front) + map_coordinates(self.detail, at, order=1, mode="nearest")[:, None] * front
        return np.column_stack([np.clip(rgb, .01, 1), np.ones(len(pos))])


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- meshes ------------------------------------------------------------------------------------------------------

def normals_of(pos, tri):
    n = np.zeros_like(pos)
    f = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    for k in range(3):
        np.add.at(n, tri[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def grid_tris(nu, nv, flip=False, height=None):
    """height (nu, nv): each quad is cut along the diagonal that changes least, so a stroke that crosses the grid
    follows the triangle edges instead of turning into a saw."""
    i = np.arange((nu - 1) * nv).reshape(nu - 1, nv)[:, :-1].ravel()
    a, b, c, d = i, i + 1, i + nv, i + nv + 1
    if height is None:
        t = np.vstack([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])
    else:
        h = height.ravel()
        k = (np.abs(h[a] - h[d]) < np.abs(h[b] - h[c]))[:, None]
        t = np.vstack([np.where(k, np.stack([a, c, d], 1), np.stack([a, c, b], 1)),
                       np.where(k, np.stack([a, d, b], 1), np.stack([b, c, d], 1))])
    return t[:, ::-1] if flip else t


def facing(grid):
    """Smooth unit normals of a grid of points, turned towards the camera on average."""
    du, dv = np.gradient(grid, axis=0), np.gradient(grid, axis=1)
    n = np.cross(du, dv)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    # pinched ends have no area: borrow the neighbour's normal
    n[0], n[-1] = n[1], n[-2]
    return n if n[..., 2].mean() > 0 else -n


def shell(mid, thick, detail=None, closed=False):
    """Closed solid around a mid surface: front and back offset along the normal, meeting at the border."""
    nu, nv = mid.shape[:2]
    n = facing(mid)
    if closed:  # first and last row are the same line
        n[0] = n[-1] = (n[1] + n[-2]) / np.maximum(np.linalg.norm(n[1] + n[-2], axis=-1, keepdims=True), 1e-9)
    front = mid + n * thick[..., None]
    back = mid - n * thick[..., None]
    if detail is not None:
        front = front + n * detail[..., None]
    uv = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"), -1).reshape(-1, 2)
    g = np.cross(mid[1:, :-1] - mid[:-1, :-1], mid[:-1, 1:] - mid[:-1, :-1])
    flip = (g * n[:-1, :-1]).sum(-1).sum() < 0
    parts = []
    for surf, fl in ((front, flip), (back, not flip)):
        pos = surf.reshape(-1, 3)
        tri = grid_tris(nu, nv, fl, detail)
        parts.append((pos, normals_of(pos, tri), uv, tri))
    return join(parts)


def join(parts):
    base, out = 0, []
    for pos, nor, uv, tri in parts:
        out.append((pos, nor, uv, tri + base))
        base += len(pos)
    return tuple(np.concatenate([p[k] for p in out]) for k in range(4))


def patch(side_a, side_b, depth, thickness, nu=220, nv=120, detail=None, lip=.35, taper=False, bow=0.0):
    """Surface between two traced curves (u along them, v across); depth(px, u, v) in world units.
    taper: where the piece is narrow the depth profile flattens to its middle value, so the ends close to a point.
    bow: cover px the end of the piece (u = 1) arches vertically at the middle of v."""
    a, b = spline(side_a, nu), spline(side_b, nu)
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    w = .5 - .5 * np.cos(np.pi * v)  # denser towards the lips
    px = a[:, None] * (1 - w[..., None]) + b[:, None] * w[..., None]
    px[..., 1] += bow * u**3 * np.sin(np.pi * w)
    width = np.linalg.norm(a - b, axis=1)[:, None] / 100
    mid = world(px, depth(px, u, .5 + (w - .5) * np.minimum(1, width / .9)) if taper else depth(px, u, w))
    border = np.clip(4 * w * (1 - w), 0, 1)**lip * np.clip(u * 30, 0, 1)**.5 * np.clip((1 - u) * 30, 0, 1)**.5
    thick = thickness * border * np.minimum(1, width / .6)
    d = None if detail is None else detail(px, u, w) * np.clip(4 * w * (1 - w) * 3, 0, 1) * np.minimum(1, width / 1.5)
    return shell(mid, thick, d)


def ellipsoid(centre_px, z, rx, ry, rz, tilt=0.0, nu=40, nv=28):
    th, ph = np.meshgrid(np.linspace(0, 2 * np.pi, nu), np.linspace(0, np.pi, nv), indexing="ij")
    n = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], -1)
    s = (CAM[2] - z) / CAM[2] / 100
    p = n * [rx * s, ry * s, rz * s]
    c, k = np.cos(tilt), np.sin(tilt)
    p = np.stack([p[..., 0] * c - p[..., 1] * k, p[..., 0] * k + p[..., 1] * c, p[..., 2]], -1)
    pos = (world(np.array(centre_px, float), z) + p).reshape(-1, 3)
    tri = grid_tris(nu, nv)
    m = normals_of(pos, tri)
    centre = pos.mean(0)
    if ((pos - centre) * m).sum() < 0:
        tri, m = tri[:, ::-1], -m
    uv = np.stack([th / 6.283, ph / 3.1416], -1).reshape(-1, 2)
    return pos, m, uv, tri


def plate(poly_px, depths, thickness=.03, n=14):
    """Flat glass sheet from a convex-ish cover polygon. The plane is fitted to the corner depths.
    UV = place in veil.png, UV2.x = distance to the border in world units, so a shader can light the edges."""
    poly = np.asarray(poly_px, float)
    z = np.broadcast_to(np.asarray(depths, float), (len(poly),))
    pts = world(poly, z)
    c = pts.mean(0)
    m = np.linalg.svd(pts - c)[2][2]
    m = m if m[2] > 0 else -m
    # put each corner on the fitted plane without leaving its pixel ray
    ray = pts - CAM
    pts = CAM + ray * (((c - CAM) @ m) / (ray @ m))[:, None]
    # fan around the centroid, each slice split n x n (UV is a projection, so big triangles would bend the picture)
    i, j = np.array([(i, j) for i in range(n + 1) for j in range(n + 1 - i)]).T
    at = {(a, b): k for k, (a, b) in enumerate(zip(i.tolist(), j.tolist()))}
    tri = np.array([[at[a, b], at[a + 1, b], at[a, b + 1]] for a, b in at if a + b < n]
                   + [[at[a + 1, b], at[a + 1, b + 1], at[a, b + 1]] for a, b in at if a + b < n - 1])
    parts = []
    for p, q in zip(pts, np.roll(pts, -1, 0)):
        pos = c + (p - c) * (i / n)[:, None] + (q - c) * (j / n)[:, None]
        height = np.linalg.norm(np.cross(q - p, c - p)) / max(np.linalg.norm(q - p), 1e-9)
        edge = (1 - (i + j) / n) * height
        uv = np.column_stack([veil_uv(cover_px(pos)), edge, edge])
        ccw = np.cross(p - c, q - c) @ m > 0
        for side in (1, -1):
            parts.append((pos + m * side * thickness / 2, np.tile(m * side, (len(pos), 1)), uv,
                          tri if ccw == (side > 0) else tri[:, ::-1]))
    return join(parts)


def veil_uv(px):
    """Cover pixels -> UV in veil.png (left half of the cover, the right half reads it mirrored)."""
    return np.stack([(AXIS - np.abs(px[:, 0] - AXIS)) / (AXIS + 1), px[:, 1] / 2000], -1)


# --- glTF --------------------------------------------------------------------------------------------------------

MATERIALS = {  # name: (base colour, metallic, roughness, alpha)
    "fibre_skin": ((.52, .54, .57), .0, .55, 1), "fibre_dark": ((.20, .21, .23), .0, .6, 1),
    "mantle": ((.45, .5, .56), .0, .55, 1), "pearl": ((.62, .65, .69), .0, .3, 1),
    "glass_blade": ((.62, .63, .65), .0, .35, .30), "glass_shard": ((.50, .58, .68), .0, .3, .20),
    "veil_back": ((.1, .15, .2), .0, 1, .20),
    "brushed_steel": ((.78, .74, .70), .0, .3, 1),
}


PAINTED = ("fibre_skin", "fibre_dark", "pearl", "mantle")  # shared/materials/fibre.gdshader


def write_glb(name, parts):
    """parts: [(node name, material, mesh tuple[, RGBA per vertex])]. Materials of the shared fibre shader always get
    COLOR_0: alpha 0 tells the shader that the part has no paint (a missing attribute would read as white paint)."""
    blob, views, accessors, meshes, nodes = bytearray(), [], [], [], []
    used = sorted({m for _, m, *_ in parts})

    def add(array, target, kind, comp, bounds=False, unit=False):
        data = array.tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
        blob.extend(data + b"\0" * (-len(data) % 4))
        acc = {"bufferView": len(views) - 1, "componentType": comp, "count": len(array), "type": kind}
        if unit:
            acc["normalized"] = True
        if bounds:
            acc.update(min=array.min(0).tolist(), max=array.max(0).tolist())
        accessors.append(acc)
        return len(accessors) - 1

    tris = 0
    for node, mat, (pos, nor, uv, tri), *paint in parts:
        assert np.isfinite(pos).all() and np.isfinite(nor).all(), node
        tris += len(tri)
        prim = {"attributes": {"POSITION": add(pos.astype("<f4"), 34962, "VEC3", 5126, True),
                               "NORMAL": add(nor.astype("<f4"), 34962, "VEC3", 5126),
                               "TEXCOORD_0": add(uv[:, :2].astype("<f4"), 34962, "VEC2", 5126)},
                "indices": add(tri.astype("<u4").reshape(-1), 34963, "SCALAR", 5125), "material": used.index(mat)}
        if uv.shape[1] == 4:
            prim["attributes"]["TEXCOORD_1"] = add(uv[:, 2:].astype("<f4"), 34962, "VEC2", 5126)
        if mat in PAINTED:
            rgba = paint[0] if paint else np.zeros((len(pos), 4))
            prim["attributes"]["COLOR_0"] = add(np.round(rgba * 255).astype("u1"), 34962, "VEC4", 5121, unit=True)
        meshes.append({"name": node, "primitives": [prim]})
        nodes.append({"name": node, "mesh": len(meshes) - 1})
    mats = []
    for m in used:
        rgb, metal, rough, alpha = MATERIALS[m]
        mats.append({"name": m, "doubleSided": alpha < 1, "alphaMode": "BLEND" if alpha < 1 else "OPAQUE",
                     "pbrMetallicRoughness": {"baseColorFactor": [*rgb, alpha], "metallicFactor": metal,
                                              "roughnessFactor": rough}})
    doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes,
           "meshes": meshes, "materials": mats, "accessors": accessors, "bufferViews": views,
           "buffers": [{"byteLength": len(blob)}]}
    js = json.dumps(doc).encode()
    js += b" " * (-len(js) % 4)
    OUT.mkdir(exist_ok=True)
    with open(OUT / f"{name}.glb", "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(blob), 0x004E4942) + blob)
    print(f"{name}.glb: {len(parts)} parts, {tris} triangles")


# --- core (hero piece) ---------------------------------------------------------------------------------------------

# left half of the outline of the bowl
BOWL = np.array([[1005, 716], [950, 722], [900, 735], [848, 752], [820, 740], [790, 735], [740, 742], [690, 758],
                 [640, 777], [600, 800], [560, 828], [535, 860], [515, 880], [490, 902], [508, 926], [535, 942],
                 [546, 955], [542, 1000], [536, 1040], [530, 1080], [532, 1110], [550, 1145], [590, 1172],
                 [640, 1205], [690, 1225], [750, 1240], [810, 1238], [848, 1224], [900, 1240], [950, 1250],
                 [1005, 1253]], float)

BROW_A = [[846, 746], [800, 722], [730, 724], [650, 742], [560, 778], [470, 818], [408, 840], [384, 864]]

BROW_B = [[849, 753], [800, 738], [740, 745], [690, 761], [640, 779], [590, 806], [548, 838], [520, 872], [480, 893],
          [430, 893], [392, 880]]


def build_core():
    parts = []
    strokes = Strokes()
    # wings: two lobes that meet in a crease near the light; the crease dies out towards the outside, where the surface
    # dives into a vertical groove and climbs back to the rim
    top = [[1000, 971], [975, 940], [945, 908], [905, 892], [850, 870], [800, 847], [750, 823], [700, 813], [650, 815],
           [600, 826], [566, 850], [549, 882]]
    low = [[1000, 979], [972, 1012], [945, 1048], [900, 1088], [850, 1115], [805, 1143], [770, 1163], [725, 1172],
           [680, 1168], [636, 1151], [590, 1112], [550, 1062]]

    def wing_depth(px, u, v):
        x = AXIS - np.abs(px[..., 0] - AXIS)
        out = (AXIS - x) / 100
        near = np.minimum(1, radius(px) / 2.2)
        lobes = np.sin(2 * np.pi * v)**2 * near * (1 - .85 * smooth(out, 2.1, 3.7))
        lips = np.exp(-(v / .06)**2) + np.exp(-((1 - v) / .06)**2)
        groove = -1.25 * np.exp(-((x - 596) / 34)**2) * np.sin(np.pi * v)**.5
        return funnel(px) + .15 + .95 * lobes + .45 * np.sin(np.pi * v) * near + .22 * lips * near + groove

    def hair(amp, edge=.12):
        # not on the borders: there the map holds the painted outlines, not hair
        return lambda px, u, v: amp * strokes(px) * smooth(np.minimum(v, 1 - v), .02, edge) * (1 - .8 * smooth(u, .78, .95))

    for side, f in (("left", np.asarray), ("right", mirrored)):
        parts.append((f"wing_{side}", "fibre_skin", patch(f(top), f(low), wing_depth, .1, 330, 380, hair(.021))))

    # bowl: dark body behind the wings, rim rolled towards the camera
    outline = spline(np.vstack([BOWL, mirrored(BOWL[1:-1])[::-1]]), 361, closed=True)
    nt, ns = len(outline), 110
    s = np.linspace(0, 1, ns)[None, :]
    centre = np.array([AXIS, HORIZON])
    px = centre + (outline[:, None] - centre) * (1 - .985 * s[..., None])
    rim = np.exp(-((s - .03) / .05)**2)
    depth = np.sin(np.pi * np.clip(s * 1.15, 0, .5))**.7 * np.clip(radius(px) / 2, .75, 1)
    z = np.broadcast_to(funnel(px) - 2.6 * depth + .6 * rim - .2, px.shape[:-1])
    ang = np.linspace(0, 1, nt)[:, None]
    seam = np.clip(np.minimum(ang, 1 - ang) * 40, 0, 1)
    thick = np.broadcast_to(.14 * np.clip(s * 40, 0, 1)**.5 * np.clip((1 - s) * 7, .04, 1), z.shape)
    det = fibres(s, ang, 46, 7, .06) * np.clip(s * 8, 0, 1) * seam * np.clip((1 - s) * 5, 0, 1)
    parts.append(("bowl", "fibre_dark", shell(world(px, z), thick, np.broadcast_to(det, z.shape), closed=True)))

    # upper cap: fan from the light up to the arch of the rim; eye nested in it, eyelid folds around the eye
    def folds(px, eye, count):
        """Nested eyelids: sharp creases that open upwards, strongest beside and below the eye."""
        q = np.hypot((px[..., 0] - eye[0]) / 33, (px[..., 1] - eye[1]) / 50)
        t = np.clip((q - 1.05) / .33, 0, count)
        return -.16 * (1 - np.abs(2 * (t % 1) - 1))**2 * (1 - smooth(t, count - 1.2, count)) * (q > 1.05)

    eye_up, eye_low = np.array([1005, 776.]), np.array([1005, 1197.])
    upper = [[1000, 966], [988, 958], [965, 942], [945, 918], [925, 899], [893, 880], [860, 845], [838, 800],
             [836, 770], [848, 752]]

    def upper_depth(px, u, v):
        near = np.minimum(1, radius(px) / 1.7)
        q = np.hypot((px[..., 0] - eye_up[0]) / 48, (px[..., 1] - eye_up[1]) / 62)
        brow = -.75 * smooth(u, .6, .8) * (1 - .8 * smooth(u, .85, 1)) * (1 - np.exp(-q**2))  # dark recess under the arch
        sink = -1.1 * (np.exp(-(v / .09)**2) + np.exp(-((1 - v) / .09)**2)) * smooth(u, .3, .6) * (1 - smooth(u, .8, .97))
        return .5 * funnel(px) + 1.3 * np.sin(np.pi * v)**1.3 * near - .3 * np.exp(-q**2 * 1.2) + brow + sink + .1

    parts.append(("cap_upper", "fibre_skin",
                  patch(upper, mirrored(upper), upper_depth, .1, 250, 230,
                        lambda px, u, v: folds(px, eye_up, 4) * (1 - smooth(u, .84, .97)) + hair(.026)(px, u, v), bow=-34)))
    # lower cap: the fan ends in an overhanging lip; the eye sits behind it, in its own socket
    lower = [[1000, 985], [990, 992], [960, 1013], [938, 1050], [915, 1082], [872, 1108], [845, 1148], [850, 1188]]

    def lower_depth(px, u, v):
        near = np.minimum(1, radius(px) / 1.5)
        return .5 * funnel(px) + 1.2 * np.sin(np.pi * v)**.9 * near + .1 - .8 * (np.exp(-(v / .09)**2) + np.exp(-((1 - v) / .09)**2)) * smooth(u, .35, .6) * (1 - smooth(u, .85, 1))

    parts.append(("cap_lower", "fibre_skin",
                  patch(lower, mirrored(lower), lower_depth, .09, 200, 230, hair(.034, .3), bow=-41)))
    lid = np.array([[846, 1189], [900, 1160], [950, 1144], [1005, 1139]], float)
    foot = np.array([[846, 1196], [900, 1237], [950, 1248], [1005, 1251]], float)
    full = lambda c: np.vstack([c, mirrored(c[:-1])[::-1]])
    socket = lambda px, u, v: .1 + .55 * np.sin(np.pi * u) * v
    parts.append(("socket_lower", "fibre_skin", patch(full(lid), full(foot), socket, .08, 230, 130,
                                                      lambda px, u, v: folds(px, eye_low, 6) + .03 * strokes(px))))
    parts.append(("eye_upper", "pearl", ellipsoid(eye_up, .62, 32, 49, 34)))
    parts.append(("eye_lower", "pearl", ellipsoid(eye_low, .72, 32, 47, 34)))

    # brow horns: pale folds that leave the scallops and hang over the bowl

    def brow_depth(px, u, v):
        return .75 + 1.5 * np.sin(u * 2.4) + .45 * np.sin(np.pi * v) * np.clip(np.minimum(u, 1 - u) * 8, 0, 1) - .5 * u**3

    for side, a, b in (("left", BROW_A, BROW_B), ("right", mirrored(BROW_A), mirrored(BROW_B))):
        parts.append((f"brow_{side}", "fibre_skin",
                      patch(a, b, brow_depth, .2, 200, 70, lambda px, u, v: fibres(u, v, 7, 17, .04), taper=True)))
    paint = Paint()
    painted = []
    for name, mat, mesh in parts:
        rgba = paint.colours(mesh)
        if name == "bowl":  # behind the wings the cover shows the wings: keep only the rim, the inside is near black
            inside = smooth(np.tile(np.linspace(0, 1, ns), 2 * nt), .1, .24)[:, None]
            rgba[:, :3] = rgba[:, :3] * (1 - inside) + np.array([.13, .14, .16]) * inside
        if name == "cap_lower":  # it faces the key light more squarely than the wings
            rgba[:, :3] *= .8
        if name == "socket_lower":  # its corners would carry the light of the glass that passes behind the rim
            side = np.abs(cover_px(mesh[0])[:, 0] - AXIS)
            rgba[:, :3] *= 1 - .6 * smooth(side, 60, 115)[:, None]
        painted.append((name, mat, mesh, rgba))
    write_glb("core", painted)


# --- mantles: hood at the top, drape at the bottom ---------------------------------------------------------------------

RIDGE = bottom_px([[605, 262], [560, 298], [500, 335], [400, 385], [280, 405], [150, 420], [70, 452], [42, 488]])
LIP = bottom_px([[605, 362], [560, 372], [500, 412], [420, 460], [300, 492], [200, 482], [110, 476], [46, 498]])
UNDER = bottom_px([[605, 392], [560, 420], [500, 470], [430, 512], [320, 546], [210, 540], [120, 516], [50, 502]])
HOOD_A = top_px([[600, -330], [430, -300], [260, -190], [150, -40], [100, 110], [86, 215], [112, 272]])
HOOD_B = top_px([[600, -60], [480, -40], [372, -30], [318, 20], [262, 92], [190, 146], [118, 274]])
FOLD_A = top_px([[600, -50], [480, -30], [372, -20], [318, 26], [262, 98], [190, 150], [116, 274]])
FOLD_B = top_px([[600, 60], [520, 36], [452, 66], [380, 116], [280, 164], [200, 196], [122, 276]])

BEANS = {  # centre in cover px, depth, radii in px, tilt
    "bean_low": ([920, 103], -.6, (38, 24, 18), .15), "bean_top": ([945, 20], -.2, (62, 32, 26), .35),
    "pebble_a": ([602, 1960], .6, (42, 32, 26), -.5), "pebble_b": ([550, 1985], .9, (46, 32, 28), -.4)}


def build_mantles():
    parts = []
    top, foot = (0, 330), (1400, 2000)  # rows of the cover
    relief = {k: Strokes(370, rows=k) for k in (top, foot)}
    paint = {k: Paint(k) for k in (top, foot)}
    # drape ("moustache"): pale upper face and black underside
    drape = lambda px, u, v: .2 + 1.5 * np.sin(np.pi * (.15 + .7 * u)) + 1.5 * v
    tuck = lambda px, u, v: .2 + 1.5 * np.sin(np.pi * (.15 + .7 * u)) + 1.5 - 2.6 * v
    # hood: only its lower lobes enter the cover; it goes on above the frame
    hood = lambda px, u, v: -1.2 + 2.0 * np.sin(np.pi * v * .8 + .3) + 1.2 * u
    fold = lambda px, u, v: .3 + 1.2 * u - 2.4 * v + .5 * np.sin(np.pi * v)
    for name, mat, a, b, depth, t in (("drape", "mantle", RIDGE, LIP, drape, .16),
                                      ("drape_under", "fibre_dark", LIP, UNDER, tuck, .12),
                                      ("hood", "mantle", HOOD_A, HOOD_B, hood, .2),
                                      ("hood_under", "fibre_dark", FOLD_A, FOLD_B, fold, .16)):
        rows = foot if name.startswith("drape") else top
        hair = lambda px, u, v, r=relief[rows]: fibres(u, v, 9, 23, .025) + .016 * r(px) * smooth(px[..., 1], 0, 20)
        for side, f in (("left", np.asarray), ("right", mirrored)):
            mesh = patch(f(a), f(b), depth, t, 300, 130, hair, taper=True)
            rgba = paint[rows].colours(mesh)
            rgba[:, :3] = np.minimum(rgba[:, :3] * (1.7 if rows == top else .92), 1)  # the key light hardly reaches the hood
            parts.append((f"{name}_{side}", mat, mesh, rgba))
    # beans of the hood and pebbles at the foot
    for name, (c, z, r, tilt) in BEANS.items():
        c = np.array(c, float)
        for side, at, lean in (("left", c, tilt), ("right", mirrored(c), -tilt)):
            mesh = ellipsoid(at, z, *r, lean)
            parts.append((f"{name}_{side}", "pearl", mesh, paint[top if c[1] < 1000 else foot].colours(mesh)))
    write_glb("mantles", parts)


# --- glass ---------------------------------------------------------------------------------------------------------

def build_blades():
    """The spiral that breaks the symmetry. Contours in px of the 1300 px preview (x 2000/1300)."""
    k = 2000 / 1300
    blades = [  # outer edge, inner edge (tip to tip)
        ([[305, 188], [235, 290], [190, 370], [176, 440], [238, 588]], [[305, 188], [268, 330], [236, 440], [234, 520], [238, 588]]),
        ([[445, 212], [370, 270], [318, 340], [303, 385], [350, 556]], [[445, 212], [398, 310], [356, 415], [345, 490], [350, 556]]),
        ([[78, 608], [98, 710], [140, 798], [220, 860], [312, 906]], [[78, 608], [140, 700], [215, 762], [262, 830], [312, 906]]),
        ([[186, 590], [190, 672], [224, 744], [280, 800], [346, 832]], [[186, 590], [222, 640], [262, 700], [298, 770], [346, 832]]),
        ([[150, 1008], [225, 1052], [300, 1068], [370, 1070], [440, 1062]], [[150, 1008], [225, 1030], [300, 1040], [370, 1052], [440, 1062]]),
        ([[570, 362], [690, 285], [850, 262], [1000, 286], [1110, 370], [1188, 500]], [[570, 362], [700, 318], [860, 292], [980, 318], [1085, 392], [1188, 500]]),
        ([[1184, 872], [1180, 740], [1130, 610], [1060, 505], [960, 432]], [[1184, 872], [1150, 740], [1092, 630], [1025, 530], [960, 432]]),
        ([[975, 1150], [1062, 1040], [1098, 930], [1100, 860], [1040, 690]], [[975, 1150], [1028, 1030], [1056, 930], [1066, 850], [1040, 690]]),
        ([[408, 470], [440, 390], [560, 280], [720, 160], [965, 92]], [[408, 470], [470, 390], [600, 270], [740, 190], [965, 92]]),
        ([[548, 440], [640, 395], [760, 380], [860, 410], [985, 520]], [[548, 440], [650, 420], [760, 408], [850, 440], [985, 520]]),
        ([[438, 936], [500, 962], [556, 970], [610, 950], [652, 926]], [[438, 936], [500, 938], [556, 942], [610, 938], [652, 926]]),
        ([[782, 690], [778, 735], [745, 770], [700, 802]], [[782, 690], [762, 735], [735, 762], [700, 802]]),
        ([[842, 700], [852, 760], [836, 800], [812, 838]], [[842, 700], [830, 755], [820, 795], [812, 838]]),
        ([[410, 600], [418, 640], [440, 672], [480, 700]], [[410, 600], [436, 636], [456, 668], [480, 700]]),
        ([[905, 520], [958, 600], [972, 690], [940, 780]], [[905, 520], [938, 600], [946, 690], [940, 780]]),
    ]
    parts = []
    for i, (a, b) in enumerate(blades):
        a, b = np.array(a, float) * k, np.array(b, float) * k
        z0 = 2.4 + 1.1 * np.sin(i * 2.4)
        # screw: each blade enters deep and leaves close to the camera
        depth = lambda px, u, v, z0=z0: z0 + 2.4 * (u - .5) + .9 * (v - .5)
        pos, nor, uv, tri = patch(a, b, depth, .035, 90, 16, lip=.5, taper=True)
        wide = np.linalg.norm(spline(a, 90) - spline(b, 90), axis=1) / 100
        across = .5 - .5 * np.cos(np.pi * uv[:, 1])
        edge = np.minimum(across, 1 - across) * np.interp(uv[:, 0], np.linspace(0, 1, 90), wide)
        parts.append((f"blade_{i:02d}", "glass_blade", (pos, nor, np.column_stack([uv, edge, edge]), tri)))
    write_glb("blades", parts)


FAR_SHARE = .25  # part of the light that the far veil keeps behind the sheets


def write_veil(polygons):
    """veil.png: light of the background of the cover, left half. The sheets are additive, so each pixel is divided by
    the number of sheets on it: seen from the cover camera they add up to the painting, from elsewhere they separate.
    Core, mantles and lettering are painted out with what surrounds them.
    veil_far.png: the same light out of focus, for the far veil; sharp shapes there would read as a poster."""
    im = np.asarray(Image.open(COVER).convert("RGB"), float) / 255
    width = int(AXIS) + 1
    xs = np.arange(width)
    a, b = im[:, xs], im[:, np.minimum(int(2 * AXIS) + 1 - xs, 1999)]
    half = np.where((a.sum(-1) < b.sum(-1))[..., None], a, b)  # drops blades and stray spheres
    half[:, :12] = a[:, :12]

    def mask(poly):
        m = Image.new("L", (width, 2000))
        ImageDraw.Draw(m).polygon([tuple(q) for q in np.asarray(poly, float).tolist()], fill=1)
        return np.asarray(m, bool)

    core = mask(BOWL) | mask(np.vstack([BROW_A, BROW_B[::-1]]))
    solid = core.copy()
    for one, two in ((RIDGE, LIP), (LIP, UNDER), (HOOD_A, HOOD_B), (FOLD_A, FOLD_B)):
        solid |= mask(np.vstack([one, two[::-1]]))
    rows, cols = np.mgrid[0:2000, 0:width]
    for c, _, (rx, ry, _), _ in BEANS.values():
        solid |= np.hypot((cols - c[0]) / (rx + 14), (rows - c[1]) / (ry + 14)) < 1
    lum = half.mean(-1)
    for y0, y1, x0 in ((160, 302, 596), (1755, 1836, 648)):  # lettering: brighter than what is around it
        box = np.zeros_like(solid)
        box[y0:y1, x0:] = True
        base = np.zeros_like(lum)
        base[y0:y1, x0:] = percentile_filter(lum[y0:y1, x0:], 25, size=61)
        solid |= binary_dilation(box & (lum > base + .05), iterations=6)
    solid = binary_dilation(solid, iterations=5)
    light = np.where(solid[..., None], 0, half**2.2)
    seen = (~solid).astype(float)
    for sigma in (6, 20, 60, 160):
        w = gaussian_filter(seen, sigma)
        fill = np.stack([gaussian_filter(light[..., k], sigma) for k in range(3)], -1) / np.maximum(w, 1e-6)[..., None]
        use = (seen == 0) & (w > .08)
        light[use] = fill[use]
        seen[use] = 1
    blur = lambda im, sigma: np.stack([gaussian_filter(im[..., k], sigma, mode="nearest") for k in range(3)], -1)
    count = sum(mask(p).astype(float) for p in polygons)
    alone = gaussian_filter(((count == 0) & ~solid).astype(float), 8)[..., None]  # places no sheet covers
    far = blur(light, 34) * FAR_SHARE * (1 - alone) + blur(light, 5) * alone
    light = np.maximum(light - far, 0) * (1 - gaussian_filter(core.astype(float), 1)[..., None])  # not through the core
    noise = np.random.default_rng(3).uniform(-.5, .5, count.shape)[..., None]  # dither: the darks span a few codes
    OUT.mkdir(exist_ok=True)
    for name, image in (("veil", light / np.maximum(count, 1)[..., None]), ("veil_far", far)):
        code = np.clip(image, 0, 1)**(1 / 2.2) * 255 + noise
        Image.fromarray(np.clip(np.round(code), 0, 255).astype("u1")).save(OUT / f"{name}.png")


def build_shards():
    """Glass sheets, traced on the left half and mirrored; depths per corner tilt them."""
    T, B = top_px, bottom_px
    sheets = [
        ("roof", T([[605, 135], [100, 385], [180, 515], [605, 250]]), [-1, -3.2, -3.2, -1]),
        ("diamond", T([[605, 235], [180, 510], [470, 780], [605, 690]]), [-2.2, -3.6, -2.6, -2.2]),
        ("gable", T([[605, 455], [460, 545], [605, 690]]), [-.8, -2, -.8]),
        ("side_wall", T([[100, 385], [100, 700], [360, 700], [240, 570]]), [-4, -4, -3.4, -3.4]),
        ("chevron", T([[605, 540], [240, 690], [330, 740], [605, 690]]), [-1.6, -3, -3, -1.6]),
        ("wedge", np.array([[80, 940], [560, 940], [160, 640]]), [-6.5, -5.5, -7]),
        ("wing_low", np.array([[270, 940], [560, 1190], [560, 700]]), [-5, -4.4, -4.6]),
        ("skirt", B([[605, 62], [0, 355], [180, 315], [605, 200]]), [-.6, -3, -2.6, -.6]),
        ("skirt_back", B([[180, 20], [180, 318], [430, 200], [430, 40]]), [-3.4, -3.4, -2.6, -2.6]),
        ("tooth", B([[605, 75], [505, 140], [560, 225], [605, 250]]), [.6, -.5, 0, .6]),
        ("spread", B([[605, 265], [0, 355], [110, 405], [400, 385]]), [-1.6, -3.4, -3.4, -2.2]),
        ("throat", B([[605, 505], [440, 505], [605, 620]]), [-1, -2.4, -1]),
        ("chin", B([[605, 700], [530, 672], [480, 712], [605, 790]]), [1, .2, .2, 1]),
        ("jaw", B([[65, 505], [180, 690], [330, 800], [300, 660]]), [-2, -1.6, -1.2, -2]),
        ("far_roof", np.array([[240, 165], [520, 105], [600, -80], [60, -60]]), [-8, -7, -6.4, -8]),
        ("far_foot", np.array([[205, 1690], [420, 1500], [560, 1840], [470, 1800]]), [-7, -6, -6, -7]),
        ("curtain_top", T([[430, 260], [430, 690], [560, 690], [560, 200]]), [-5, -4.6, -4.6, -5]),
        ("curtain_low", B([[310, 30], [310, 390], [440, 370], [440, 20]]), [-4.4, -4.6, -4.6, -4.4]),
    ]
    write_veil([poly for _, poly, _ in sheets])
    # what no sheet covers hangs on one far veil, so the dark still has depth
    half = np.array([[AXIS, 0], [0, 0], [0, 2000], [AXIS, 2000]])
    parts = [("far_left", "veil_back", plate(half, -9.5, n=30)), ("far_right", "veil_back", plate(mirrored(half), -9.5, n=30))]
    for name, poly, z in sheets:
        parts.append((f"{name}_left", "glass_shard", plate(poly, z)))
        parts.append((f"{name}_right", "glass_shard", plate(mirrored(poly), z)))
    write_glb("shards", parts)


# --- lettering -------------------------------------------------------------------------------------------------------

def arc(cx, cy, r, a0, a1, n=7):
    t = np.radians(np.linspace(a0, a1, n))
    return [[cx + r * np.cos(a), cy + r * np.sin(a)] for a in t]


# strokes in a cell of width .5 and height 1 (y up), condensed round-cornered capitals
R = .16
GLYPHS = {
    "F": [[[.5, 1], [.04, 1], [.04, 0]], [[.04, .54], [.36, .54]]],
    "R": [[[0, 0], [0, 1], *arc(.34, .84, R, 90, 0), *arc(.34, .66, R, 0, -90), [0, .5]], [[.3, .5], [.5, 0]]],
    "A": [[[0, 0], [.25, 1], [.5, 0]]],
    "C": [[[.5, .74], *arc(.34, .84, R, 0, 90), *arc(.16, .84, R, 90, 180), *arc(.16, .16, R, 180, 270), *arc(.34, .16, R, 270, 360), [.5, .3]]],
    "T": [[[0, 1], [.5, 1]], [[.25, 1], [.25, 0]]],
    "L": [[[0, 1], [0, 0], [.46, 0]]],
    "O": [[[0, .5], *arc(.16, .84, R, 180, 90), *arc(.34, .84, R, 90, 0), *arc(.34, .16, R, 0, -90), *arc(.16, .16, R, 270, 180), [0, .5]]],
    "E": [[[.5, 1], [.04, 1], [.04, 0], [.5, 0]], [[.04, .54], [.36, .54]]],
    "P": [[[0, 0], [0, 1], *arc(.34, .84, R, 90, 0), *arc(.34, .62, R, 0, -90), [0, .46]]],
    "S": [[[.5, .76], *arc(.34, .84, R, 0, 90), *arc(.16, .84, R, 90, 180), *arc(.16, .66, R, 180, 230, 4), *arc(.34, .34, R, 50, 0, 4), *arc(.34, .16, R, 0, -90), *arc(.16, .16, R, 270, 180), [0, .24]]],
    "M": [[[0, 0], [0, 1], [.25, .45], [.5, 1], [.5, 0]]],
}


def stroke(points, width, depth):
    """Ridge-shaped bar along a polyline (local units): bevelled like the chiselled lettering of the cover."""
    p = np.array(points, float)
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-4]
    p = p[keep]
    d = np.diff(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    t = np.vstack([d[0], d[:-1] + d[1:], d[-1]])
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    cosine = np.r_[1, np.maximum((t[1:-1] * d[1:]).sum(1), .55), 1]
    n = n * (width / 2 / cosine)[:, None]
    profile = [(-1, 0), (-1, .45), (-.35, 1), (.35, 1), (1, .45), (1, 0)]
    quads = []
    ring = [np.column_stack([p + n * a, np.full(len(p), depth * b)]) for a, b in profile]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        for i in range(len(p) - 1):
            quads.append([a[i], a[i + 1], b[i + 1], b[i]])
    caps = [[r[0] for r in ring], [r[-1] for r in ring][::-1]]
    return quads, caps


def text_mesh(text, x0, x1, y_top, y_base, z, advance, width, depth):
    """text between cover px x0..x1; advance = letter pitch in cell widths."""
    height = y_base - y_top
    pitch = (x1 - x0 - .5 * height * advance[0]) / (len(text) - 1)
    s = (CAM[2] - z) / CAM[2] / 100
    pos, nor, tri = [], [], []

    def polygon(q):
        q = np.array(q)
        m = np.cross(q[1] - q[0], q[2] - q[0])
        l = np.linalg.norm(m)
        if l < 1e-12:
            return
        b = len(pos)
        pos.extend(q)
        nor.extend([m / l] * len(q))
        tri.extend([[b, b + i, b + i + 1] for i in range(1, len(q) - 1)])

    for i, ch in enumerate(text):
        if ch == " ":
            continue
        for line in GLYPHS[ch]:
            local = np.array(line, float) * [height * advance[0], height]
            quads, caps = stroke(local, width, depth)
            origin = np.array([x0 + pitch * i, y_base])
            for q in quads + caps:
                w = [[*world(np.array([origin[0] + c[0], origin[1] - c[1]]), z)[:2], z + c[2] * s] for c in q]
                polygon(w[::-1])
    pos, nor, tri = np.array(pos), np.array(nor), np.array(tri)
    # polygons were emitted with one winding; make the lit side (largest +z area) face the camera
    if nor[np.argmax(pos[:, 2])][2] < 0:
        nor, tri = -nor, tri[:, ::-1]
    return pos, nor, np.zeros((len(pos), 2)), tri


def build_lettering():
    write_glb("lettering", [
        ("title", "brushed_steel", text_mesh("FRACTAL CORE", 606, 1398, 172, 290, 5.4, (.62, 1), 13, 16)),
        ("subtitle", "brushed_steel", text_mesh("POST MORTEM", 658, 1350, 1766, 1824, 4.4, (.7, 1), 9, 7))])


if __name__ == "__main__":
    BUILDERS = {"core": build_core, "mantles": build_mantles, "blades": build_blades, "shards": build_shards,
                "lettering": build_lettering}
    for model in sys.argv[1:] or BUILDERS:
        BUILDERS[model]()
