"""Check a creation plan's geometry (<piece>.plano.json) against itself and against the reference image's camera.

The JSON is the source of truth for parts (boxes, positions, materials, image boxes); the .plano.md keeps the prose
(materials, imperfections, look) and gets its parts tables regenerated from the JSON with --write.

Usage:
  python tools/plan_check.py <piece>.plano.json [--fit-camera] [--write] [--model-plans]

  (no flag)       run the checks, print the report, exit 1 if there are errors
  --fit-camera    fit the camera (position, target, vertical fov) to the parts' image boxes and print it
                  (stored in the JSON with --write)
  --write         save the fitted camera (if any) and regenerate the parts tables of <piece>.plano.md between
                  <!-- parts:begin --> and <!-- parts:end -->
  --model-plans   write one sub-plan per model: modelos/<model>.plano.md, or <model>.model.plano.md when the model
                  has the piece's own name (its parts, materials and imperfection
                  lines), including the selected backend and dependencies

Checks:
  - unique ids, children (P1.4.a) have a parent, every material used and defined
  - support: a part with z0 > 0 must rest on something ("rests_on": id or "ground"): z0 = top of the support
    (tolerance 0.15 m) and footprints overlap
  - overlaps: two unrelated parts whose boxes interpenetrate more than 0.3 m on every axis (small overlaps are
    wanted: Sculta parts that touch must overlap a few cm). Related = parent/child, rests_on, "contacts", "inside"
  - camera: every part with "image_box" is projected with the plan camera; reports IoU and size ratio, and the
    median ratio (a global scale or distance error shows up there)
  - prints the validate.json shot (--cam=yaw,pitch,dist,fx,fy,fz --fov=deg, resolution of the image) that renders
    the scene from the reference camera

plano.json (Sculta coordinates, metres, Z-up, front = -y; image boxes in ORIGINAL image pixels, as on the
tools/image_tiles.py rulers):
  {
    "image": "divine_triad_temple.ref.png", "image_size": [1448, 1086],
    "camera": {"position": [0, -65, 3.2], "target": [0, 0, 12], "fov_v": 45},
    "ruler": ["stairs 9 m wide = 174 px at y=0"],
    "materials": {"sandstone": "carved sandstone", ...},
    "parts": [
      {"id": "P1.1", "name": "terrace body", "model": "terrace", "size": [51, 26, 3.8], "at": [-3, 13], "z0": 0,
       "material": "sandstone", "bevel": "0.06", "qty": 1, "mirror_x": false, "rests_on": "ground",
       "contacts": ["P2.2"], "image_box": [x0, y0, x1, y1], "shape": "box", "notes": "..."}
    ]
  }
  "size" is always the axis-aligned bounding box; "mirror_x": true adds the copy at -x (qty counts both), whose
  image box, if visible, goes in "image_box_mirror".
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

TOL_Z = 0.15
MIN_PEN = 0.3
BEGIN, END = "<!-- parts:begin -->", "<!-- parts:end -->"


# --- geometry -----------------------------------------------------------------------------------------
def boxes(parts):
    """Expand mirrored parts. Returns list of (part, (min, max)); a mirrored copy is a dict with "_mirror": True."""
    out = []
    for p in parts:
        sx, sy, sz = p["size"]
        x, y = p["at"]
        z0 = p.get("z0", 0.0)
        out.append((p, (np.array([x - sx / 2, y - sy / 2, z0]), np.array([x + sx / 2, y + sy / 2, z0 + sz]))))
        if p.get("mirror_x"):
            q = {**p, "_mirror": True, "image_box": p.get("image_box_mirror")}
            if q["image_box"] is None:
                del q["image_box"]
            out.append((q, (np.array([-x - sx / 2, y - sy / 2, z0]), np.array([-x + sx / 2, y + sy / 2, z0 + sz]))))
    return out


def cam_basis(cam):
    c = np.array(cam["position"], float)
    f = np.array(cam["target"], float) - c
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return c, r, u, f


def project_box(cam, size_px, lo, hi):
    c, r, u, f = cam_basis(cam)
    w, h = size_px
    fy = (h / 2) / math.tan(math.radians(cam["fov_v"]) / 2)
    pts = []
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            for z in (lo[2], hi[2]):
                d = np.array([x, y, z]) - c
                zc = d @ f
                if zc < 0.1:
                    continue
                pts.append((w / 2 + fy * (d @ r) / zc, h / 2 - fy * (d @ u) / zc))
    if not pts:
        return None
    xs, ys = zip(*pts)
    return [min(xs), min(ys), max(xs), max(ys)]


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def godot_cam(cam):
    """Plan camera (Sculta) -> SceneBase --cam=yaw,pitch,dist,fx,fy,fz (Godot: (x, z, -y)), cam_origin = 0."""
    p = np.array(cam["position"], float)
    t = np.array(cam["target"], float)
    gp = np.array([p[0], p[2], -p[1]])
    gt = np.array([t[0], t[2], -t[1]])
    off = gp - gt
    dist = float(np.linalg.norm(off))
    yaw = math.atan2(off[0], off[2])
    pitch = math.asin(off[1] / dist)
    return f"--cam={yaw:.4f},{pitch:.4f},{dist:.2f},{gt[0]:.2f},{gt[1]:.2f},{gt[2]:.2f}", f"--fov={cam['fov_v']:.2f}"


# --- checks -------------------------------------------------------------------------------------------
def related(a, b, by_id):
    if a["id"] == b["id"]:
        return True
    if a["id"].startswith(b["id"] + ".") or b["id"].startswith(a["id"] + "."):
        return True
    for x, y in ((a, b), (b, a)):
        if x.get("rests_on") == y["id"] or y["id"] in x.get("contacts", []) or x.get("inside") == y["id"]:
            return True
    return False


BACKENDS = {"sculta", "blender_figure", "blender_face", "blender_sculpt", "blender_rocks",
            "blender_brush", "blender_soft_goods", "relief_panel", "project_relief", "asset", "bake_maps"}


def production(plan):
    """Topological order. Old plans without a production table remain valid."""
    models = list(dict.fromkeys(p.get("model", "scene") for p in plan["parts"]))
    table = plan.get("production", {})
    if not isinstance(table, dict):
        raise ValueError("production must be an object")
    routes = {}

    def add(name, stack):
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError(f"invalid model name {name}")
        if name in routes:
            return
        if name in stack or (name not in table and (name not in models or "production" in plan)):
            raise ValueError(f"missing or circular route: {stack + [name]}")
        spec = table.get(name, dict(backend="sculta", source=f"modelos/{name}.sculta", output=f"modelos/{name}.glb"))
        if not isinstance(spec, dict) or not isinstance(spec.get("backend"), str) or spec["backend"] not in BACKENDS:
            raise ValueError(f"{name}: unsupported backend")
        for field in ("source", "output"):
            path = spec.get(field)
            if not isinstance(path, str) or not path or Path(path).anchor or ".." in Path(path).parts:
                raise ValueError(f"{name}: invalid {field}")
        for field in ("references", "validation", "depends_on"):
            values = spec.get(field, [])
            if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                raise ValueError(f"{name}: invalid {field}")
        for dep in spec.get("depends_on", []):
            add(dep, stack + [name])
        routes[name] = spec

    for model in models + list(table):
        add(model, [])
    return routes


def check(plan):
    errors, warns, info = [], [], []
    try:
        production(plan)
    except ValueError as error:
        errors.append(str(error))
    parts = plan["parts"]
    by_id = {}
    for p in parts:
        if p["id"] in by_id:
            errors.append(f"duplicate id {p['id']}")
        by_id[p["id"]] = p
    for p in parts:
        parent = p["id"].rsplit(".", 1)[0]
        if "." in p["id"] and parent not in by_id and not re.fullmatch(r"P\d+\.\d+", p["id"]):
            warns.append(f"{p['id']}: parent {parent} not in the plan")
    mats = plan.get("materials", {})
    used = {p.get("material") for p in parts}
    for m in sorted(x for x in used if x and x not in mats):
        errors.append(f"material '{m}' used but not defined in materials")
    for m in sorted(set(mats) - used):
        warns.append(f"material '{m}' defined but not used")

    bx = boxes(parts)
    tops = {}
    for p, (lo, hi) in bx:
        tops.setdefault(p["id"], []).append((lo, hi))
    for p, (lo, hi) in bx:
        sup = p.get("rests_on")
        if sup is None:
            if lo[2] > 0.05:
                warns.append(f"{p['id']} starts at z={lo[2]:.2f} but has no rests_on (floating?)")
            continue
        if sup == "ground":
            if lo[2] > 0.5:
                errors.append(f"{p['id']} rests on ground but z0={lo[2]:.2f}")
            continue
        if sup not in tops:
            errors.append(f"{p['id']}: rests_on {sup} does not exist")
            continue
        ok = False
        for slo, shi in tops[sup]:
            over = min(hi[0], shi[0]) > max(lo[0], slo[0]) and min(hi[1], shi[1]) > max(lo[1], slo[1])
            if over and abs(lo[2] - shi[2]) <= TOL_Z:
                ok = True
        if not ok:
            stop = max(s[1][2] for s in tops[sup])
            errors.append(f"{p['id']} z0={lo[2]:.2f} does not sit on {sup} (top z={stop:.2f}) or footprints miss")

    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            (a, (alo, ahi)), (b, (blo, bhi)) = bx[i], bx[j]
            if related(a, b, by_id):
                continue
            pen = np.minimum(ahi, bhi) - np.maximum(alo, blo)
            if (pen > MIN_PEN).all():
                errors.append(f"{a['id']} and {b['id']} interpenetrate {pen[0]:.1f} x {pen[1]:.1f} x {pen[2]:.1f} m "
                              "(add rests_on/contacts/inside if intended)")

    cam = plan.get("camera")
    size_px = plan.get("image_size")
    ratios = []
    rows = []
    if cam and size_px:
        for p, (lo, hi) in bx:
            if "image_box" not in p:
                continue
            pr = project_box(cam, size_px, lo, hi)
            ib = p["image_box"]
            if pr is None:
                errors.append(f"{p['id']} is behind the camera")
                continue
            ratio = ((pr[2] - pr[0]) * (pr[3] - pr[1]) / max(1, (ib[2] - ib[0]) * (ib[3] - ib[1]))) ** 0.5
            ratios.append(ratio)
            v = iou(pr, ib)
            rows.append((p["id"] + (" (mirror)" if p.get("_mirror") else ""), v, ratio, pr, ib))
            if v < 0.5 or not 0.75 <= ratio <= 1.33:
                warns.append(f"{p['id']}: projected box {[round(x) for x in pr]} vs image {ib} (IoU {v:.2f}, size x{ratio:.2f})")
        if ratios:
            info.append(f"camera: {len(ratios)} parts projected, median size ratio x{np.median(ratios):.2f}, "
                        f"mean IoU {np.mean([r[1] for r in rows]):.2f}")
        a, b = godot_cam(cam)
        info.append("validate.json shot: " + json.dumps({"name": "reference", "args": [a, b],
                                                       "resolution": f"{size_px[0]}x{size_px[1]}",
                                                       "ref": plan.get("image", "")}, ensure_ascii=False))
    return errors, warns, info, rows


# --- camera fit ---------------------------------------------------------------------------------------
def fit_camera(plan):
    bx = [(p, lh) for p, lh in boxes(plan["parts"]) if "image_box" in p]
    size_px = plan["image_size"]
    cam0 = plan.get("camera") or {"position": [0, -60, 2], "target": [0, 0, 10], "fov_v": 45}
    x0 = np.array([*cam0["position"], *cam0["target"], cam0["fov_v"]], float)
    diag = math.hypot(*size_px)

    def cost(x):
        cam = {"position": x[:3], "target": x[3:6], "fov_v": float(np.clip(x[6], 5, 120))}
        e = 0.0
        for p, (lo, hi) in bx:
            pr = project_box(cam, size_px, lo, hi)
            if pr is None:
                e += 4.0
                continue
            e += sum(((a - b) / diag) ** 2 for a, b in zip(pr, p["image_box"]))
        return e

    # Nelder-Mead, plain numpy
    n = len(x0)
    steps = np.array([5, 5, 1, 3, 3, 3, 5], float)
    simplex = [x0] + [x0 + np.eye(n)[i] * steps[i] for i in range(n)]
    vals = [cost(s) for s in simplex]
    for _ in range(4000):
        order = np.argsort(vals)
        simplex = [simplex[i] for i in order]
        vals = [vals[i] for i in order]
        if vals[-1] - vals[0] < 1e-10:
            break
        cen = np.mean(simplex[:-1], axis=0)
        xr = cen + (cen - simplex[-1])
        fr = cost(xr)
        if fr < vals[0]:
            xe = cen + 2 * (cen - simplex[-1])
            fe = cost(xe)
            simplex[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            simplex[-1], vals[-1] = xr, fr
        else:
            xc = cen + 0.5 * (simplex[-1] - cen)
            fc = cost(xc)
            if fc < vals[-1]:
                simplex[-1], vals[-1] = xc, fc
            else:
                simplex = [simplex[0] + 0.5 * (s - simplex[0]) for s in simplex]
                vals = [cost(s) for s in simplex]
    best = simplex[int(np.argmin(vals))]
    return {"position": [round(float(v), 2) for v in best[:3]], "target": [round(float(v), 2) for v in best[3:6]],
            "fov_v": round(float(np.clip(best[6], 5, 120)), 2)}, float(min(vals)), float(cost(x0))


def md_of(json_path):
    return json_path.with_name(json_path.name.removesuffix(".json") + ".md")


# --- markdown -----------------------------------------------------------------------------------------
def fmt(v):
    return str(v).replace(".", ",")


def parts_table(parts):
    rows = ["| ID | Elemento | Forma | Caixa x × y × z (m) | Centro (x, y) · z0 | Apoio | Qtd | Material | Chanfro/raio | Onde na imagem (px) | Notas |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in parts:
        size = " × ".join(fmt(v) for v in p["size"])
        at = f"({fmt(p['at'][0])}{' e espelho' if p.get('mirror_x') else ''}, {fmt(p['at'][1])}) · {fmt(p.get('z0', 0))}"
        ib = p.get("image_box")
        rows.append(f"| {p['id']} | {p['name']} | {p.get('shape', 'caixa')} | {size} | {at} | {p.get('rests_on', '—')} | "
                    f"{p.get('qty', 1)} | {p.get('material', '—')} | {fmt(p.get('bevel', '—'))} | "
                    f"{ib if ib else '—'} | {p.get('notes', '')} |")
    return rows


def write_md(md_path, plan):
    text = md_path.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        print(f"warning: {md_path.name} has no {BEGIN} ... {END} markers; tables not written")
        return
    blocks = []
    models = list(dict.fromkeys(p.get("model", "scene") for p in plan["parts"]))
    for m in models:
        blocks += [f"### `{m}`", "", *parts_table([p for p in plan["parts"] if p.get("model", "scene") == m]), ""]
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    md_path.write_text(head + BEGIN + "\n<!-- generated by tools/plan_check.py --write from the .plano.json; edit the JSON -->\n\n"
                       + "\n".join(blocks) + END + tail, encoding="utf-8")


def model_plans(json_path, plan):
    md = md_of(json_path)
    text = md.read_text(encoding="utf-8") if md.exists() else ""
    if BEGIN in text and END in text:  # drop the generated tables, keep the hand-written rows
        text = text.split(BEGIN, 1)[0] + text.split(END, 1)[1]
    lines = text.splitlines()
    out_dir = json_path.parent
    written = []
    routes = production(plan)
    for m, route in routes.items():
        parts = [p for p in plan["parts"] if p.get("model", "scene") == m]
        ids = [p["id"] for p in parts]
        mats = sorted({p.get("material") for p in parts if p.get("material")})
        wear = [l for l in lines if re.match(r"\| (P[\d.a-z]+)", l)
                and any(re.match(r"\| " + re.escape(i) + r"[ .|,]", l) for i in ids)]
        wear = [l for l in wear if l.count("|") <= 6]  # imperfection rows (4 columns), not parts rows
        groups = {re.match(r"P\d+", i).group(0) for i in ids if re.match(r"P\d+", i)}
        detail = [l for l in lines if l.count("|") > 6 and re.match(r"\| (P\d+)[.\s]", l)
                  and re.match(r"\| (P\d+)", l).group(1) in groups]
        body = [f"# Sub-plano: `{m}`", "",
                f"Gerado por `tools/plan_check.py --model-plans` a partir de `{json_path.name}` (não editar à mão).",
                f"Plano geral: `{md.name}` (materiais, aparência, ordem de construção).", "",
                f"Técnica `{route['backend']}` · `{route['source']}` → `{route['output']}`",
                *[f"- {key} — {', '.join(route[key])}" for key in ("depends_on", "references", "validation") if route.get(key)],
                "", "Coordenadas do plano geral (Sculta, m, Z-up,",
                "frente = −y); se o modelo for instanciado em outro lugar, subtraia a origem do grupo.", "",
                "## Partes", ""]
        if parts:
            body += [*parts_table(parts), "", "## Materiais", "",
                     *[f"- `{x}`: {plan.get('materials', {}).get(x, '')}" for x in mats], ""]
        else:
            parents = [name for name, spec in routes.items() if m in spec.get("depends_on", [])]
            body += [f"Componente de {', '.join(parents)}. Confira os marcos na fonte e a caixa do conjunto.", ""]
        if detail:
            body += ["## Detalhes (tabela §3 do plano geral, mesmos grupos)", "", *detail, ""]
        if wear:
            body += ["## Imperfeições (do plano geral)", "", "| ID alvo | Tipo | Onde | Tamanho |", "|---|---|---|---|", *wear, ""]
        path = out_dir / f"{m}.plano.md"
        if path.resolve() == md.resolve():  # model named like the piece: never overwrite the general plan
            path = out_dir / f"{m}.model.plano.md"
        path.write_text("\n".join(body), encoding="utf-8")
        written.append(path.name)
    return written


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 1:
        sys.exit(__doc__)
    path = Path(args[0])
    plan = json.loads(path.read_text(encoding="utf-8"))
    if "--fit-camera" in flags:
        cam, after, before = fit_camera(plan)
        print(f"fitted camera: {json.dumps(cam)}  (cost {before:.4f} -> {after:.4f})")
        plan["camera"] = cam
    errors, warns, info, rows = check(plan)
    if rows:
        print("| id | IoU | size | projected px | image px |")
        for i, v, r, pr, ib in rows:
            print(f"| {i} | {v:.2f} | x{r:.2f} | {[round(x) for x in pr]} | {ib} |")
    for x in info:
        print("INFO", x)
    for x in warns:
        print("WARN", x)
    for x in errors:
        print("ERROR", x)
    print(f"{len(errors)} errors, {len(warns)} warnings")
    if errors:
        return 1
    if "--write" in flags:
        path.write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        write_md(md_of(path), plan)
    if "--model-plans" in flags:
        print("sub-plans:", ", ".join(model_plans(path, plan)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
