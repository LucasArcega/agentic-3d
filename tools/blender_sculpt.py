"""Organic shape from metaballs (smooth fusion that Sculta's CSG cannot do): falcon head, animal heads, rocks.

Run headless (never with a window):
  blender -b --python tools/blender_sculpt.py -- <shape>.sculpt.json [--preview out.png] [--context a.glb;b.glb]
                                                [--cam '{"yaw":..,"pitch":..,"dist":..,"target":[..]}']

Spec (Sculta / Blender axes: Z up, front = -y; metres; coordinates relative to "origin"):
  out            glb path (repo relative), exported Y-up for Godot
  origin         [x, y, z] added to every element (place the shape where the plan wants it)
  resolution     metaball voxel size (m), e.g. 0.05
  elements       list of
                   {"ell": [hx, hy, hz], "at": [x, y, z], "rot": [deg x, y, z], "neg": false}
                       ellipsoid with half sizes hx, hy, hz as an isolated element (fusion makes it a bit fuller);
                       "neg": true carves (sockets, mouth line)
                   {"chain": [[x, y, z, r], ...], "squash": [sx, sy, sz], "step": 0.12}
                       balls every `step` along the polyline, radius interpolated (beaks, horns, snouts);
                       squash scales each ball (e.g. [0.7, 1, 1] = laterally flattened beak)
  spheres        [{"at", "r"}] separate solid spheres joined after meshing (eyeballs)
  tori           [{"at", "R", "r", "rot"}] separate rings (eye rims)
  surfaces       loft or sweep rows, optional mirror, rot, at and strokes (tools/organic_surface.py)
  strokes        local normal displacement on the fused base only
  smooth         Laplacian smoothing passes on the metaball mesh (default 2)
  max_tris       decimate cap
  material       material name for MaterialLibrary (e.g. "sandstone_fine")
  preview_cam    default camera for --preview
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

K = 0.572  # isolated ELLIPSOID half extent = K * size (radius 1, default stiffness)
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def repo(p):
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def features(spec, base, origin):
    """Keep the original path unchanged for legacy specs."""
    if not spec.get("surfaces") and not spec.get("strokes"):
        return []
    import numpy as np
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from organic_surface import rings, refine

    def carve(mesh, strokes, offset):
        if not strokes:
            return
        mesh.update()
        pos = np.array([v.co[:] for v in mesh.vertices]) - offset
        normals = np.array([v.normal[:] for v in mesh.vertices])
        coords = refine(pos, normals, strokes) + offset
        mesh.vertices.foreach_set("co", coords.astype("f").ravel())
        mesh.update()

    carve(base.data, spec.get("strokes"), np.array(origin[:]))
    parts = []
    for feature in spec.get("surfaces", []):
        verts, faces = rings(feature)
        rotation = Euler([math.radians(a) for a in feature.get("rot", (0, 0, 0))]).to_matrix()
        local = verts @ np.array(rotation).T + feature.get("at", (0, 0, 0))
        for side in (1, -1) if feature.get("mirror") else (1,):
            name = feature["name"]
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(local.tolist(), [], faces)
            carve(mesh, feature.get("strokes"), 0)
            if side < 0:
                for v in mesh.vertices:
                    v.co.x *= -1
                mesh.flip_normals()
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(obj)
            obj.location = origin
            parts.append(obj)
    return parts


def build(spec):
    o = Vector(spec.get("origin", (0, 0, 0)))
    mb = bpy.data.metaballs.new("shape")
    mb.resolution = mb.render_resolution = spec.get("resolution", 0.05)
    mb.threshold = 0.6
    ob = bpy.data.objects.new("shape", mb)
    bpy.context.scene.collection.objects.link(ob)

    def ell(at, half, rot=(0, 0, 0), neg=False):
        e = mb.elements.new(type="ELLIPSOID")
        e.co = o + Vector(at)
        e.radius = 1.0
        e.size_x, e.size_y, e.size_z = (h / K for h in half)
        e.rotation = Euler([math.radians(a) for a in rot]).to_quaternion()
        e.use_negative = neg

    for el in spec["elements"]:
        if "ell" in el:
            ell(el["at"], el["ell"], el.get("rot", (0, 0, 0)), el.get("neg", False))
        else:
            pts = [Vector(p[:3]) for p in el["chain"]]
            rs = [p[3] for p in el["chain"]]
            sq = el.get("squash", (1, 1, 1))
            step = el.get("step", 0.12)
            for a, b, ra, rb in zip(pts, pts[1:], rs, rs[1:]):
                n = max(1, int((b - a).length / step))
                for i in range(n + (1 if b is pts[-1] else 0)):
                    k = i / n
                    r = ra + (rb - ra) * k
                    ell(a + (b - a) * k, (r * sq[0], r * sq[1], r * sq[2]), neg=el.get("neg", False))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    out = bpy.data.objects.new(spec.get("name", "shape"), me)
    bpy.context.scene.collection.objects.link(out)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for _ in range(spec.get("smooth", 2)):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me)
    bm.free()

    parts = [out] + features(spec, out, o)
    for s in spec.get("spheres", []):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=s["r"], location=o + Vector(s["at"]), segments=32, ring_count=16)
        parts.append(bpy.context.active_object)
    for t in spec.get("tori", []):
        bpy.ops.mesh.primitive_torus_add(major_radius=t["R"], minor_radius=t["r"], location=o + Vector(t["at"]),
                                         rotation=[math.radians(a) for a in t.get("rot", (0, 0, 0))],
                                         major_segments=40, minor_segments=10)
        parts.append(bpy.context.active_object)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = out
    if len(parts) > 1:
        bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for p in out.data.polygons:
        p.use_smooth = True
    tris = sum(len(p.vertices) - 2 for p in out.data.polygons)
    cap = spec.get("max_tris")
    if cap and tris > cap:
        m = out.modifiers.new("dec", "DECIMATE")
        m.ratio = cap / tris
        bpy.ops.object.modifier_apply(modifier=m.name)
    out.data.materials.clear()
    out.data.materials.append(bpy.data.materials.new(spec.get("material", "sandstone")))
    return out


def export(spec, obj):
    path = repo(spec["out"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_yup=True,
                              export_apply=True)  # keep the material name: MaterialLibrary matches it
    lo = [min(v.co[i] for v in obj.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in obj.data.vertices) for i in range(3)]
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print("SCULPT %s: %d tris, box %s .. %s" % (path, tris, [round(x, 2) for x in lo], [round(x, 2) for x in hi]))


def preview(path, cam, context):
    for g in context:
        bpy.ops.import_scene.gltf(filepath=repo(g))
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_shadows = "STUDIO", "SINGLE", True, True
    sc.render.resolution_x, sc.render.resolution_y = cam.get("res", (800, 800))
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(c)
    sc.camera = c
    c.data.lens = cam.get("lens", 50)
    t = Vector(cam["target"])
    yw, pt = math.radians(cam.get("yaw", 0)), math.radians(cam.get("pitch", 0))
    c.location = t + Vector((math.sin(yw) * math.cos(pt), -math.cos(yw) * math.cos(pt), math.sin(pt))) * cam["dist"]
    c.rotation_euler = (t - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    spec = json.load(open(argv[0]))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    obj = build(spec)
    export(spec, obj)
    if "--preview" in argv:
        cam = dict(spec.get("preview_cam", {}))
        if "--cam" in argv:
            cam.update(json.loads(argv[argv.index("--cam") + 1]))
        ctx = argv[argv.index("--context") + 1].split(";") if "--context" in argv else []
        preview(argv[argv.index("--preview") + 1], cam, ctx)


main()
