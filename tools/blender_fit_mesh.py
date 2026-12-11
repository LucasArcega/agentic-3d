"""Fit an imported base mesh (tools/ai_mesh.py or a ready-made one) to the Sculta frame of a piece, in Blender, no window.

    blender -b --python tools/blender_fit_mesh.py -- <in.glb> <out.glb> --height=15.79 [--base=0] [--center=0.6,0]
                                                     [--mat=arenito] [--tris=200000] [--yaw=0] [--size=5.8,4.1]
                                                     [--conform=spans.json] [--conform_max=1.3]

Blender's Z-up frame after import is the Sculta frame (front = -y). The mesh is joined, turned by --yaw degrees
about z, scaled uniformly so its height is --height metres, its lowest point put at z = --base and the centre of
its x/y bounding box at --center. --size=x,y then stretches width and depth to those metres (a model sheet whose
views disagree: the generator settles on its own depth). --conform=<json from tools/sheet_spans.py> does that per
height instead: in each band the mesh extent in x and in y is mapped onto the sheet's extent (scale and offset,
smoothed over ~0.4 m of height, scale limited to 1/--conform_max..--conform_max), which is what lifts the silhouette
IoU of the profiles without fattening the body to the pedestal's box. --tris decimates (collapse) to a triangle budget. One material named --mat, so
MaterialLibrary.apply picks the surface in Godot. Prints "FIT <out> <tris> tris, bounds ...".
"""
import math
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
opt = dict(a[2:].split("=", 1) for a in argv[2:])
height, base = float(opt.get("height", 1)), float(opt.get("base", 0))
cx, cy = (float(v) for v in opt.get("center", "0,0").split(","))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in obs:
    o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
if len(obs) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = ob.data
me.transform(Matrix.Rotation(math.radians(float(opt.get("yaw", 0))), 4, "Z"))


def bounds():
    co = [v.co for v in me.vertices]
    return (Vector([min(c[i] for c in co) for i in range(3)]), Vector([max(c[i] for c in co) for i in range(3)]))


lo, hi = bounds()
k = height / (hi.z - lo.z)
me.transform(Matrix.Scale(k, 4))
lo, hi = bounds()
if "size" in opt:
    sx, sy = (float(v) for v in opt["size"].split(","))
    me.transform(Matrix.Diagonal((sx / (hi.x - lo.x), sy / (hi.y - lo.y), 1.0, 1.0)))
    lo, hi = bounds()
me.transform(Matrix.Translation((cx - (lo.x + hi.x) / 2, cy - (lo.y + hi.y) / 2, base - lo.z)))
if "conform" in opt:
    import json
    import numpy as np
    sp = json.load(open(opt["conform"], encoding="utf-8"))
    step, lim = sp["step"], float(opt.get("conform_max", 1.3))
    ref = np.array(sp["rows"])
    co = np.array([v.co[:] for v in me.vertices])
    zs = ref[:, 0]
    par = np.zeros((len(zs), 4))  # scale x, offset x, scale y, offset y
    for i, (z, x0, x1, y0, y1) in enumerate(ref):
        band = co[np.abs(co[:, 2] - z) <= step]
        if len(band) < 8:
            par[i] = (1, 0, 1, 0)
            continue
        for j, (a0, a1, ax) in enumerate(((x0, x1, 0), (y0, y1, 1))):
            m0, m1 = band[:, ax].min(), band[:, ax].max()
            k_ = float(np.clip((a1 - a0) / max(m1 - m0, 1e-3), 1 / lim, lim))
            par[i, 2 * j] = k_
            par[i, 2 * j + 1] = (a0 + a1) / 2 - k_ * (m0 + m1) / 2
    sig = 0.4 / step
    kern = np.exp(-0.5 * (np.arange(-int(3 * sig), int(3 * sig) + 1) / sig) ** 2)
    kern /= kern.sum()
    pad = len(kern) // 2
    par = np.stack([np.convolve(np.pad(par[:, c], pad, mode="edge"), kern, mode="valid") for c in range(4)], axis=1)
    p = np.stack([np.interp(co[:, 2], zs, par[:, c]) for c in range(4)], axis=1)
    co[:, 0] = co[:, 0] * p[:, 0] + p[:, 1]
    co[:, 1] = co[:, 1] * p[:, 2] + p[:, 3]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    print("CONFORM scale x %.2f..%.2f, y %.2f..%.2f" % (par[:, 0].min(), par[:, 0].max(), par[:, 2].min(), par[:, 2].max()))
if "tris" in opt:
    bpy.ops.object.modifier_add(type="TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier=ob.modifiers[-1].name)
    n = len(me.polygons)
    if n > int(opt["tris"]):
        mod = ob.modifiers.new("dec", "DECIMATE")
        mod.ratio = int(opt["tris"]) / n
        bpy.ops.object.modifier_apply(modifier=mod.name)
for p in me.polygons:
    p.use_smooth = True
me.materials.clear()
me.materials.append(bpy.data.materials.new(opt.get("mat", "arenito")))
ob.name = me.name = "fit"
lo, hi = bounds()
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True)
print("FIT", out, len(me.loop_triangles) if me.loop_triangles else len(me.polygons), "tris, bounds",
      [round(v, 2) for v in lo], [round(v, 2) for v in hi], "scale", round(k, 4))
