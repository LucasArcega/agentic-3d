"""Replay sculpt brush strokes on a glb, in Blender 5.3 WITH a window (sculpt brushes do not run with -b).

Run (after the step that writes the glb, e.g. tools/blender_figure.py):
  "C:/Users/lucas/Apps/blender-5.3.1-windows-x64/blender.exe" --factory-startup --python tools/blender_brush.py -- \
      projetos/<p>/modelos/<piece>.brush.json [--keep-open]

The window opens, the strokes are applied, the glb is overwritten and Blender quits (unless --keep-open).
A glb that already carries the strokes (node extra "brush_spec") is left alone, so a second run does nothing;
re-run the generator first to apply edited strokes.

Spec (JSON; Sculta/Blender coordinates: m, Z-up, front = -y):
  glb       repo-relative glb, read and overwritten
  object    mesh object name inside the glb
  strokes   list of
    brush     essentials sculpt brush name ("Grab", "Draw", "Clay Strips", "Inflate/Deflate", "Smooth", ...)
    view      orthographic view the stroke is drawn in, as the reference sheet names them: front, back, left
              (turn 90: the figure's right side, camera at -x), right; the Grab delta must lie in that view's plane
    from      [x, y, z] stroke start; y (or the view's depth axis) may be "free_mean" = mean of the unmasked vertices
    delta     [dx, dy, dz] stroke vector (m)
    radius    brush radius (m), converted to pixels in that view
    falloff   brush falloff preset ("CONSTANT", "SMOOTH", ...)
    steps     stroke samples (default 8)
    strength  (default 1.0)
    falloff_shape  "SPHERE" (default, 3D distance to "from") or "PROJECTED" (circle in the view: the whole depth)
    mask      optional, what may move (weight 0..1, the rest is frozen):
              segment: {"segment": [p0, p1], "t": [...], "w": [...], "max_dist": m} weight by position t along it
                (0 = p0, 1 = p1), zero beyond max_dist from the axis; "side": [nx, ny, nz] + "side_ramp": [r0, r1]
                keeps only one side of the limb (weight ramps with the offset along side); "box": [lo, hi] hard limit
              box: {"box": [lo, hi], "ramp": m} weight 1 deeper than ramp inside the box (fingers, thumb...)
After the strokes: custom normals cleared, smooth shading, material names without Blender's ".001" suffixes
(MaterialLibrary maps by name: a renamed material renders as plain white and sinks the clay silhouette).
"""
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from bpy_extras.view3d_utils import location_3d_to_region_2d

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = math.sqrt(0.5)
VIEWS = {  # view rotation, depth axis index
    "front": (Quaternion((H, H, 0, 0)), 1),                 # camera at -y looking +y (Blender Front)
    "back": (Quaternion((0, 0, H, H)), 1),                  # camera at +y looking -y (Blender Back)
    "left": (Quaternion((0.5, 0.5, -0.5, -0.5)), 0),        # sheet left (turn 90): camera at -x looking +x, shows the figure's right side (Blender Left)
    "right": (Quaternion((0.5, 0.5, 0.5, 0.5)), 0),         # sheet right (turn 270): camera at +x looking -x (Blender Right)
}


def argv():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return a[0], "--keep-open" in a


def view3d():
    win = bpy.context.window_manager.windows[0]
    area = max((a for a in win.screen.areas if a.type == "VIEW_3D"), key=lambda a: a.width * a.height, default=None)
    if area is None:  # turn the biggest area into a 3D view
        area = max(win.screen.areas, key=lambda a: a.width * a.height)
        area.type = "VIEW_3D"
    region = next(r for r in area.regions if r.type == "WINDOW")
    return win, area, region


def coords(me):
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def set_mask(me, m):
    attr = me.attributes.get(".sculpt_mask") or me.attributes.new(".sculpt_mask", "FLOAT", "POINT")
    co = coords(me)
    if m is None:
        w = np.ones(len(co))
    elif "segment" in m:
        A, B = np.array(m["segment"][0]), np.array(m["segment"][1])
        ax = B - A
        L = np.linalg.norm(ax)
        u = ax / L
        t = ((co - A) @ u) / L
        off = co - (A + np.outer(t * L, u))
        d = np.linalg.norm(off, axis=1)
        w = np.interp(t, m["t"], m["w"])
        w[d > m.get("max_dist", 1e9)] = 0.0
        if "side" in m:  # only one side of the limb: weight ramps with the offset from the axis along "side"
            r0, r1 = m.get("side_ramp", [0.0, 0.25])
            w *= np.clip((off @ np.array(m["side"]) - r0) / (r1 - r0), 0, 1)
        if "box" in m:   # hard limit (keeps the torso out)
            lo, hi = np.array(m["box"][0]), np.array(m["box"][1])
            w[~np.all((co >= lo) & (co <= hi), axis=1)] = 0.0
    else:                # box with a soft edge: weight 1 deeper than "ramp" inside the box
        lo, hi = np.array(m["box"][0]), np.array(m["box"][1])
        w = np.clip(np.min(np.minimum(co - lo, hi - co), axis=1) / m.get("ramp", 0.1), 0, 1)
    attr.data.foreach_set("value", (1.0 - w).astype(np.float32))
    me.update()
    return co, w


def stroke(ob, s):
    win, area, region = view3d()
    r3 = area.spaces.active.region_3d
    rot, depth = VIEWS[s.get("view", "front")]
    r3.view_perspective = "ORTHO"
    r3.view_rotation = rot
    co, w = set_mask(ob.data, s.get("mask"))
    p0 = list(s["from"])
    for i, v in enumerate(p0):
        if v == "free_mean":
            p0[i] = float(co[w > 0.5][:, i].mean())
    p0 = Vector(p0)
    p1 = p0 + Vector(s["delta"])
    r3.view_location = p0
    r3.view_distance = max(4.0, 3.0 * s["radius"])
    r3.update()
    with bpy.context.temp_override(window=win, area=area, region=region, active_object=ob, object=ob,
                                   selected_objects=[ob]):
        if bpy.context.mode != "SCULPT":
            bpy.ops.object.mode_set(mode="SCULPT")
        bpy.ops.brush.asset_activate(asset_library_type="ESSENTIALS", asset_library_identifier="",
                                     relative_asset_identifier="brushes/essentials_brushes-mesh_sculpt.blend/Brush/"
                                     + s["brush"])
        br = bpy.context.tool_settings.sculpt.brush
        ups = bpy.context.tool_settings.sculpt.unified_paint_settings
        a = location_3d_to_region_2d(region, r3, p0)
        side = Vector((0, 0, 1)) if depth != 2 else Vector((1, 0, 0))
        b = location_3d_to_region_2d(region, r3, p0 + side * s["radius"])
        px = int(round((b - a).length))
        br.size = px
        ups.size = px
        br.curve_distance_falloff_preset = s.get("falloff", "SMOOTH")
        br.falloff_shape = s.get("falloff_shape", "SPHERE")
        br.strength = s.get("strength", 1.0)
        n = s.get("steps", 8)
        pts = []
        for k in range(n + 1):
            p = p0.lerp(p1, k / n)
            m = location_3d_to_region_2d(region, r3, p)
            pts.append({"name": "s%d" % k, "location": p, "mouse": (m.x, m.y), "mouse_event": (m.x, m.y),
                        "pressure": 1.0, "size": float(px), "x_tilt": 0.0, "y_tilt": 0.0, "time": float(k),
                        "is_start": k == 0})
        before = coords(ob.data)
        bpy.ops.sculpt.brush_stroke(stroke=pts, mode="NORMAL")
        bpy.ops.object.mode_set(mode="OBJECT")
    moved = np.linalg.norm(coords(ob.data) - before, axis=1)
    print("BRUSH %s %s: %d vertices moved, max %.3f m" % (s["brush"], s.get("view", "front"),
                                                        int((moved > 1e-4).sum()), moved.max()))


def run(spec_path, keep):
    spec = json.load(open(os.path.join(REPO, spec_path) if not os.path.isabs(spec_path) else spec_path))
    glb = os.path.join(REPO, spec["glb"])
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=glb)
    ob = bpy.data.objects[spec["object"]]
    tag = os.path.basename(spec_path)
    if not spec["strokes"]:
        print("BRUSH nothing to do: %s has no strokes" % tag)
    elif ob.get("brush_spec"):
        print("BRUSH skipped: %s already carries %s (re-run the generator to apply edited strokes)" % (glb, ob["brush_spec"]))
    else:
        for s in spec["strokes"]:
            stroke(ob, s)
        a = ob.data.attributes.get(".sculpt_mask")
        if a:
            ob.data.attributes.remove(a)
        win, area, region = view3d()
        with bpy.context.temp_override(window=win, area=area, region=region, active_object=ob, object=ob,
                                       selected_objects=[ob]):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
            bpy.ops.object.shade_smooth()
        for m in ob.data.materials:
            m.name = re.sub(r"\.\d{3}$", "", m.name)
        ob["brush_spec"] = tag
        for o in bpy.data.objects:
            o.select_set(o == ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_yup=True, export_apply=True,
                                  export_materials="EXPORT", export_extras=True)
        print("BRUSH wrote %s (%d strokes)" % (glb, len(spec["strokes"])))
    if not keep:
        bpy.ops.wm.quit_blender()


def _deferred():
    try:
        run(*argv())
    except Exception as ex:  # report and quit instead of leaving a window open
        import traceback
        traceback.print_exc()
        print("BRUSH ERROR %s" % ex)
        bpy.ops.wm.quit_blender()
    return None


if bpy.app.background:
    print("BRUSH ERROR: sculpt brushes need a window; run without -b")
    sys.exit(1)
bpy.context.preferences.view.show_splash = False
bpy.app.timers.register(_deferred, first_interval=1.0)
