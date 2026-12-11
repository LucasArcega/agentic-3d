"""Blender step of tools/project_relief.py for spec "texture": N (run through it, not directly): bake the colour of
the model-sheet views into an N x N albedo texture of each part, instead of vertex colour.

  blender -b --python tools/blender_project_texture.py -- <piece>.project.json <work dir with <view>.npz>

Vertex colour holds one sample per vertex (~45 px/m on a 600k-triangle colossus); a 4096 texture holds ~250 px/m, so
high-resolution views keep their detail. Per part: import, decimate to `texture_tris`, unwrap (Smart UV Project), bake
world position and normal per texel (Cycles, emission), then in numpy for every texel and view: weight =
facing ^ `color_power`, zero when hidden (depth buffer of all texels along that view, cells of `occlusion_cell`
metres), outside the eroded figure mask or on backdrop-coloured pixels; colour sampled where the texel lands on the
view. Texels no view paints are filled by pull-push (mip pyramid) inside the texture. Writes the .glb with one
material "painted" (albedo texture embedded, roughness 0.9). Prints TEXTURE lines and "RELIEF done".
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blender_project_relief import bilinear, delight, erode, import_glb, load_rgb, repo, view_axes  # noqa: E402


def bake_emit(obj, size, socket):
    """Bake a Geometry node output (Position or Normal, world space) into a float image over the object's UVs."""
    img = bpy.data.images.new(f"bake_{socket}", size, size, alpha=True, float_buffer=True, is_data=True)
    mat = bpy.data.materials.new(f"bake_{socket}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    emit = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(geo.outputs[socket], emit.inputs["Color"])
    nt.links.new(emit.outputs[0], out.inputs["Surface"])
    nt.nodes.active = tex
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    bpy.ops.object.bake(type="EMIT", margin=0, use_clear=True)
    px = np.empty(size * size * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(size, size, 4)


def pull_push(rgb, known):
    """Fill unknown texels from the known ones through a mip pyramid (pull: average down, push: fill up)."""
    levels = [(rgb * known[:, :, None], known.astype(np.float32))]
    while levels[-1][0].shape[0] > 1:
        c, w = levels[-1]
        h = c.shape[0] // 2
        levels.append((c.reshape(h, 2, h, 2, 3).sum(axis=(1, 3)), w.reshape(h, 2, h, 2).sum(axis=(1, 3))))
    fill = levels[-1][0] / np.maximum(levels[-1][1][:, :, None], 1e-6)
    for c, w in reversed(levels[:-1]):
        up = np.repeat(np.repeat(fill, 2, axis=0), 2, axis=1)
        fill = np.where(w[:, :, None] > 0, c / np.maximum(w[:, :, None], 1e-6), up)
    return fill


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    spec = json.load(open(argv[0], encoding="utf-8"))
    work = argv[1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ppm, pitch = spec["ppm"], spec.get("pitch", 0.0)
    focus = np.array(spec.get("focus", [0, 0, 0]), np.float32)
    size, cell = int(spec["texture"]), spec.get("occlusion_cell", 0.02)
    power = spec.get("color_power", 8)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    views = []
    for v in spec["views"]:
        mask = np.load(os.path.join(work, v["name"] + ".npz"))["mask"]
        rgb = raw = load_rgb(v["image"])
        if spec.get("delight", 0) > 0:
            rgb = delight(rgb, mask, max(2, int(spec.get("delight_radius", 0.6) * ppm)), spec["delight"])
        edge = np.concatenate([raw[0], raw[-1], raw[:, 0], raw[:, -1]])
        stone = np.abs(raw - np.median(edge, axis=0)).max(axis=2) > spec.get("color_bg_dist", 0.22)
        inner = erode(mask & stone, int(spec.get("color_margin", 3))).astype(np.float32)
        views.append((v, rgb.astype(np.float32), inner))

    for p in spec["parts"]:
        obj = import_glb(p["in"])
        me = obj.data
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        tris = spec.get("texture_tris", 200000)
        if len(me.polygons) > tris:
            m = obj.modifiers.new("dec", "DECIMATE")
            m.ratio = tris / len(me.polygons)
            bpy.ops.object.modifier_apply(modifier=m.name)
        for poly in me.polygons:
            poly.use_smooth = True
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.001, area_weight=0.0)
        bpy.ops.object.mode_set(mode="OBJECT")
        pos = bake_emit(obj, size, "Position")
        nor = bake_emit(obj, size, "Normal")
        valid = np.linalg.norm(nor[:, :, :3], axis=2) > 0.5
        ty, tx = np.nonzero(valid)
        co = pos[ty, tx, :3] - focus
        no = nor[ty, tx, :3]
        no /= np.linalg.norm(no, axis=1, keepdims=True)
        n = len(co)
        print(f"TEXTURE {os.path.basename(p['out'])}: {len(me.polygons)} tris, {n} texels "
              f"({100 * valid.mean():.0f}% of {size}x{size})")
        cacc, wacc = np.zeros((n, 3), np.float32), np.zeros(n, np.float32)
        loose_c, loose_w = np.zeros((n, 3), np.float32), np.zeros(n, np.float32)
        for v, rgb, inner in views:
            right, up, fwd = (a.astype(np.float32) for a in view_axes(v, pitch))
            ih, iw = inner.shape
            u, w_, d = co @ right, co @ up, co @ fwd
            facing = np.clip(-(no @ fwd), 0, 1)
            # depth buffer over every texel: a texel is seen when nothing lies in front of it in its cell
            gu = np.floor((u - u.min()) / cell).astype(np.int64)
            gv = np.floor((w_ - w_.min()) / cell).astype(np.int64)
            key = gu * (gv.max() + 1) + gv
            zmin = np.full(key.max() + 1, np.inf, np.float32)
            np.minimum.at(zmin, key, d)
            slope = np.sqrt(1 - facing ** 2) / np.maximum(facing, 0.15)
            seen = (facing > 0.1) & (d <= zmin[key] + 0.04 + cell * slope)
            x, y = iw / 2 + ppm * u, ih / 2 - ppm * w_
            inside = (x >= 0) & (x < iw - 1) & (y >= 0) & (y < ih - 1)
            ok = seen & inside
            col = np.stack([bilinear(rgb[:, :, ch], x, y) for ch in range(3)], axis=1)
            on_stone = bilinear(inner, x, y) > 0.9
            wc = np.where(ok & on_stone, facing ** power, 0.0).astype(np.float32)
            cacc += wc[:, None] * col
            wacc += wc
            wl = np.where(ok & (bilinear(inner, x, y) > 0.3), facing ** 2, 0.0).astype(np.float32)  # second choice
            loose_c += wl[:, None] * col
            loose_w += wl
            print(f"TEXTURE view {v['name']}: {int(ok.sum())} texels seen, {int((wc > 0).sum())} painted")
        out_rgb = np.zeros((size, size, 3), np.float32)
        known = np.zeros((size, size), bool)
        got = wacc > 1e-4
        second = ~got & (loose_w > 1e-4)
        colr = np.zeros((n, 3), np.float32)
        colr[got] = cacc[got] / wacc[got, None]
        colr[second] = loose_c[second] / loose_w[second, None]
        sel = got | second
        out_rgb[ty[sel], tx[sel]] = colr[sel]
        known[ty[sel], tx[sel]] = True
        out_rgb = pull_push(out_rgb, known)
        print(f"TEXTURE {os.path.basename(p['out'])}: painted {got.mean():.2f} of the texels, "
              f"second choice {second.mean():.2f}, filled {1 - sel.mean():.2f}")
        srgb = np.where(out_rgb <= 0.0031308, out_rgb * 12.92, 1.055 * np.clip(out_rgb, 0, None) ** (1 / 2.4) - 0.055)
        img = bpy.data.images.new(os.path.basename(p["out"]).replace(".glb", "_albedo"), size, size, alpha=False)
        img.pixels.foreach_set(np.dstack([np.clip(srgb, 0, 1), np.ones((size, size, 1), np.float32)]).ravel())
        out = repo(p["out"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        img.filepath_raw = out.replace(".glb", "_albedo.png")
        img.file_format = "PNG"
        img.save()
        mat = bpy.data.materials.new("painted")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = img
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.9
        me.materials.clear()
        me.materials.append(mat)
        bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format="GLB", export_yup=True,
                                  export_apply=True)
        print(f"TEXTURE {os.path.basename(out)}: {len(me.polygons)} tris, {size}x{size} albedo")
    print("RELIEF done")


if __name__ == "__main__":
    main()
