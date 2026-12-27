"""Posed human body for a colossal statue, from MPFB (MakeHuman) in Blender, no window.

Run (Blender 4.5+ with the MPFB extension):
  "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --python tools/blender_figure.py -- \
      projetos/<p>/modelos/<figure>.body.json [--preview out.png] [--context modelos/<model>.glb]

The spec (JSON) gives, in global Sculta coordinates (m, Z-up, front = -y; Blender uses the same axes):
  out            glb path (relative to the repo root), e.g. projetos/divine_triad/gerado/horus_body.glb
  macros         MPFB macro details (gender, age, muscle, weight, proportions, height, cupsize, firmness)
  targets        extra MPFB detail targets {"<folder>/<name>": weight}, e.g. "torso/torso-muscle-pectoral-incr": 1
  scale          uniform scale of the 1.7 m human (sets limb thickness; joint targets set the lengths)
  pelvis         where the pelvis bone head goes
  joints         {"shoulder_l": [x,y,z], "elbow_l": ..., "wrist_l": ..., "neck": ..., "head": ...,
                 "knee_l": ..., "ankle_l": ...}; bones are
                 stretched (Stretch To, thickness kept) so each joint lands on its target. _l = the figure's left (+x).
  pose           {"bone": [rx, ry, rz]} local rotations in degrees (hand twist, finger curl), applied before stretching
  aim            {"bone": {"along": [x,y,z], "zero": [x,y,z]}} world directions, applied after stretching, parents first: the
                 bone points "along" and its 0 deg axis (see FIGURE_BONES; on a hand, the thumb side) turns to "zero"
                 (optional). Directions are read off the reference views, so no Euler angles to guess
  pose_scale     {"bone": s} uniform bone scale (head size, hand size), or [x, y, z] to shorten or lengthen one side only
                 (y = along the bone; children do not inherit it)
  fit            {"symmetric": true, "max_weight": 1.0, "max_weights": {stem: w}} fit the human's own proportions before posing, so the rest
                 skeleton already has the lengths the joints ask for and the pose mostly rotates (Stretch To on
                 a short bone stretches the skin weighted to it: a 1.8 m bone pulled to 2.8 m, a chest pulled 2.9x).
                 Segments and the MPFB targets that set them: torso (pelvis -> shoulder height, torso-scale-vert),
                 shoulders (shoulder distance), upperarm, lowerarm, thigh, calf (scale-vert per side); symmetric
                 averages left and right (a statue is symmetric, the sheet views are not). MPFB stops a target at
                 weight 1 (1.5 or 2 give the same mesh): what is left over is stretched by the pose. With fit, the "neck"
                 joint no longer stretches spine_03 (its tail is mid-chest): the torso fit places the neck.
  deform         how the skin follows the bones (default: plain linear blend, which pinches a bent elbow):
                 {"preserve_volume": true,  dual quaternion skinning: elbows and shoulders keep their volume
                  "smooth": {"joints": [["upperarm_l", "lowerarm_l"], ...], "factor": 0.8, "iterations": 10,
                             "reach": 2.0}}  corrective smooth, bound in the rest pose, on the skin two bones share
                 (weight clip(4 * wa * wb * reach)): relaxes the creases a deep bend leaves
  cut_below      drop every vertex below this z (hidden inside kilt or dress)
  drop_bones     drop vertices weighted > 0.5 to these bones (e.g. the human head under a falcon head)
  keep_eyes      keep the MPFB eye helper spheres as stone eyeballs
  thicken        [{"bone", "scale": [sx, sy, sz], "t": [...], "w": [...], "rmax", "groups"}] colossal limbs past the
                 MPFB targets' limit (weight 1): the segment's skin scaled away from the bone axis per world axis
  bands          [{"bone", "t0", "t1", "pad", "rings", "rmax"}] armbands/bracelets made from the limb's own skin
  reliefs        [{"bone", "path": [[t, deg]...], "h", "w", "rmax"}] tendons and veins raised on the skin: see relief()
  drapes         ribbons laid on the skin by ray casting (broad collar, wig lappets): see drape()
  sections       {"z": [...], "band"}: torso extents per height -> <out>.sections.json, for Sculta clothes
  subdiv, max_tris   smooth with Catmull-Clark levels, then decimate to at most this many triangles
  material       material name for MaterialLibrary (default "sandstone")

The base mesh exported by MakeHuman/MPFB is CC0; the plugin itself (AGPL) is not part of this repository.
"""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIG = "game_engine"
ARM_BONES = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
CHAINS = {  # joint name -> bone whose tail must reach it
    "shoulder_l": "clavicle_l", "elbow_l": "upperarm_l", "wrist_l": "lowerarm_l",
    "shoulder_r": "clavicle_r", "elbow_r": "upperarm_r", "wrist_r": "lowerarm_r",
    "neck": "spine_03", "head": "neck_01",
    "knee_l": "thigh_l", "ankle_l": "calf_l", "knee_r": "thigh_r", "ankle_r": "calf_r",
}


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"spec": a[0], "preview": None, "context": []}
    i = 1
    while i < len(a):
        if a[i] == "--preview":
            opt["preview"] = a[i + 1]; i += 2
        elif a[i] == "--cam":  # JSON override of preview_cam, e.g. '{"target":[-14,5,27],"dist":12}'
            opt["cam"] = json.loads(a[i + 1]); i += 2
        elif a[i] == "--context":
            opt["context"].append(a[i + 1]); i += 2
        else:
            raise SystemExit("unknown argument " + a[i])
    return opt


def repo(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)


def build_human(spec):
    from bl_ext.blender_org.mpfb.services.humanservice import HumanService
    from bl_ext.blender_org.mpfb.services.targetservice import TargetService
    macros = TargetService.get_default_macro_info_dict()
    for k, v in spec.get("macros", {}).items():
        if k == "race":
            macros["race"].update(v)
        else:
            macros[k] = v
    body = HumanService.create_human(macro_detail_dict=macros)
    if spec.get("targets"):  # detail targets on top of the macros, e.g. "arms/l-upperarm-muscle-incr": 1.0
        from bl_ext.blender_org.mpfb.services.locationservice import LocationService
        tdir = LocationService.get_mpfb_data("targets")
        for name, w in spec["targets"].items():
            TargetService.load_target(body, os.path.join(tdir, name + ".target.gz"), weight=float(w))
    if spec.get("keep_eyes"):  # the mask keeps only "body": widen it to the eye helpers
        vg = body.vertex_groups
        keep = vg.new(name="keep")
        names = [g.name for g in vg if g.name == "body" or ("eye" in g.name.lower() and g.name.startswith("helper"))]
        idx = {vg[n].index for n in names}
        ids = [v.index for v in body.data.vertices if any(g.group in idx and g.weight > 0.5 for g in v.groups)]
        keep.add(ids, 1.0, "REPLACE")
        body.modifiers["Hide helpers"].vertex_group = "keep"
    rig = HumanService.add_builtin_rig(body, RIG, import_weights=True)
    return body, rig


def place(spec, rig):
    s = float(spec["scale"])
    rig.scale = (s, s, s)
    bpy.context.view_layer.update()
    pel = rig.matrix_world @ rig.data.bones["pelvis"].head_local
    rig.location += Vector(spec["pelvis"]) - pel
    bpy.context.view_layer.update()


def segments(spec, rig):
    """{segment: (rest length, length the joints ask for, MPFB target stem)} in world metres."""
    W, B, J = rig.matrix_world, rig.data.bones, spec["joints"]

    def P(bn, end):
        return W @ (B[bn].head_local if end == "head" else B[bn].tail_local)
    out = {}
    if "shoulder_l" in J and "shoulder_r" in J:
        zs = (J["shoulder_l"][2] + J["shoulder_r"][2]) / 2
        out["torso"] = ((P("clavicle_l", "tail").z + P("clavicle_r", "tail").z) / 2 - P("pelvis", "head").z,
                        zs - spec["pelvis"][2], "torso/torso-scale-vert")
        out["shoulders"] = ((P("clavicle_l", "tail") - P("clavicle_r", "tail")).length,
                            (Vector(J["shoulder_l"]) - Vector(J["shoulder_r"])).length, "torso/measure-shoulder-dist")
    for sd in "lr":
        for seg, a, b, tgt in (("upperarm", "shoulder", "elbow", "arms/measure-upperarm-length"),
                               ("lowerarm", "elbow", "wrist", "arms/measure-lowerarm-length"),
                               ("thigh", None, "knee", "legs/%s-upperleg-scale-vert"),
                               ("calf", "knee", "ankle", "legs/%s-lowerleg-scale-vert")):
            bn = "%s_%s" % (seg, sd)
            if "%s_%s" % (b, sd) not in J or (a and "%s_%s" % (a, sd) not in J):
                continue
            start = Vector(J["%s_%s" % (a, sd)]) if a else P(bn, "head")
            out[bn] = ((P(bn, "tail") - P(bn, "head")).length, (Vector(J["%s_%s" % (b, sd)]) - start).length,
                       tgt.replace("%s", sd))
    if spec.get("fit", {}).get("symmetric", True):
        for seg in ("upperarm", "lowerarm", "thigh", "calf"):
            l, r = out.get(seg + "_l"), out.get(seg + "_r")
            if l and r:
                m = (l[1] + r[1]) / 2
                out[seg + "_l"], out[seg + "_r"] = (l[0], m, l[2]), (r[0], m, r[2])
    return out


def fit(spec):
    """Target weights that give the rest skeleton the joint distances (linear: probe each target, then correct)."""
    f = spec.get("fit")
    if not f:
        return build_human(spec)
    cap = float(f.get("max_weight", 1.0))
    base = dict(spec.get("targets", {}))

    def measure(extra):
        tg = dict(base)
        for stem, w in extra.items():
            if abs(w) > 1e-4:
                k = stem + ("-incr" if w > 0 else "-decr")
                tg[k] = tg.get(k, 0.0) + abs(w)
        clear()
        body, rig = build_human(dict(spec, targets=tg))
        place(spec, rig)
        return segments(spec, rig), body, rig, tg
    m0 = measure({})[0]
    w = {v[2]: 0.0 for v in m0.values()}
    resp = {}
    for stem in w:  # each target alone at +1: length change per unit weight, per segment
        m1 = measure({stem: 1.0})[0]
        for seg, v in m1.items():
            if v[2] == stem:
                resp[seg] = v[0] - m0[seg][0]
    cur = m0
    for it in range(3):  # a target shared by both sides (arm length) moves by the mean of its segments
        step = {}
        for seg, (L, T, stem) in cur.items():
            if abs(resp.get(seg, 0)) > 1e-3:
                step.setdefault(stem, []).append((T - L) / resp[seg])
        for stem, d in step.items():
            c = float(f.get("max_weights", {}).get(stem, cap))
            w[stem] = max(-c, min(c, w[stem] + sum(d) / len(d)))
        cur, body, rig, tg = measure(w)
    for seg, (L, T, stem) in cur.items():
        print("FIT %-10s rest %.2f -> %.2f, asked %.2f (%s %+.2f)" % (seg, m0[seg][0], L, T, stem, w[stem]))
    rig.location = (0, 0, 0)
    rig.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    return body, rig


def deform(spec, body, rig):
    """Skinning options, set in the rest pose (the corrective smooth binds to it)."""
    d = spec.get("deform")
    if not d:
        return
    arm = next(m for m in body.modifiers if m.type == "ARMATURE")
    arm.use_deform_preserve_volume = bool(d.get("preserve_volume", True))
    sm = d.get("smooth")
    if not sm:
        return
    vg = body.vertex_groups
    gid = {g.name: g.index for g in vg}
    joint = vg.new(name="joint_smooth")
    reach = float(sm.get("reach", 2.0))
    for a, b in sm["joints"]:
        ia = {i for n, i in gid.items() if n == a or n.startswith(a.rsplit("_", 1)[0] + "_twist") and n.endswith(a[-2:])}
        ib = {i for n, i in gid.items() if n == b or n.startswith(b.rsplit("_", 1)[0] + "_twist") and n.endswith(b[-2:])}
        for v in body.data.vertices:
            wa = sum(g.weight for g in v.groups if g.group in ia)
            wb = sum(g.weight for g in v.groups if g.group in ib)
            w = min(1.0, 4.0 * wa * wb * reach)
            if w > 0.01:
                joint.add([v.index], w, "ADD")
    m = body.modifiers.new("joint_smooth", "CORRECTIVE_SMOOTH")
    m.vertex_group = joint.name
    m.factor = float(sm.get("factor", 0.8))
    m.iterations = int(sm.get("iterations", 10))
    m.smooth_type = "LENGTH_WEIGHTED"
    m.rest_source = "BIND"
    mods = list(body.modifiers)
    body.modifiers.move(mods.index(m), mods.index(arm) + 1)  # right after the armature, before the helper mask
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.correctivesmooth_bind(modifier=m.name)
    print("DEFORM preserve_volume=%s smooth on %d joints, modifiers %s" % (
        arm.use_deform_preserve_volume, len(sm["joints"]), [x.name for x in body.modifiers]))


def pose(spec, body, rig):
    place(spec, rig)
    pb = rig.pose.bones
    for name, rot in spec.get("pose", {}).items():
        b = pb[name]
        b.rotation_mode = "XYZ"
        b.rotation_euler = [math.radians(r) for r in rot]
    for name, sc in spec.get("pose_scale", {}).items():
        if isinstance(sc, list):    # y = length; children keep their own size
            for c in pb[name].children:
                c.bone.inherit_scale = "NONE"
        pb[name].scale = sc if isinstance(sc, list) else (sc, sc, sc)
    for joint, target in spec["joints"].items():
        if joint == "neck" and spec.get("fit"):
            continue
        e = bpy.data.objects.new("T_" + joint, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = target
        c = pb[CHAINS[joint]].constraints.new("STRETCH_TO")
        c.target = e
        c.volume = "NO_VOLUME"
        c.keep_axis = "PLANE_X"
    bpy.context.view_layer.update()
    for name, a in spec.get("aim", {}).items():
        b = pb[name]
        for _ in range(4):  # the stretched parent is not a pure rotation, so one step does not land exactly
            m = rig.matrix_world @ b.matrix
            r = m.to_3x3().normalized()
            y = Vector(a["along"]).normalized()
            z = Vector(a["zero"]) if "zero" in a else r.col[1].rotation_difference(y) @ r.col[2]
            z = (z - y * z.dot(y)).normalized()
            q = Matrix((y.cross(z), y, z)).transposed()
            b.matrix = rig.matrix_world.inverted() @ Matrix.LocRotScale(m.to_translation(), q, m.to_scale())
            bpy.context.view_layer.update()


def bake(spec, body, rig):
    """Evaluated (posed, helpers masked) mesh -> a plain object, then cut, smooth, decimate."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    me.transform(body.matrix_world)
    out = bpy.data.objects.new(spec.get("name", "body"), me)
    bpy.context.scene.collection.objects.link(out)

    bm = bmesh.new()
    bm.from_mesh(me)
    drop = set()
    dl = bm.verts.layers.deform.verify()
    names = {g.name: g.index for g in body.vertex_groups}

    def weight(v, bones):
        return sum(w for g, w in v[dl].items() if g in bones)
    arms = {i for n, i in names.items() if any(k in n for k in ARM_BONES)}
    cut = spec.get("cut_below")
    if cut is not None:  # torso and legs only: a hanging arm reaches below the cut
        drop |= {v for v in bm.verts if v.co.z < cut and weight(v, arms) < 0.3}
    ids = {names[n] for n in spec.get("drop_bones", []) if n in names}
    if ids:
        drop |= {v for v in bm.verts if weight(v, ids) > 0.5}
    bmesh.ops.delete(bm, geom=list(drop), context="VERTS")
    sec = spec.get("sections")
    if sec:  # torso cross-sections (arms excluded) so a Sculta dress or kilt can hug the body
        torso = [v.co for v in bm.verts if weight(v, arms) < 0.3]
        rows = []
        for z in sec["z"]:
            s = [c for c in torso if abs(c.z - z) < sec.get("band", 0.12)]
            if s:
                rows.append([z, min(c.x for c in s), max(c.x for c in s), min(c.y for c in s), max(c.y for c in s)])
        path = repo(spec["out"])[:-4] + ".sections.json"
        json.dump({"rows": rows, "fields": ["z", "xmin", "xmax", "ymin", "ymax"]}, open(path, "w"), indent=1)
        print("SECTIONS", path, len(rows))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True

    bpy.context.view_layer.objects.active = out
    out.select_set(True)
    if spec.get("subdiv", 0):
        m = out.modifiers.new("subd", "SUBSURF")
        m.levels = m.render_levels = int(spec["subdiv"])
        bpy.ops.object.modifier_apply(modifier=m.name)
    for f in spec.get("thicken", []):  # colossal limbs, before reliefs and bands so they follow the new skin
        thicken(out, rig, f)
    feats = spec.get("reliefs", [])
    refine(out, rig, feats)
    for bn in os.environ.get("FIGURE_BONES", "").split(","):  # debug: posed bone head/tail and 0/90 deg axes
        if bn in rig.pose.bones:
            pb = rig.pose.bones[bn]
            R = (rig.matrix_world @ pb.matrix).to_3x3().normalized()
            print("BONE %-10s head %s tail %s 0deg %s 90deg %s" % (
                bn, tuple(round(c, 2) for c in rig.matrix_world @ pb.head),
                tuple(round(c, 2) for c in rig.matrix_world @ pb.tail),
                tuple(round(c, 2) for c in R.col[2]), tuple(round(c, 2) for c in R.col[0])))
    if os.environ.get("FIGURE_AXES"):  # debug: where 0 and 90 deg point for each relief bone
        for bn in sorted({f["bone"] for f in spec.get("reliefs", [])}):
            R = (rig.matrix_world @ rig.pose.bones[bn].matrix).to_3x3().normalized()
            if bn.startswith("hand"):
                hb = rig.pose.bones[bn]
                L = (hb.tail - hb.head).length
                for fn in ("index_01", "middle_01", "pinky_01", "index_02"):
                    fb = rig.pose.bones[fn + bn[-2:]]
                    print("KNUCKLE %s %s t=%.2f" % (bn, fn, (fb.head - hb.head).dot((hb.tail - hb.head).normalized()) / L))
            print("AXES %-12s along %s  0deg %s  90deg %s" % (bn, tuple(round(c, 2) for c in R.col[1]),
                  tuple(round(c, 2) for c in R.col[2]), tuple(round(c, 2) for c in R.col[0])))
    for f in feats:  # tendons and veins, before the bands that sit over the wrists
        relief(out, rig, f)
    for b in spec.get("bands", []):
        band(out, rig, b)
    drapes = spec.get("drapes", [])
    if drapes:  # cast against the body alone (before any drape is joined)
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update()
        bvh = BVHTree.FromObject(out, bpy.context.evaluated_depsgraph_get())  # every drape lies on the bare body
        for d in drapes:
            drape(out, d, bvh)
    tris = sum(len(p.vertices) - 2 for p in out.data.polygons)
    cap = spec.get("max_tris")
    if cap and tris > cap:
        m = out.modifiers.new("dec", "DECIMATE")
        m.ratio = cap / tris
        if feats:  # spare the refined tendon and vein strips
            m.vertex_group, m.invert_vertex_group, m.vertex_group_factor = "relief", True, 2.0
        bpy.ops.object.modifier_apply(modifier=m.name)
    mat = bpy.data.materials.new(spec.get("material", "sandstone"))
    out.data.materials.clear()
    out.data.materials.append(mat)
    for n in list(out.vertex_groups):
        out.vertex_groups.remove(n)
    return out


def thicken(out, rig, f):
    """Scale the skin of one limb segment away from its posed bone axis, per world axis (anisotropic).
    bone: posed bone giving the axis (e.g. "lowerarm_r"); scale: [sx, sy, sz] applied to each vertex's radial
    offset from the axis, in world axes (a hanging forearm: sx = front width, sy = profile depth);
    t, w: weight along the bone (0 = head, 1 = tail), interpolated, 0 outside; rmax: only skin this close to the
    axis; groups: substrings of the vertex groups that must carry the vertex (default the bone stem, e.g.
    "lowerarm" + side), their summed weight multiplies the effect so the torso and the hand stay put."""
    import numpy as np
    pb = rig.pose.bones[f["bone"]]
    h0 = np.array(rig.matrix_world @ pb.head)
    h1 = np.array(rig.matrix_world @ pb.tail)
    L = np.linalg.norm(h1 - h0)
    Y = (h1 - h0) / L
    me = out.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    d = co - h0
    along = d @ Y
    t = along / L
    rad = d - np.outer(along, Y)
    w = np.interp(t, f["t"], f["w"], left=0.0, right=0.0)
    w[np.linalg.norm(rad, axis=1) > f.get("rmax", 1.0)] = 0.0
    side = f["bone"][-2:]
    stems = f.get("groups", [f["bone"][:-2].split("_")[0]])
    gids = {g.index for g in out.vertex_groups
            if g.name.endswith(side) and any(s in g.name for s in stems)}
    gw = np.zeros(len(co))
    for v in me.vertices:
        if w[v.index] > 0:
            gw[v.index] = min(1.0, sum(g.weight for g in v.groups if g.group in gids))
    w *= gw
    S = np.array(f["scale"], dtype=float)
    new = h0 + np.outer(along, Y) + rad * S
    co += (new - co) * w[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    print("THICKEN %s: %d verts, scale %s" % (f["bone"], int((w > 0.01).sum()), f["scale"]))


def _field(out, rig, f):
    """Distance of each skin vertex near the bone to the relief path, in unrolled (along, around) metres.
    Returns (co, sel, dist, pos, length): sel = candidate vertex indices, pos = position along the path."""
    import numpy as np
    pb = rig.pose.bones[f["bone"]]
    M = rig.matrix_world @ pb.matrix
    h0 = np.array(M.translation)
    R = M.to_3x3().normalized()
    X, Y, Z = (np.array(R.col[i]) for i in range(3))
    side = f["bone"][-2:]
    if f.get("frame") == "palm":  # 0 deg = palm side, +90 = thumb side, whatever the forearm twist
        H = (rig.matrix_world @ rig.pose.bones["hand" + side].matrix).to_3x3().normalized()
        Z = np.array(H.col[2]) - Y * (np.array(H.col[2]) @ Y)
        Z /= np.linalg.norm(Z)
        X = np.cross(Y, Z)
        if (-np.array(H.col[0])) @ X < 0:
            X = -X
    elif side == "_r":  # paths are written for the left side: mirror the angle
        X = -X
    L = (rig.matrix_world @ pb.tail - rig.matrix_world @ pb.head).length
    me = out.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    d = co - h0
    t = d @ Y / L
    rad = d - np.outer(d @ Y, Y)
    r = np.linalg.norm(rad, axis=1)
    path = np.array(f["path"], dtype=float)
    sel = np.where((t > path[:, 0].min() - 0.1) & (t < path[:, 0].max() + 0.1) & (r < f.get("rmax", 1.5)))[0]
    th = np.arctan2(rad[sel] @ X, rad[sel] @ Z)
    rs = r[sel]
    pu = t[sel] * L
    seg = np.hypot(np.diff(path[:, 0]) * L, np.radians(np.diff(path[:, 1])) * (rs.mean() if len(rs) else 0.5))
    cum = np.concatenate([[0], np.cumsum(seg)])
    best = np.full(len(sel), np.inf)
    pos = np.zeros(len(sel))
    for i in range(len(path) - 1):
        a0 = np.radians(path[i, 1])
        ang = a0 + (th - a0 + np.pi) % (2 * np.pi) - np.pi  # vertex angle on the branch nearest the segment
        pv = ang * rs
        au, av = path[i, 0] * L, a0 * rs
        bu, bv = path[i + 1, 0] * L, np.radians(path[i + 1, 1]) * rs
        du, dv = bu - au, bv - av
        k = np.clip(((pu - au) * du + (pv - av) * dv) / np.maximum(du * du + dv * dv, 1e-9), 0, 1)
        dist = np.hypot(pu - au - k * du, pv - av - k * dv)
        m = dist < best
        best[m] = dist[m]
        pos[m] = (cum[i] + k * seg[i])[m]
    return co, sel, best, pos, cum[-1]


def refine(out, rig, feats):
    """Local subdivision around every relief path: the decimated body is too coarse for a vein."""
    import numpy as np
    for f in feats:
        for _ in range(f.get("refine", 1)):
            co, sel, best, pos, length = _field(out, rig, f)
            near = set(sel[best < f.get("w", 0.12) * 2.5].tolist())
            if not near:
                break
            bm = bmesh.new()
            bm.from_mesh(out.data)
            bm.verts.ensure_lookup_table()
            edges = [e for e in bm.edges if e.verts[0].index in near and e.verts[1].index in near]
            bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, smooth=1.0)
            bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4])
            bm.to_mesh(out.data)
            bm.free()
    vg = out.vertex_groups.get("relief") or out.vertex_groups.new(name="relief")
    for f in feats:
        co, sel, best, pos, length = _field(out, rig, f)
        vg.add(sel[best < f.get("w", 0.12) * 2.5].tolist(), 1.0, "REPLACE")


def relief(out, rig, f):
    """Tendon or vein: raise the skin along a path given in the posed bone's own coordinates.
    path: [[t, deg], ...] with t along head -> tail (0..1) and deg around the bone axis (0 = bone +Z, 90 = bone +X;
      left-side convention, mirrored on _r bones). frame "palm" (forearm, hand): 0 = palm, 180 = back, +90 = thumb;
    h: height, w: gaussian half width (m, final size); rmax: only skin within this distance of the axis;
    refine: local subdivision passes first (default 1); ends fade out."""
    import numpy as np
    co, sel, best, pos, length = _field(out, rig, f)
    if not len(sel):
        print("WARNING relief %s: no skin" % f["bone"])
        return
    w, h = f.get("w", 0.12), f.get("h", 0.05)
    fade = np.clip(np.sin(np.pi * pos / max(length, 1e-6)) * 2.0, 0, 1)
    amp = h * np.exp(-(best / w) ** 2) * fade
    if f.get("vary"):  # a vein dips under the skin and swells again
        ph = (abs(hash(str(f["path"]))) % 628) / 100.0
        amp *= 1.0 - f["vary"] * 0.5 * (1 + np.sin(pos / max(w * 6, 1e-3) + ph))
    me = out.data
    me.update()
    nrm = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("normal", nrm)
    nrm = nrm.reshape(-1, 3)
    if os.environ.get("FIGURE_AXES"):
        print("RELIEF %s %s: %d verts raised" % (f["bone"], f["path"][0], (amp > h * 0.3).sum()))
    co[sel] += nrm[sel] * amp[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def shell(out, select, spans, pad):
    """Skin faces whose centre maps (select) into one of the spans [t0, t1], lifted by pad with Solidify and
    joined into the body: jewellery that follows the anatomy instead of a primitive that floats or sinks."""
    for t0, t1 in spans:
        bm = bmesh.new()
        bm.from_mesh(out.data)
        keep = set()
        for f in bm.faces:
            t = select(f.calc_center_median())
            if t is not None and t0 <= t <= t1:
                keep.add(f)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context="FACES")
        if not bm.faces:
            print("WARNING shell %.2f-%.2f: no faces" % (t0, t1))
            bm.free()
            continue
        # the face selection leaves a stair-stepped edge: relax the boundary loop before giving it thickness
        edge = [v for v in bm.verts if v.is_boundary]
        for _ in range(8):
            bmesh.ops.smooth_vert(bm, verts=edge, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        me = bpy.data.meshes.new("shell")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("shell", me)
        bpy.context.scene.collection.objects.link(ob)
        m = ob.modifiers.new("solid", "SOLIDIFY")
        m.thickness, m.offset, m.use_rim = pad, 1.0, True
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=m.name)
        out.select_set(True)
        bpy.context.view_layer.objects.active = out
        bpy.ops.object.join()


def ring_spans(t0, t1, n, fill=0.6):
    return [(t0, t1)] if n == 1 else \
        [(t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + fill) / n) for i in range(n)]


def band(out, rig, b):
    """Armband/bracelet around a posed bone: faces between t0 and t1 along head -> tail, within rmax of the axis.
    `rings`: n narrow bands spread over [t0, t1]."""
    pb = rig.pose.bones[b["bone"]]
    h, t = rig.matrix_world @ pb.head, rig.matrix_world @ pb.tail
    axis = t - h
    L2 = axis.length_squared
    rmax = b.get("rmax", 2.5)

    def select(c):
        k = (c - h).dot(axis) / L2
        return k if (c - (h + axis * k)).length < rmax else None
    shell(out, select, ring_spans(b["t0"], b["t1"], b.get("rings", 1)), b.get("pad", 0.12))


def drape(out, d, bvh):
    """Clean jewellery/cloth ribbon laid on the skin by ray casting, so it follows the anatomy with even edges.
    mode "top" (broad collar): rays fall straight down from z = 60 on an ellipse around the neck at `center`
      [x, y]; u = angle around the neck (deg, 0 = +x, -90 = front), v = radius (m), x stretched by sx.
    All drapes are cast on the bare body: give an upper layer a larger pad (lappets over the collar).
    sy_front: radius factor toward the front (keeps the collar edge on the chest top, no stair-step cut).
    zmin: drop hits below (rays slipping past the pectorals); smooth: relax passes on the hit grid.
    flat: lean the offset toward the ray direction (panels that should not follow every muscle).
    mode "front" (wig lappets, panels): rays go +y from y = -50; u = x, v = z (m).
    u, v: [from, to]; nu, nv: grid; pad: height over the skin; stripes: n raised bands along v (or along u with
    stripes_along "u"), stripe_h extra height; taper: v-end width factor (front mode, around the u middle)."""
    from mathutils import Vector
    nu, nv = d.get("nu", 64), d.get("nv", 16)
    (u0, u1), (v0, v1) = d["u"], d["v"]
    pad, sh, ns = d.get("pad", 0.12), d.get("stripe_h", 0.08), d.get("stripes", 0)
    along_u = d.get("stripes_along", "v") == "u"
    grid = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            fu, fv = i / nu, j / nv
            u, v = u0 + (u1 - u0) * fu, v0 + (v1 - v0) * fv
            if d["mode"] == "top":
                cx, cy = d["center"]
                th = math.radians(u)
                sy = d.get("sy_front", 1.0) if math.sin(th) < 0 else 1.0  # shorter reach over the chest
                org = Vector((cx + v * d.get("sx", 1.0) * math.cos(th), cy + v * sy * math.sin(th), 60.0))
                dirv = Vector((0.0, 0.0, -1.0))
            else:
                um = (u0 + u1) / 2
                u = um + (u - um) * (1 + (d.get("taper", 1.0) - 1) * fv)
                org, dirv = Vector((u, -50.0, v)), Vector((0.0, 1.0, 0.0))
            hit, nrm, _, _ = bvh.ray_cast(org, dirv)
            if hit is None or hit.z < d.get("zmin", -1e9):
                continue
            if d.get("flat"):  # lean the offset toward the ray: a flat panel instead of one following every muscle
                nrm = (nrm - dirv * d["flat"]).normalized()
            f = (fu if along_u else fv) * ns
            bump = sh if ns and (f - math.floor(f)) < d.get("fill", 0.55) else 0.0
            grid[i, j] = (hit, nrm, pad + bump)
    # relax the hit grid (keeps the ribbon even where the skin is steep or noisy)
    for _ in range(d.get("smooth", 0)):
        new = {}
        for (i, j), (h, n, o) in grid.items():
            nb = [grid[k] for k in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if k in grid]
            if len(nb) < 4:
                new[i, j] = (h, n, o)
                continue
            hs = sum((x[0] for x in nb), h * 0) / len(nb)
            ns = sum((x[1] for x in nb), n * 0) / len(nb)
            new[i, j] = (h * 0.5 + hs * 0.5, (n + ns).normalized(), o)
        grid = new
    # outer skin over the body, inner skin buried in it, rim joining them along the open edges
    keys = list(grid)
    idx = {k: n for n, k in enumerate(keys)}
    n0 = len(keys)
    verts = [grid[k][0] + grid[k][1] * grid[k][2] for k in keys] + [grid[k][0] - grid[k][1] * 0.08 for k in keys]
    faces, edges = [], {}
    for i in range(nu):
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if not all(k in idx for k in q):
                continue
            pts = [grid[k][0] for k in q]
            # a quad spanning two surfaces (skin and an arm behind it) would make a long spike
            if max((pts[a] - pts[(a + 1) % 4]).length for a in range(4)) > d.get("max_edge", 0.8):
                continue
            f = [idx[k] for k in q]
            faces.append(f)
            faces.append([n0 + v for v in reversed(f)])
            for a in range(4):
                e = (f[a], f[(a + 1) % 4])
                edges[tuple(sorted(e))] = None if tuple(sorted(e)) in edges else e
    for e in edges.values():
        if e:  # boundary edge
            faces.append([e[1], e[0], n0 + e[0], n0 + e[1]])
    me = bpy.data.meshes.new("drape")
    me.from_pydata(verts, [], faces)
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("drape", me)
    ob.matrix_world = out.matrix_world
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    out.select_set(True)
    bpy.context.view_layer.objects.active = out
    bpy.ops.object.join()
    print("DRAPE %s: %d of %d rays hit" % (d.get("name", d["mode"]), len(grid), (nu + 1) * (nv + 1)))


def export(spec, obj):
    path = repo(spec["out"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_apply=True,
                              export_normals=True, export_materials="EXPORT")
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    lo, hi = [min(v.co[i] for v in obj.data.vertices) for i in range(3)], \
             [max(v.co[i] for v in obj.data.vertices) for i in range(3)]
    print("FIGURE %s: %d tris, box %s .. %s" % (path, tris, [round(x, 2) for x in lo], [round(x, 2) for x in hi]))


def preview(spec, obj, opt):
    """Workbench render of the body (and context models) from the front 3/4, for fitting by eye."""
    for c in opt["context"]:
        bpy.ops.import_scene.gltf(filepath=repo(c))
    cam = dict(spec.get("preview_cam", {}), **opt.get("cam", {}))
    lo = Vector([min(v.co[i] for v in obj.data.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in obj.data.vertices) for i in range(3)])
    ctr = Vector(cam.get("target", list((lo + hi) / 2)))
    yaw, pitch, dist = (math.radians(cam.get("yaw", 20)), math.radians(cam.get("pitch", 5)), cam.get("dist", 70))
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
    sc.render.filepath = repo(opt["preview"])
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", sc.render.filepath)


def main():
    opt = args()
    spec = json.load(open(repo(opt["spec"]), encoding="utf-8"))
    clear()
    body, rig = fit(spec)
    deform(spec, body, rig)
    pose(spec, body, rig)
    obj = bake(spec, body, rig)
    bpy.data.objects.remove(body)
    bpy.data.objects.remove(rig)
    for o in [o for o in bpy.data.objects if o.name.startswith("T_")]:
        bpy.data.objects.remove(o)
    export(spec, obj)
    if opt["preview"]:
        preview(spec, obj, opt)


main()
