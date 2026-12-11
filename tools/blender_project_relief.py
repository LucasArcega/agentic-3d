"""Blender step of tools/project_relief.py (run through it, not directly): displace meshes along their normals by
height maps projected from the model-sheet views.

  blender -b --python tools/blender_project_relief.py -- <piece>.project.json <work dir with <view>.npz>

Per part: import the .glb (Blender axes = Sculta axes), weld split vertices, refine every edge longer than `cell`,
then for each vertex and each view: weight = how much the surface faces that camera, zero when another part is in
the way (ray cast against all parts and the context meshes); the height is sampled where the vertex lands on that
view's image (spec "color": true also blends the views' colour into a vertex colour attribute, COLOR_0 of the .glb,
for fine detail geometry cannot carry) (near-orthographic camera with the sheet's pitch, model turned by the view's `turn`). The blended height
times `depth` moves the vertex along its normal. Edges sharper than `sharp_angle` stay sharp. Decimated to `max_tris`.
Prints one RELIEF line per part and view (vertices seen, share landing inside the reference figure) and "RELIEF done".
"""
import json
import math
import os
import re
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def repo(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def import_glb(path):
    """Import a .glb and return its mesh objects joined into one, transforms applied."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=repo(path))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    others = [o.name for o in new if o.type != "MESH"]  # names: join() frees the joined objects
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    # a second import of "sandstone" arrives as "sandstone.001": MaterialLibrary matches by name, so reuse the first
    for slot in obj.material_slots:
        m = re.fullmatch(r"(.+)\.\d{3}", slot.material.name) if slot.material else None
        if m and m.group(1) in bpy.data.materials:
            slot.material = bpy.data.materials[m.group(1)]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for name in others:
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name])
    return obj


def refine(obj, cell, face_cap):
    """Weld split vertices and cut every edge longer than cell (a few passes), keeping triangles."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(7):
        long_edges = [e for e in bm.edges if e.calc_length() > cell]
        if not long_edges or len(bm.faces) > face_cap:
            break
        bmesh.ops.subdivide_edges(bm, edges=long_edges, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def view_axes(view, pitch):
    """Camera right, up and forward in model space for a statue turned by view['turn'] degrees about Z."""
    t = -math.radians(view["turn"])  # rotate the camera the other way instead of the model
    c, s = math.cos(t), math.sin(t)

    def rz(v):
        return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])
    right = rz(np.array([1.0, 0.0, 0.0]))
    up = rz(np.array([0.0, math.sin(pitch), math.cos(pitch)]))
    fwd = rz(np.array([0.0, math.cos(pitch), -math.sin(pitch)]))
    return right, up, fwd


def bilinear(img, x, y):
    h, w = img.shape
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    return ((1 - fx) * (1 - fy) * img[y0, x0] + fx * (1 - fy) * img[y0, x0 + 1]
            + (1 - fx) * fy * img[y0 + 1, x0] + fx * fy * img[y0 + 1, x0 + 1])


def load_rgb(path):
    """Reference view as linear RGB, top row first (Blender stores pixels bottom-up, sRGB-encoded for a PNG)."""
    img = bpy.data.images.load(repo(path))
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    rgb = px.reshape(h, w, 4)[::-1, :, :3].astype(float)
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def box_blur(a, r):
    """Separable box blur of radius r pixels (edge-padded), numpy only."""
    for axis in (0, 1):
        pad = [(r, r) if ax == axis else (0, 0) for ax in (0, 1)]
        c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis)
        c = np.concatenate([np.zeros_like(np.take(c, [0], axis=axis)), c], axis=axis)
        n = a.shape[axis]
        a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), axis=axis) - np.take(c, range(0, n), axis=axis)) / (2 * r + 1)
    return a


def erode(mask, px):
    """Binary erosion by px pixels (square), numpy only."""
    return box_blur(mask.astype(float), px) > 0.999 if px > 0 else mask


def delight(rgb, mask, radius_px, amount):
    """Remove the sheet's painted lighting: divide by the low-frequency luminance inside the figure (3 box passes),
    keep the figure's mean brightness. amount 0 = untouched, 1 = fully flattened."""
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    m = mask.astype(float)
    num, den = lum * m, m
    for _ in range(3):
        num, den = box_blur(num, radius_px), box_blur(den, radius_px)
    low = num / np.maximum(den, 1e-3)
    mean = lum[mask].mean() if mask.any() else 1.0
    gain = (mean / np.maximum(low, 1e-3)) ** amount
    return rgb * np.clip(gain, 0.4, 2.5)[:, :, None]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    spec = json.load(open(argv[0], encoding="utf-8"))
    work = argv[1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ppm, pitch = spec["ppm"], spec.get("pitch", 0.0)
    focus = np.array(spec.get("focus", [0, 0, 0]), float)
    depth, cell = spec.get("depth", 0.05), spec.get("cell", 0.035)
    max_tris = spec.get("max_tris", 250000)
    maps = {v["name"]: np.load(os.path.join(work, v["name"] + ".npz")) for v in spec["views"]}

    parts = [(p, import_glb(p["in"])) for p in spec["parts"]]
    for _p, obj in parts:
        refine(obj, cell, 3 * max_tris)
    context = [import_glb(c) for c in spec.get("context", [])]
    # one occluder tree over everything (parts refined, before displacement)
    verts, polys = [], []
    for obj in [o for _p, o in parts] + context:
        base = len(verts)
        verts += [v.co.copy() for v in obj.data.vertices]
        polys += [[base + i for i in f.vertices] for f in obj.data.polygons]
    tree = BVHTree.FromPolygons(verts, polys)

    for p, obj in parts:
        me = obj.data
        n = len(me.vertices)
        co = np.empty(n * 3)
        no = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        me.vertices.foreach_get("normal", no)
        co, no = co.reshape(n, 3), no.reshape(n, 3)
        acc, wsum = np.zeros(n), np.zeros(n)
        paint = spec.get("color", False)  # also project the views' colour, as a vertex colour attribute
        cacc = np.zeros((n, 3))
        for v in spec["views"]:
            right, up, fwd = view_axes(v, pitch)
            hmap, mask = maps[v["name"]]["height"], maps[v["name"]]["mask"]
            ih, iw = hmap.shape
            facing = np.clip(-(no @ fwd), 0, 1)
            x = iw / 2 + ppm * ((co - focus) @ right)
            y = ih / 2 - ppm * ((co - focus) @ up)
            cand = np.where((facing > 0.15) & (x >= 0) & (x < iw - 1) & (y >= 0) & (y < ih - 1))[0]
            to_cam = Vector((-fwd).tolist())
            seen = np.zeros(n, bool)
            for i in cand:  # hidden behind something on the way to the camera?
                start = Vector((co[i] + no[i] * 0.01).tolist()) + to_cam * 0.01
                seen[i] = tree.ray_cast(start, to_cam)[0] is None
            w = np.where(seen, facing ** 2, 0.0)
            acc += w * bilinear(hmap, x, y)
            wsum += w
            if paint:
                rgb = raw = load_rgb(v["image"])
                if spec.get("delight", 0) > 0:
                    rgb = delight(rgb, mask, max(2, int(spec.get("delight_radius", 0.6) * ppm)), spec["delight"])
                # backdrop showing through a gap the mesh closes (between arm and body) passes the figure mask when it
                # is shaded: also drop every pixel whose colour is near the backdrop's (median of the image border)
                edge = np.concatenate([raw[0], raw[-1], raw[:, 0], raw[:, -1]])
                stone = np.abs(raw - np.median(edge, axis=0)).max(axis=2) > spec.get("color_bg_dist", 0.22)
                inner = erode(mask & stone, int(spec.get("color_margin", 3)))  # outline pixels carry the backdrop
                wc = np.where(seen & (bilinear(inner.astype(float), x, y) > 0.9), facing ** 4, 0.0)  # sharper blend
                for ch in range(3):
                    cacc[:, ch] += wc * bilinear(rgb[:, :, ch], x, y)
                cacc_w = cacc_w + wc if "cacc_w" in locals() else wc.copy()
            idx = np.where(seen)[0]
            share = float(bilinear(mask.astype(float), x[idx], y[idx]).mean()) if len(idx) else 0.0
            print(f"RELIEF {os.path.basename(p['out'])} view {v['name']}: {len(idx)} vertices seen, "
                  f"{share:.2f} inside the reference figure")
        # grazing-only vertices get little: weight by the best facing, not just the normalized blend
        d = depth * acc / np.maximum(wsum, 1e-6) * np.clip(wsum / 0.25, 0, 1)
        if spec.get("z_range"):
            z0, z1 = spec["z_range"]
            d *= (co[:, 2] >= z0) & (co[:, 2] <= z1)
        me.vertices.foreach_set("co", (co + no * d[:, None]).ravel())
        me.update()
        if paint:
            got = cacc_w > 1e-4
            col = np.ones((n, 4))
            col[got, :3] = cacc[got] / cacc_w[got, None]
            col[~got, :3] = col[got, :3].mean(axis=0) if got.any() else 0.5
            # vertices no view paints: spread the neighbours' colour along the mesh edges instead of a flat average
            ed = np.empty(len(me.edges) * 2, int)
            me.edges.foreach_get("vertices", ed)
            ed = ed.reshape(-1, 2)
            known = got.copy()
            for _ in range(60):
                if known.all():
                    break
                acc_c, cnt = np.zeros((n, 3)), np.zeros(n)
                for a_, b_ in ((0, 1), (1, 0)):
                    src = known[ed[:, a_]]
                    np.add.at(acc_c, ed[src, b_], col[ed[src, a_], :3])
                    np.add.at(cnt, ed[src, b_], 1)
                new = ~known & (cnt > 0)
                col[new, :3] = acc_c[new] / cnt[new, None]
                known |= new
            attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            attr.data.foreach_set("color", col.ravel())
            me.color_attributes.active_color = attr
            del cacc_w
            print(f"RELIEF {os.path.basename(p['out'])}: colour on {got.mean():.2f} of the vertices")
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        if len(me.polygons) > max_tris:
            m = obj.modifiers.new("dec", "DECIMATE")
            m.ratio = max_tris / len(me.polygons)
            bpy.ops.object.modifier_apply(modifier=m.name)
        for poly in me.polygons:
            poly.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(spec.get("sharp_angle", 50)))
        out = repo(p["out"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format="GLB", export_yup=True,
                                  export_apply=True, **({"export_vertex_color": "ACTIVE",
                                                         "export_all_vertex_colors": True} if paint else {}))
        print(f"RELIEF {os.path.basename(out)}: {len(me.polygons)} tris, displacement "
              f"{d.min():+.3f}..{d.max():+.3f} m")
    print("RELIEF done")


if __name__ == "__main__":
    main()
