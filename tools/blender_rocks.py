"""Angular fractured boulders (sandstone, granite) for clusters that Sculta's stacked boxes cannot make look natural.

Each boulder is a box cut by random planes (fracture faces: mostly steep sides and gently tilted tops, like bedded
sandstone that broke along joints), then lightly roughened with noise so faces are not perfectly flat.

Run headless (never with a window):
  blender -b --python tools/blender_rocks.py -- <clusters>.rocks.json [--preview out.png]

Spec (Sculta / Blender axes: Z up, front = -y; metres):
  out        glb path (repo relative), exported Y-up for Godot
  material   material name for MaterialLibrary (default "rock_desert")
  seed       base seed
  clusters   list of {"name", "at": [x, y], "ground": z, "radius": r, "count": n, "size": [min, max],
                      "height": [min, max] (fraction of size), "bury": [min, max] (fraction of height),
                      optional "cuts" and "rough" overriding the global ones (weathered lumpy piles: more of both)}
             one main boulder (size max) + n-1 satellites around it, overlapping, rotated and half buried
  rocks      optional list of single boulders {"name", "at": [x, y, z], "size": [sx, sy, sz], "rotz": deg}
  cuts       fracture planes per boulder (default 9)
  rough      noise displacement amplitude as a fraction of the boulder size (default 0.025)
"""
import json
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def boulder(bm, size, rng, cuts, rough):
    """Fractured box of half sizes size/2 around the origin, added to bm; returns its new faces' vertices."""
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    for v in tmp.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    for _ in range(cuts):
        if rng.random() < 0.3:  # gently tilted top or bottom face (bedding)
            n = Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.choice((1, 1, -1))))
        else:  # steep joint face
            a = rng.uniform(0, 2 * math.pi)
            n = Vector((math.cos(a), math.sin(a), rng.uniform(-0.45, 0.45)))
        n.normalize()
        ext = abs(n.x) * size[0] / 2 + abs(n.y) * size[1] / 2 + abs(n.z) * size[2] / 2
        d = ext * rng.uniform(0.55, 0.9)
        geom = tmp.verts[:] + tmp.edges[:] + tmp.faces[:]
        res = bmesh.ops.bisect_plane(tmp, geom=geom, plane_co=n * d, plane_no=n, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            bmesh.ops.holes_fill(tmp, edges=edges, sides=0)
    bmesh.ops.triangulate(tmp, faces=tmp.faces[:])
    # roughen: subdivide long edges a little and jitter with noise, so the faces read as broken stone, not cut glass
    bmesh.ops.subdivide_edges(tmp, edges=tmp.edges[:], cuts=2, use_grid_fill=True)
    s = max(size)
    off = Vector((rng.uniform(0, 100), rng.uniform(0, 100), rng.uniform(0, 100)))
    for v in tmp.verts:
        p = v.co / s * 2.2 + off
        v.co += Vector((noise.noise(p), noise.noise(p + Vector((7, 0, 0))), noise.noise(p + Vector((0, 13, 0))))) * rough * s
    me = bpy.data.meshes.new("tmp")
    tmp.to_mesh(me)
    tmp.free()
    return me


def build(spec):
    rng = random.Random(spec.get("seed", 1))
    cuts = spec.get("cuts", 9)
    rough = spec.get("rough", 0.025)
    mat = bpy.data.materials.new(spec.get("material", "rock_desert"))
    objs = []

    def place(name, size, at, rotz, cuts=cuts, rough=rough):
        me = boulder(None, size, rng, cuts, rough)
        me.name = name
        ob = bpy.data.objects.new(name, me)
        ob.data.materials.append(mat)
        ob.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(rotz), 4, "Z") @ \
            Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, "X")
        bpy.context.scene.collection.objects.link(ob)
        objs.append(ob)

    for c in spec.get("clusters", []):
        x0, y0 = c["at"]
        g = c.get("ground", 0.0)
        smin, smax = c["size"]
        hmin, hmax = c.get("height", [0.4, 0.75])
        bmin, bmax = c.get("bury", [0.3, 0.55])
        for i in range(c["count"]):
            s = smax if i == 0 else rng.uniform(smin, smax * 0.6)
            if i == 0:
                x, y = x0, y0
            else:
                a = rng.uniform(0, 2 * math.pi)
                r = c["radius"] * rng.uniform(0.45, 1.0)
                x, y = x0 + r * math.cos(a), y0 + r * math.sin(a)
            size = (s * rng.uniform(0.9, 1.3), s * rng.uniform(0.7, 1.0), s * rng.uniform(hmin, hmax))
            z = g + size[2] / 2 - size[2] * rng.uniform(bmin, bmax)
            place("%s_%02d" % (c["name"], i), size, (x, y, z), rng.uniform(0, 360), c.get("cuts", cuts),
                  c.get("rough", rough))
    for r in spec.get("rocks", []):
        place(r["name"], r["size"], r["at"], r.get("rotz", 0))

    out = os.path.join(ROOT, spec["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True,
                              export_materials="EXPORT")
    tris = sum(len(o.data.polygons) for o in objs)
    print("ROCKS %s: %d boulders, %d faces" % (out, len(objs), tris))


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not a:
        raise SystemExit("usage: blender -b --python tools/blender_rocks.py -- <clusters>.rocks.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with open(os.path.join(ROOT, a[0]) if not os.path.isabs(a[0]) else a[0], encoding="utf-8") as fh:
        build(json.load(fh))


main()
