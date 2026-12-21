"""Statue head from a human base head (Blender Studio Human Base Meshes, CC0), fitted to plan landmarks, no window.

Run (Blender 4.5+):
  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup --disable-autoexec \
      --python tools/blender_face.py -- projetos/<p>/modelos/<figure>_head.face.json [--preview out.png] [--measure]

--measure prints the source head's midline profile (z -> most forward y) and widths, in source units, to pick the
src landmarks once. The spec (JSON) gives, in global Sculta coordinates (m, Z-up, front = -y; Blender uses the same):
  out          glb path relative to the repo root, e.g. projetos/divine_triad/gerado/osiris_head.glb
  source       {"blend": "assets/external/human_base_meshes/.../human_base_meshes_bundle.blend",
                "object": "Head - Planar", "level": 5}   Multires level to bake (the planes live in the top levels)
  src          source landmarks (source units, from --measure): {"chin_z", "brow_z", "nose_tip": [y, z], "cx"}
  dst          target landmarks: {"chin_z", "brow_z", "nose_tip_y", "x"}; the vertical scale maps chin -> brow
  aspect       [ax, ay] horizontal and depth scale relative to the vertical one (Egyptian faces are broad: ax > 1)
  cut_above    drop faces above this z (hidden under a crown band); cut_behind: drop faces behind this y
  smooth       [iterations, factor] Laplacian relax after baking: softens the stated planes into stone (0 = keep)
  sculpt       bx_sculpt operations in target coordinates, applied after the fit (scenario-blender-sculpting skill):
               [{"brush": "crease", "path": [[x,y,z], ...], "radius": r, "strength": s, "mirror": true}, ...]
               brushes: draw, inflate, clay, layer, flatten, fill, scrape, pinch, crease, smooth, grab ("delta", x mirrored);
               points as "path" [[x,y,z]...] or "front" [[x,z]...] (ray from the front onto the surface); "height" (m)
  max_tris     decimate to at most this many triangles (planes survive collapse decimation)
  material     material name for MaterialLibrary (default "sandstone")
  preview_cam  {"yaw", "pitch", "dist", "lens", "target", "res"} Workbench preview (front 3/4 by default)
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_SCRIPTS = os.path.join(ROOT, ".claude", "skills", "scenario-blender-sculpting", "scripts")


def repo(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"spec": a[0], "preview": None, "measure": False}
    i = 1
    while i < len(a):
        if a[i] == "--preview":
            opt["preview"] = a[i + 1]; i += 2
        elif a[i] == "--measure":
            opt["measure"] = True; i += 1
        else:
            raise SystemExit("unknown argument " + a[i])
    return opt


def load_source(src):
    """Append the source object and bake its Multires at the requested level into a plain mesh object."""
    path = repo(src["blend"])
    with bpy.data.libraries.load(path, link=False) as (data_from, data_to):
        if src["object"] not in data_from.objects:
            raise SystemExit("object %r not in %s" % (src["object"], path))
        data_to.objects = [src["object"]]
    ob = data_to.objects[0]
    bpy.context.scene.collection.objects.link(ob)
    for m in ob.modifiers:
        if m.type == "MULTIRES":
            m.levels = m.render_levels = min(src.get("level", m.total_levels), m.total_levels)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_world)
    out = bpy.data.objects.new("head", me)
    bpy.context.scene.collection.objects.link(out)
    bpy.data.objects.remove(ob)
    return out


def measure(ob):
    vs = [v.co for v in ob.data.vertices]
    lo = [min(v[i] for v in vs) for i in range(3)]
    hi = [max(v[i] for v in vs) for i in range(3)]
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    print("MEASURE box", [round(x, 4) for x in lo], [round(x, 4) for x in hi], "cx", round(cx, 4))
    n = 45
    step = (hi[2] - lo[2]) / n
    prof = {}
    for v in vs:
        if abs(v.x - cx) < 0.007 * (hi[0] - lo[0]) and v.y < cy:
            k = int((v.z - lo[2]) / step)
            prof[k] = min(prof.get(k, 1e9), v.y)
    for k in sorted(prof):
        band = [v.x for v in vs if lo[2] + k * step <= v.z < lo[2] + (k + 1) * step]
        print("MEASURE z %.4f  front_y %.4f  width %.4f" % (lo[2] + k * step, prof[k], max(band) - min(band)))


def fit(ob, spec):
    s, d = spec["src"], spec["dst"]
    k = (d["brow_z"] - d["chin_z"]) / (s["brow_z"] - s["chin_z"])
    ax, ay = spec.get("aspect", [1.0, 1.0])
    sx, sy, sz = k * ax, k * ay, k
    for v in ob.data.vertices:
        v.co = Vector(((v.co.x - s["cx"]) * sx + d.get("x", 0.0),
                       (v.co.y - s["nose_tip"][0]) * sy + d["nose_tip_y"],
                       (v.co.z - s["chin_z"]) * sz + d["chin_z"]))
    print("FIT scale %.3f x %.3f x %.3f" % (sx, sy, sz))


def cut(ob, spec):
    za, yb = spec.get("cut_above"), spec.get("cut_behind")
    if za is None and yb is None:
        return
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    drop = [f for f in bm.faces
            if (za is not None and f.calc_center_median().z > za) or (yb is not None and f.calc_center_median().y > yb)]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def smooth(ob, spec):
    it, fac = spec.get("smooth", [0, 0.5])
    if not it:
        return
    m = ob.modifiers.new("relax", "LAPLACIANSMOOTH")
    m.iterations, m.lambda_factor, m.use_volume_preserve = int(it), float(fac), True
    apply_all(ob)


def sculpt(ob, spec):
    ops = spec.get("sculpt", [])
    if not ops:
        return
    sys.path.insert(0, SKILL_SCRIPTS)
    import bx_sculpt as S  # noqa: E402  (third-party, MIT: .claude/skills/scenario-blender-sculpting)
    sc = S.Sculptor(ob, symmetry_x=False)
    for op in ops:
        if "front" in op:  # [[x, z], ...] projected onto the surface from the front (-y)
            path = []
            for x, z in op["front"]:
                hit = sc.surface_point(origin=(x, -1000.0, z), direction=(0, 1, 0))
                if hit is not None:
                    path.append(list(hit))
        else:
            path = op["path"]
        paths = [path]
        if op.get("mirror"):
            paths.append([[-p[0], p[1], p[2]] for p in path])
        for path in paths:
            if not path:
                continue
            pts = [Vector(p) for p in path]
            mx = -1.0 if path is not paths[0] else 1.0
            if op["brush"] == "smooth":  # bx_sculpt keeps smoothing as its own method, not a dab brush
                for p in pts:
                    sc.smooth(p, radius=op["radius"], strength=op.get("strength", 0.5), iterations=op.get("iterations", 3))
            elif op["brush"] == "grab":
                d = op["delta"]
                for p in pts:
                    sc.grab(p, radius=op["radius"], delta=(d[0] * mx, d[1], d[2]))
            elif len(pts) == 1:
                sc.dab(op["brush"], pts[0], radius=op["radius"], strength=op.get("strength", 0.5), height=op.get("height"))
            else:
                sc.stroke(op["brush"], pts, radius=op["radius"], strength=op.get("strength", 0.5), height=op.get("height"))
    sc.commit()
    print("SCULPT %d ops" % len(ops))


def apply_all(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)


def finish(ob, spec):
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    cap = spec.get("max_tris")
    if cap and tris > cap:
        m = ob.modifiers.new("dec", "DECIMATE")
        m.ratio = cap / tris
        apply_all(ob)
    bm = bmesh.new()  # a strong grab can fold a few faces inward: Godot culls them and shows a dark hole
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    mat = bpy.data.materials.new(spec.get("material", "sandstone"))
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.name = os.path.splitext(os.path.basename(spec["out"]))[0]


def export(spec, ob):
    path = repo(spec["out"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_apply=True,
                              export_normals=True, export_materials="EXPORT")
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    lo = [min(v.co[i] for v in ob.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in ob.data.vertices) for i in range(3)]
    print("FACE %s: %d tris, box %s .. %s" % (path, tris, [round(x, 2) for x in lo], [round(x, 2) for x in hi]))


def preview(spec, ob, path):
    """Workbench render from the front 3/4 with cavity, for fitting by eye."""
    cam = spec.get("preview_cam", {})
    lo = Vector([min(v.co[i] for v in ob.data.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in ob.data.vertices) for i in range(3)])
    ctr = Vector(cam.get("target", list((lo + hi) / 2)))
    yaw, pitch = math.radians(cam.get("yaw", 20)), math.radians(cam.get("pitch", 5))
    dist = cam.get("dist", 3.0 * (hi - lo).length)
    pos = ctr + Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * dist
    camd = bpy.data.cameras.new("cam")
    camd.lens = cam.get("lens", 50)
    co = bpy.data.objects.new("cam", camd)
    bpy.context.scene.collection.objects.link(co)
    co.location = pos
    co.rotation_euler = (ctr - pos).to_track_quat("-Z", "Y").to_euler()
    sc = bpy.context.scene
    sc.camera = co
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "SINGLE"
    sc.display.shading.single_color = (0.8, 0.62, 0.4)
    sc.display.shading.show_cavity = True
    sc.display.shading.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = cam.get("res", [900, 1100])
    sc.render.filepath = repo(path)
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath)


def main():
    opt = args()
    spec = json.load(open(repo(opt["spec"]), encoding="utf-8"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob = load_source(spec["source"])
    if opt["measure"]:
        measure(ob)
        return
    fit(ob, spec)
    cut(ob, spec)
    smooth(ob, spec)
    sculpt(ob, spec)
    finish(ob, spec)
    export(spec, ob)
    if opt["preview"]:
        preview(spec, ob, opt["preview"])


main()
