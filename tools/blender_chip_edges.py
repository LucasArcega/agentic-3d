"""Broken corners and edges for carved stone blocks: conchoidal chips cut into plain solids and relief sheets alike.

A chip is a shallow paraboloid scoop centred on an edge. It is a function of world position only, so a chip that runs
across several parts (slab + the relief sheets below it + the sheet round the corner) stays continuous without booleans.

Run headless (never with a window):
  blender -b --python tools/blender_chip_edges.py -- <name>.chips.json

Spec (Sculta / Blender axes: Z up, front = -y; metres):
  inputs    glb paths (repo relative)
  out       glb path, exported Y-up for Godot, one object per part
  material  library material name (default "sandstone")
  seed      seed of the random chips and noise
  cell      vertex spacing of the solids before chipping (default 0.035)
  parts     {object name prefix: {"group": name, "solid": bool, "rough": amplitude, "max_tris": n, "open": bool}}
              solid  voxel remesh first (plain blocks from Sculta have no vertices to move)
              cracks, pits   depth in metres of a crack network and of small holes (tools/statue_kit.py); cell <= 0.02
              open   relief sheet: drop its skirt at the two vertical ends (it would lie on the neighbour's surface)
            objects matching no prefix are exported untouched
  groups    {group: {"half": [x, y], "z": [z0, z1], "edges": ["corner", "top", "bottom"], "step": [min, max],
                     "depth": [min, max], "width": [min, max],
                     "cracks": {"step": [min, max], "depth": d, "width": w}}}   random chips along the edges of that box;
             cracks: grooves that wander down its side faces and a little way over the top (solids only; w >= 1.5 * cell)
             "half_top": [x, y]  half sizes at z1 when the walls are battered (default: same as "half")
  chips     [{"at": [x, y, z], "n": [x, y, z], "depth": d, "width": w, "groups": [...]}]   placed chips (from the reference);
            depth = how far the scoop goes in from "at" along -n, width = its radius where it runs out
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import statue_kit  # noqa: E402


def path(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def edge_chips(name, g, rng):
    """Random chips along the edges of the group's box."""
    hx, hy = g["half"]
    tx, ty = g.get("half_top", g["half"])
    z0, z1 = g["z"]
    r2 = math.sqrt(0.5)
    lines = []
    if "corner" in g["edges"]:
        lines += [((sx * hx, sy * hy, z0), (sx * tx, sy * ty, z1), (sx * r2, sy * r2, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    for key, z, up, hx, hy in (("top", z1, 1, tx, ty), ("bottom", z0, -1, hx, hy)):
        if key in g["edges"]:
            lines += [((-hx, s * hy, z), (hx, s * hy, z), (0, s * r2, up * r2)) for s in (-1, 1)]
            lines += [((s * hx, -hy, z), (s * hx, hy, z), (s * r2, 0, up * r2)) for s in (-1, 1)]
    out = []
    for a, b, n in lines:
        a, b, n = np.array(a, float), np.array(b, float), np.array(n)
        length, s = np.linalg.norm(b - a), rng.uniform(0, g["step"][1])
        while s < length:
            m = n + np.array([rng.gauss(0, 0.12) for _ in range(3)])
            out.append({"at": a + (b - a) * s / length, "n": m / np.linalg.norm(m), "groups": [name],
                        "depth": rng.triangular(g["depth"][0], g["depth"][1], g["depth"][0]), "width": rng.uniform(*g["width"])})
            s += rng.uniform(*g["step"])
    return out


def crack_paths(g, rng):
    """Polylines wandering from the bottom to the top of each side face, then in over the top."""
    hx, hy = g["half"]
    z0, z1 = g["z"]
    out = []
    for ax, half, span in ((0, hy, hx), (1, hx, hy)):
        for sd in (-1, 1):
            s = -span + rng.uniform(*g["cracks"]["step"])
            while s < span - 0.15:
                n = max(3, int((z1 - z0) / 0.09))
                u, drift = s, rng.gauss(0, 0.05)
                pts = []
                for i in range(n + 1):
                    pts.append((u, half, z0 + (z1 - z0) * i / n))
                    u += drift + rng.gauss(0, 0.05)
                for i in range(1, 4):
                    pts.append((u, half - 0.09 * i, z1))
                    u += rng.gauss(0, 0.06)
                out.append(np.array([(a, sd * b, z) if ax == 0 else (sd * b, a, z) for a, b, z in pts]))
                s += rng.uniform(*g["cracks"]["step"])
    return out


def polyline_dist(co, path):
    best = np.full(len(co), 1e9)
    for a, b in zip(path[:-1], path[1:]):
        t = np.clip(((co - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1)
        best = np.minimum(best, np.linalg.norm(co - a - t[:, None] * (b - a), axis=1))
    return best


def fbm(co, scale, seed):
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    return np.array([noise.fractal(Vector(c) * scale + off, 1.0, 2.0, 4) for c in co])


def main():
    spec = json.load(open(path(sys.argv[sys.argv.index("--") + 1]), encoding="utf-8"))
    rng, seed = random.Random(spec.get("seed", 1)), spec.get("seed", 1)
    noise.seed_set(seed)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for f in spec["inputs"]:
        bpy.ops.import_scene.gltf(filepath=path(f))
    chips = [dict(c, at=np.array(c["at"], float), n=np.array(c["n"], float) / np.linalg.norm(c["n"])) for c in spec.get("chips", [])]
    for name, g in spec["groups"].items():
        chips += edge_chips(name, g, rng)
    crack_rng = random.Random(seed + 100)                   # own stream: adding cracks does not move the chips
    cracks = {name: crack_paths(g, crack_rng) for name, g in spec["groups"].items() if "cracks" in g}
    mat = bpy.data.materials.new(spec.get("material", "sandstone") + "_")
    objs = [o for o in bpy.data.objects if o.type == "MESH"]
    total = 0
    for ob in objs:
        ob.data.transform(ob.matrix_world)
        ob.parent = None
        ob.matrix_world.identity()
        part = next((v for k, v in spec["parts"].items() if ob.name.startswith(k)), None)
        bpy.context.view_layer.objects.active = ob
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        if part and part.get("open"):
            lo = [min(v.co[i] for v in bm.verts) for i in (0, 1)]
            hi = [max(v.co[i] for v in bm.verts) for i in (0, 1)]
            ax = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1
            end = [f for f in bm.faces if any(all(abs(v.co[ax] - e) < 1e-3 for v in f.verts) for e in (lo[ax], hi[ax]))]
            bmesh.ops.delete(bm, geom=end, context="FACES")
            for _ in range(2):                          # the decimated sheet is coarse on its flat margin
                long = [e for e in bm.edges if e.calc_length() > 0.035
                        and all(min(abs(v.co[ax] - lo[ax]), abs(v.co[ax] - hi[ax])) < 0.45 for v in e.verts)]
                bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(ob.data)
        bm.free()
        if part and part.get("solid"):
            m = ob.modifiers.new("vox", "REMESH")
            m.mode, m.voxel_size = "VOXEL", spec.get("cell", 0.035)
            bpy.ops.object.modifier_apply(modifier=m.name)
        if part:
            co = np.empty(len(ob.data.vertices) * 3)
            ob.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            rough = fbm(co, 3.0, seed) if part.get("solid") else np.zeros(len(co))
            if part.get("rough"):
                ob.data.update()
                nrm = np.array([v.normal[:] for v in ob.data.vertices])
                co -= nrm * (part["rough"] * np.clip(0.5 + rough, 0, 1.5))[:, None]
            if part.get("cracks") or part.get("pits"):
                worn = part.get("cracks", 0) * statue_kit.cracks(co, 1.3, 0.013, 0.42, seed) + part.get("pits", 0) * statue_kit.pits(co, 3.4, 0.045, 0.45, seed)
                ob.data.vertices.foreach_set("co", co.ravel())
                co = co - statue_kit.normals(ob) * worn[:, None]
            grain = fbm(co, 9.0, seed + 1)
            if part.get("solid") and part["group"] in cracks:
                k = spec["groups"][part["group"]]["cracks"]
                nrm = np.array([v.normal[:] for v in ob.data.vertices])
                for line in cracks[part["group"]]:
                    near = np.flatnonzero(((co > line.min(0) - 0.15) & (co < line.max(0) + 0.15)).all(1))
                    d = polyline_dist(co[near], line)
                    w = k["width"] * np.clip(1 + 1.2 * grain[near], 0.5, 2.0)        # uneven: hairline here, open there
                    co[near] -= nrm[near] * (k["depth"] * np.clip(1 - d / w, 0, 1))[:, None]
            for c in chips:
                if part["group"] not in c["groups"]:
                    continue
                d = co - c["at"]
                near = np.flatnonzero((np.abs(d) < 1.5 * c["width"] + c["depth"]).all(1))
                h = d[near] @ c["n"]
                t2 = (d[near] ** 2).sum(1) - h ** 2
                cut = h + c["depth"] * (1 - t2 / c["width"] ** 2) + min(0.35 * c["depth"], 0.022) * grain[near]
                co[near] -= np.clip(cut, 0, None)[:, None] * c["n"]
            ob.data.vertices.foreach_set("co", co.ravel())
            ob.data.update()
            tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
            if part.get("max_tris", tris) < tris:
                m = ob.modifiers.new("dec", "DECIMATE")
                m.ratio = part["max_tris"] / tris
                bpy.ops.object.modifier_apply(modifier=m.name)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        if part and part.get("solid"):
            ob.data.set_sharp_from_angle(angle=math.radians(38))
        n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        total += n
        print("CHIP %-40s %6d tris" % (ob.name, n))
    for m in list(bpy.data.materials):
        if m != mat:
            bpy.data.materials.remove(m)
    mat.name = spec.get("material", "sandstone")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=path(spec["out"]), export_format="GLB", use_selection=True, export_yup=True,
                              export_texcoords=False)
    print("CHIP %d chips, %d tris -> %s" % (len(chips), total, spec["out"]))


main()
