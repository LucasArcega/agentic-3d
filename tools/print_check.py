"""Check a 3D-printable Sculta model against its dimension spec (<piece>.spec.json) and the printer profile.

The spec is the source of truth for every functional measurement; the .sculta is written from the targets this
tool prints (--targets) and then checked against the exported mesh, so nothing is accepted "by eye".

Usage:
  python tools/print_check.py <piece>.spec.json             check, export print/<piece>.3mf/.stl/.svg/.png
                                                            (4-view preview), write print/<piece>.report.md
  python tools/print_check.py <piece>.spec.json --targets   print the modeled size of every bore (nominal + fit gap
                                                            + hole compensation) before modeling; changes nothing
  python tools/print_check.py <piece>.spec.json --coupon    write and compile print/<piece>.coupon.sculta: a small
                                                            test plate with each bore at target -0.1 / target / +0.1

Exit code 1 if any check is an ERROR (dimension out of tolerance, not watertight, off the bed, too thin, ...).

Spec (millimetres, Sculta coordinates: Z-up, z=0 is the build plate, model each part in its PRINT orientation):
  {
    "piece": "bracket", "sculta": "bracket.sculta",           # .sculta path relative to the spec
    "printer": "bambu_a1", "material": "pla",                 # shared/print_profiles/<printer>.json
    "layer_mm": 0.2, "nozzle_mm": 0.4,                        # optional overrides of the profile
    "purpose": "...", "orientation": "flat side down",
    "dims": [
      {"id": "D1", "what": "length", "kind": "size", "part": "bracket", "axis": "x", "value": 40, "tol": 0.1},
      {"id": "D2", "what": "top face", "kind": "plane", "part": "bracket", "axis": "z", "value": 4, "tol": 0.05},
      {"id": "H1", "what": "M5 bolt hole", "kind": "bore", "part": "bracket", "axis": "z", "at": [-12, 0, 2],
       "hardware": "M5", "use": "bolt_clearance_d", "tol": 0.05},                # ISO table + hole compensation
      {"id": "H2", "what": "8 mm shaft", "kind": "bore", "part": "bracket", "axis": "z", "at": [12, 0, 2],
       "nominal_d": 8, "fit": "slide", "tol": 0.05},                              # nominal + fit gap + compensation
      {"id": "H3", "kind": "bore", ..., "target_d": 6.2},                         # explicit modeled diameter
      {"id": "B1", "what": "printed pin", "kind": "boss", "part": "lid", "axis": "z", "at": [..], "value": 7.8,
       "tol": 0.05},
      {"id": "S1", "what": "hole spacing", "kind": "spacing", "a": "H1", "b": "H2", "value": 24, "tol": 0.1},
      {"id": "W1", "kind": "wall_min", "part": "bracket", "min": 1.6},
      {"id": "F1", "what": "lid on box", "kind": "clearance", "a": "box", "b": "lid",
       "b_rot": [180, 0, 0], "b_move": [0, 0, 30], "min": 0.1, "max": 0.2}       # radial gap, assembled position
    ]
  }
  Bore diameters are compared using the INSCRIBED circle of the faceted hole (what a bolt actually has to pass);
  the facet count is read from the mesh.
"""
import json
import math
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PROFILES = ROOT / "shared" / "print_profiles"
AXES = {"x": 0, "y": 1, "z": 2}
EPS = 1e-3


# --- helpers ------------------------------------------------------------------------------------------
def sculta(args, cwd):
    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        sys.exit("npx not found")
    r = subprocess.run([npx, "-y", "sculta-3d", *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, r.stdout, r.stderr


def load_stl(path):
    data = Path(path).read_bytes()
    n = struct.unpack("<I", data[80:84])[0]
    if 84 + n * 50 == len(data):
        rec = np.frombuffer(data[84:84 + n * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)),
                                                                   ("a", "<u2")]))
        tris = rec["v"].astype(np.float64)
    else:  # ASCII
        vals = re.findall(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data.decode("ascii", "replace"))
        tris = np.array(vals, dtype=np.float64).reshape(-1, 3, 3)
    e1, e2 = tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    cr = np.cross(e1, e2)
    area = np.linalg.norm(cr, axis=1) / 2
    normal = cr / np.maximum(np.linalg.norm(cr, axis=1, keepdims=True), 1e-12)
    return tris, normal, area


def parse_vec(s):
    return [float(x) for x in s.strip("[]").split(",")]


def parse_queries(text):
    """features(...) and clearance(...) blocks from sculta's text output."""
    feats, clears = {}, {}
    cur = None
    for line in text.splitlines():
        m = re.match(r"query: features\((\w+)\): (.*)", line)
        if m:
            cur = {"bores": [], "bosses": []}
            for k, v in re.findall(r"(\w+)=(\[[^\]]*\]|\S+)", m.group(2)):
                cur[k] = parse_vec(v) if v.startswith("[") else (float(v) if re.match(r"^-?[\d.]+$", v) else v)
            feats[m.group(1)] = cur
            continue
        m = re.match(r"query: clearance\((\w+), (\w+)\): (\w+)(.*)", line)
        if m:
            d = re.search(r"min_dist=(-?[\d.]+)", m.group(4))
            clears[(m.group(1), m.group(2))] = (m.group(3), float(d.group(1)) if d else None, line.strip())
            cur = None
            continue
        m = re.match(r"\s+(bore|boss|\w+) axis=([+-])(\w) r=([\d.]+) d=([\d.]+) h=([\d.]+) center=(\[[^\]]*\])", line)
        if m and cur is not None:
            c = {"type": m.group(1), "axis": m.group(3), "r": float(m.group(4)), "d": float(m.group(5)),
                 "h": float(m.group(6)), "center": parse_vec(m.group(7))}
            (cur["bores"] if c["type"] == "bore" else cur["bosses"]).append(c)
    return feats, clears


def facet_count(verts, cyl):
    """Number of facets of a cylinder in the mesh (distinct vertex angles on its radius)."""
    a = AXES[cyl["axis"]]
    o = [i for i in range(3) if i != a]
    c = np.array(cyl["center"])
    rel = verts - c
    along = np.abs(rel[:, a]) <= cyl["h"] / 2 + 0.01
    rad = np.hypot(rel[:, o[0]], rel[:, o[1]])
    sel = along & (np.abs(rad - cyl["r"]) < max(0.005, cyl["r"] * 0.002))
    if sel.sum() < 6:
        return None
    ang = np.round(np.degrees(np.arctan2(rel[sel, o[1]], rel[sel, o[0]])) / 0.05) * 0.05
    n = len(np.unique(np.mod(ang, 360.0)))
    return n if 6 <= n <= 1024 else None


def segs_for(d, max_err=0.01):
    """Facets needed so the inscribed diameter loses at most max_err mm."""
    return max(16, math.ceil(math.pi / math.acos(max(1e-9, 1 - max_err / max(d, 1e-6)))))


# --- spec -> targets ----------------------------------------------------------------------------------
def load_context(spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    prof = json.loads((PROFILES / f"{spec.get('printer', 'bambu_a1')}.json").read_text(encoding="utf-8"))
    hw = json.loads((PROFILES / "hardware_iso.json").read_text(encoding="utf-8"))["metric"]
    mat_key = spec.get("material", "pla")
    if mat_key not in prof["materials"]:
        sys.exit(f"material {mat_key!r} not in profile {prof['printer']} ({', '.join(prof['materials'])})")
    return spec, prof, prof["materials"][mat_key], hw


def bore_target(d, mat, hw):
    """(target modeled diameter, explanation) for a bore dim."""
    comp = mat["hole_comp_d"] + (mat["hole_comp_horizontal_extra_d"] if d.get("axis", "z") != "z" else 0)
    if "target_d" in d:
        return float(d["target_d"]), "explicit target_d"
    if "hardware" in d:
        size = hw[d["hardware"]]
        use = d.get("use", "bolt_clearance_d")
        base = size[use]
        return base + comp, f"{d['hardware']} {use} {base} + hole comp {comp:.2f}"
    base = float(d["nominal_d"])
    gap = mat["fits"][d.get("fit", "slide")]
    return base + gap + comp, f"nominal {base} + {d.get('fit', 'slide')} gap {gap} + hole comp {comp:.2f}"


def print_targets(spec, mat, hw):
    print(f"material {spec.get('material', 'pla')}: hole comp {mat['hole_comp_d']} (+{mat['hole_comp_horizontal_extra_d']} "
          f"horizontal), fits {mat['fits']}")
    print("| id | what | axis | modeled d | segs >= | from |")
    print("|---|---|---|---|---|---|")
    for d in spec.get("dims", []):
        if d.get("kind") == "bore":
            t, why = bore_target(d, mat, hw)
            print(f"| {d['id']} | {d.get('what', '')} | {d.get('axis', 'z')} | {t:.2f} | {segs_for(t)} | {why} |")


# --- coupon -------------------------------------------------------------------------------------------
def write_coupon(spec_path, spec, mat, hw):
    bores = [d for d in spec.get("dims", []) if d.get("kind") == "bore"]
    if not bores:
        sys.exit("no bores in the spec: nothing to calibrate")
    rows = []
    for d in bores:
        t, _ = bore_target(d, mat, hw)
        rows.append((d["id"], [round(t - 0.1, 2), round(t, 2), round(t + 0.1, 2)]))
    pitch = max(max(v) for _, v in rows) + 4
    w, h = pitch * 3 + 4, pitch * len(rows) + 4
    out_dir = Path(spec_path).parent / "print"
    out_dir.mkdir(exist_ok=True)
    piece = spec["piece"]
    lines = ["# Generated by tools/print_check.py --coupon: hole fit test, print flat, 3 mm thick.",
             "# Columns left to right: target -0.1, target, +0.1 mm. Rows from front (-y) to back follow the ids:",
             f"# {', '.join(i for i, _ in rows)}. A notch on the left edge marks the first row.",
             'units("mm")',
             f"coupon = box({w:.2f}, {h:.2f}, 3, z0=0)"]
    for r, (_, ds) in enumerate(rows):
        y = -h / 2 + 2 + pitch * (r + 0.5)
        for c, dd in enumerate(ds):
            x = -w / 2 + 2 + pitch * (c + 0.5)
            lines.append(f"  | cut(cyl({dd / 2:.3f}, 10, segs={segs_for(dd)}, at=({x:.2f}, {y:.2f}, 1.5)))")
    y0 = -h / 2 + 2 + pitch * 0.5
    lines.append(f"  | cut(box(2, 1.2, 10, at=({-w / 2:.2f}, {y0:.2f}, 1.5)))")
    lines.append('  | mat("pla")')
    src = out_dir / f"{piece}.coupon.sculta"
    src.write_text("\n".join(lines) + "\n", encoding="utf-8")
    code, out, err = sculta(["eval", "--scene", "--unit", "mm", "--out", f"{piece}.coupon.3mf", src.name], out_dir)
    print(out.strip() or err.strip())
    print(f"coupon: {src} -> {out_dir / (piece + '.coupon.3mf')}")
    for i, ds in rows:
        print(f"  {i}: {ds}")
    return code


# --- main check ---------------------------------------------------------------------------------------
def check(spec_path, spec, prof, mat, hw):
    errors, warns, infos, table = [], [], [], []
    spec_dir = Path(spec_path).resolve().parent
    src = (spec_dir / spec["sculta"]).resolve()
    piece = spec["piece"]
    out_dir = spec_dir / "print"
    out_dir.mkdir(exist_ok=True)
    nozzle = spec.get("nozzle_mm", prof["nozzle_mm"])
    layer = spec.get("layer_mm", prof["layer_mm"])
    line_w = nozzle * prof.get("line_width_factor", 1.05)
    max_oh = spec.get("max_overhang_deg", mat.get("max_overhang_deg", prof["max_overhang_deg"]))

    text = src.read_text(encoding="utf-8")
    if not re.search(r'units\(\s*"mm"\s*\)', text):
        errors.append(f'{src.name} does not declare units("mm") on top: every number must be millimetres')

    # 1. run sculta once with all queries appended (checked copy next to the source, deleted afterwards)
    stats = json.loads(sculta(["eval", "--scene", "--json", "--unit", "mm", src.name], src.parent)[1] or "{}")
    if not stats.get("ok"):
        errors.append(f"sculta eval failed: {stats.get('text') or stats}")
        return finish(errors, warns, infos, table, spec, out_dir, piece, None)
    parts = stats["parts"]
    extra = ["", "# --- print_check queries ---"] + [f"features({p})" for p in parts]
    clear_dims = [d for d in spec.get("dims", []) if d.get("kind") == "clearance"]
    for k, d in enumerate(clear_dims):
        b = d["b"]
        if d.get("b_rot") or d.get("b_move"):
            tf = d["b"]
            if d.get("b_rot"):
                tf += " | rot({}, {}, {})".format(*d["b_rot"])
            if d.get("b_move"):
                tf += " | move({}, {}, {})".format(*d["b_move"])
            b = f"_pc{k}"
            extra.append(f"{b} = {tf}")
        extra.append(f"clearance({d['a']}, {b})")
        d["_b"] = b
    tmp = src.parent / f".{src.stem}.print_check.sculta"
    tmp.write_text(text + "\n" + "\n".join(extra) + "\n", encoding="utf-8")
    try:
        code, out, err = sculta(["eval", "--scene", "--json", "--unit", "mm", "--critique", tmp.name], src.parent)
    finally:
        tmp.unlink(missing_ok=True)
    q = json.loads(out or "{}")
    feats, clears = parse_queries(q.get("text", ""))

    # 2. export the print files from the untouched source
    for args in (["--out", f"{piece}.3mf", "--draw", f"{piece}.svg"], ["--out", f"{piece}.stl"]):
        c, o, e = sculta(["eval", "--scene", "--unit", "mm", *args, str(src)], out_dir)
        if c != 0:
            errors.append(f"export {' '.join(args)} failed: {(o + e).strip()[:300]}")
    sculta(["render", "--scene", "--view", "quad", "--size", "768", "--out", f"{piece}.png", str(src)], out_dir)
    stl = out_dir / f"{piece}.stl"
    if not stl.exists():
        return finish(errors, warns, infos, table, spec, out_dir, piece, None)
    tris, normal, area = load_stl(stl)
    verts = np.unique(np.round(tris.reshape(-1, 3), 5), axis=0)

    # 3. mesh health, bed and plate layout
    vol = 0.0
    bmin = np.min([p["bbox_min"] for p in parts.values()], axis=0)
    bmax = np.max([p["bbox_max"] for p in parts.values()], axis=0)
    for name, p in parts.items():
        vol += p["volume"]
        if not p.get("watertight") or p.get("non_manifold_edges") or p.get("boundary_edges"):
            errors.append(f"{name}: mesh not watertight/manifold (NM edges {p.get('non_manifold_edges')}, "
                          f"boundary {p.get('boundary_edges')})")
        if p.get("components", 1) > 1:
            errors.append(f"{name}: {p['components']} separate shells (a loose piece would fall off the print)")
        if abs(p["bbox_min"][2]) > EPS:
            errors.append(f"{name}: bottom at z={p['bbox_min'][2]:.3f}, must sit on the plate (z=0)")
    names = list(parts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = parts[names[i]], parts[names[j]]
            if all(a["bbox_min"][k] < b["bbox_max"][k] and b["bbox_min"][k] < a["bbox_max"][k] for k in (0, 1)):
                warns.append(f"{names[i]} and {names[j]} overlap on the plate (XY): they would print fused; "
                             f"spread them in the .sculta (assembly goes in clearance b_move/b_rot)")
    size = bmax - bmin
    room = np.array(prof["build_volume_mm"]) - np.array([2 * prof["bed_margin_mm"]] * 2 + [0])
    if np.any(size > room):
        errors.append(f"plate layout {size.round(2).tolist()} mm exceeds the {prof['printer']} volume "
                      f"{room.tolist()} (with margin)")
    infos.append(f"plate footprint {size.round(2).tolist()} mm, solid volume {vol / 1000:.1f} cm3 "
                 f"(<= {vol / 1000 * mat['density_g_cm3']:.0f} g of {mat['label']} at 100% infill)")

    # 4. walls
    for name, f in feats.items():
        wm = f.get("wall_min")
        if isinstance(wm, float):
            if wm < line_w * prof["min_wall_perimeters"] - EPS:
                errors.append(f"{name}: thinnest wall {wm:.2f} mm < {prof['min_wall_perimeters']} lines "
                              f"({line_w * prof['min_wall_perimeters']:.2f} mm with a {nozzle} nozzle)")
            elif wm < line_w * prof["good_wall_perimeters"] - EPS:
                warns.append(f"{name}: thinnest wall {wm:.2f} mm < {prof['good_wall_perimeters']} lines "
                             f"({line_w * prof['good_wall_perimeters']:.2f} mm): weak")

    # 5. overhangs, ceilings, layer quantization, bed contact
    z0 = bmin[2]
    nz = normal[:, 2]
    cz = tris[:, :, 2].mean(axis=1)
    off_bed = cz > z0 + 0.01
    limit = -math.sin(math.radians(max_oh))
    oh = off_bed & (nz < limit) & (nz > -0.999)
    if area[oh].sum() > 1.0:
        warns.append(f"overhangs steeper than {max_oh} deg: {area[oh].sum():.0f} mm2 between z="
                     f"{cz[oh].min():.1f} and {cz[oh].max():.1f} (supports, chamfer them to 45 deg or reorient)")
    ceil = off_bed & (nz <= -0.999)
    for zl in np.unique(np.round(cz[ceil], 2)):
        sel = ceil & (np.abs(cz - zl) < 0.006)
        if area[sel].sum() < 1.0:
            continue
        pts = tris[sel].reshape(-1, 3)
        span = np.ptp(pts[:, :2], axis=0)
        msg = (f"flat ceiling at z={zl:.2f} ({area[sel].sum():.0f} mm2, span {span.round(1).tolist()} mm): "
               f"bridge needs support below")
        (warns if min(span) > prof["max_bridge_mm"] else infos).append(
            msg if min(span) > prof["max_bridge_mm"] else msg.replace("needs support below", "bridged"))
    flat = np.abs(nz) >= 0.999
    levels = np.unique(np.round(cz[flat] - z0, 3))
    off = [float(z) for z in levels if z > EPS and abs(z / layer - round(z / layer)) > 0.02]
    if off:
        warns.append(f"flat faces not on a {layer} mm layer boundary (slicer rounds them): "
                     f"{', '.join(f'{z:g}' for z in off[:12])}")
    bed = (~off_bed) & (nz <= -0.999)
    infos.append(f"bed contact {area[bed].sum():.0f} mm2; height {size[2]:.1f} mm")
    if area[bed].sum() > 0 and size[2] / math.sqrt(area[bed].sum()) > 3:
        warns.append("tall part on a small base: use a brim (or reorient)")

    # 6. dimensions from the spec
    found = {}
    for d in spec.get("dims", []):
        kind, did = d.get("kind"), d.get("id", "?")
        what = d.get("what", "")
        if kind == "size":
            p = parts.get(d["part"])
            if not p:
                errors.append(f"{did}: part {d['part']!r} not in the model")
                continue
            got = p["size"][AXES[d["axis"]]]
            row(table, errors, did, what, d["value"], got, d.get("tol", 0.1))
        elif kind in ("bore", "boss"):
            f = feats.get(d["part"])
            pool = (f or {}).get("bores" if kind == "bore" else "bosses", [])
            at = np.array(d["at"], dtype=float)
            a = AXES[d.get("axis", "z")]
            best, bd = None, 1e9
            for c in pool:
                if c["axis"] != d.get("axis", "z"):
                    continue
                dist = np.linalg.norm(np.delete(np.array(c["center"]) - at, a))
                if dist < bd:
                    best, bd = c, dist
            if best is None or bd > 1.0:
                errors.append(f"{did}: no {kind} with axis {d.get('axis', 'z')} within 1 mm of {d['at']} in "
                              f"{d['part']} (found: {[(c['axis'], c['center'], c['d']) for c in pool]})")
                continue
            n = facet_count(verts, best)
            eff = best["d"] * math.cos(math.pi / n) if (n and kind == "bore") else best["d"]
            found[did] = best
            if kind == "bore":
                target, why = bore_target(d, mat, hw)
                if n and n < segs_for(target):
                    warns.append(f"{did}: {n} facets loses {best['d'] - eff:.3f} mm of diameter; use segs="
                                 f"{segs_for(target)}")
                if d.get("axis", "z") != "z":
                    warns.append(f"{did}: horizontal hole (axis {d['axis']}): give it a teardrop or flat top, or "
                                 f"accept a sagging top edge")
                row(table, errors, did, f"{what} ({why})", target, eff, d.get("tol", 0.05),
                    note=f"{n} facets" if n else "")
            else:
                row(table, errors, did, what, d["value"], eff, d.get("tol", 0.05))
            if bd > 0.05:
                warns.append(f"{did}: centre is {bd:.2f} mm from the spec position {d['at']}")
        elif kind == "spacing":
            ca, cb = found.get(d["a"]), found.get(d["b"])
            if not (ca and cb):
                errors.append(f"{did}: spacing needs bores {d['a']} and {d['b']} checked first (list them before)")
                continue
            got = float(np.linalg.norm(np.array(ca["center"]) - np.array(cb["center"])))
            row(table, errors, did, what, d["value"], got, d.get("tol", 0.1))
        elif kind == "plane":
            p = parts.get(d["part"])
            if not p:
                errors.append(f"{did}: part {d['part']!r} not in the model")
                continue
            a = AXES[d.get("axis", "z")]
            inside = np.all((tris.mean(axis=1) >= np.array(p["bbox_min"]) - EPS) &
                            (tris.mean(axis=1) <= np.array(p["bbox_max"]) + EPS), axis=1)
            sel = inside & (np.abs(normal[:, a]) >= 0.999)
            coords = np.unique(np.round(tris[sel][:, :, a].mean(axis=1), 4))
            if not len(coords):
                errors.append(f"{did}: no flat face normal to {d.get('axis', 'z')} in {d['part']}")
                continue
            got = float(coords[np.argmin(np.abs(coords - d["value"]))])
            row(table, errors, did, what, d["value"], got, d.get("tol", 0.05))
        elif kind == "wall_min":
            wm = (feats.get(d["part"]) or {}).get("wall_min")
            ok = isinstance(wm, float) and wm >= d["min"] - EPS
            table.append((did, what or "thinnest wall", f">= {d['min']}", f"{wm}", "", "ok" if ok else "ERROR"))
            if not ok:
                errors.append(f"{did}: thinnest wall of {d['part']} is {wm} mm < {d['min']}")
        elif kind == "clearance":
            st, dist, line = clears.get((d["a"], d["_b"]), (None, None, ""))
            ok = st == "CLEAR" and dist is not None and d.get("min", 0) - EPS <= dist <= d.get("max", 1e9) + EPS
            table.append((did, what or f"{d['a']} / {d['b']} radial gap", f"{d.get('min', 0)}..{d.get('max', '')}",
                          f"{dist if dist is not None else st}", "", "ok" if ok else "ERROR"))
            if not ok:
                errors.append(f"{did}: clearance {d['a']}/{d['b']} = {st} {dist} (want {d.get('min', 0)}.."
                              f"{d.get('max', '')} mm radial): {line}")
        else:
            warns.append(f"{did}: unknown kind {kind!r}")

    for f in (q.get("lint") or {}).get("findings", []) or []:
        infos.append(f"sculta critique: {f}")
    return finish(errors, warns, infos, table, spec, out_dir, piece, (nozzle, layer, mat, prof, area[oh].sum() > 1.0))


def row(table, errors, did, what, want, got, tol, note=""):
    delta = got - want
    ok = abs(delta) <= tol + 1e-6
    table.append((did, what, f"{want:.3f} +/-{tol}", f"{got:.3f}", f"{delta:+.3f}", ("ok" if ok else "ERROR") +
                  (f" ({note})" if note else "")))
    if not ok:
        errors.append(f"{did}: {what}: {got:.3f} mm, want {want:.3f} +/-{tol} (off by {delta:+.3f})")


def finish(errors, warns, infos, table, spec, out_dir, piece, ctx):
    lines = [f"# Print check: {piece}", "",
             f"Generated by `tools/print_check.py`. Material {spec.get('material', 'pla').upper()}, printer "
             f"{spec.get('printer', 'bambu_a1')}. {len(errors)} errors, {len(warns)} warnings.", ""]
    if table:
        lines += ["## Dimensions", "", "| id | what | want (mm) | modeled (mm) | delta | status |",
                  "|---|---|---|---|---|---|"] + [f"| {' | '.join(map(str, r))} |" for r in table] + [""]
    for title, items in (("Errors", errors), ("Warnings", warns), ("Info", infos)):
        if items:
            lines += [f"## {title}", ""] + [f"- {x}" for x in items] + [""]
    if ctx:
        nozzle, layer, mat, prof, supports = ctx
        lines += ["## Slicer (Bambu Studio)", "",
                  f"- Open `{piece}.3mf` (millimetres). Nozzle {nozzle} mm, layer {layer} mm, filament "
                  f"{mat['label']} generic profile.",
                  f"- Walls {prof['good_wall_perimeters']}, top/bottom 4 layers, infill 15-25% gyroid "
                  f"(40%+ for loaded parts).",
                  f"- Supports: {'needed (see overhang warnings): tree, build plate only if possible' if supports else 'not needed'}.",
                  "- Keep X-Y hole/contour compensation at 0 in the slicer: the model already has it.",
                  f"- Profile calibrated: {'yes' if prof.get('calibrated') else 'no (print the coupon first for tight fits)'}.",
                  ""]
    (out_dir / f"{piece}.report.md").write_text("\n".join(lines), encoding="utf-8")
    if table:
        print("| id | what | want | modeled | delta | status |")
        for r in table:
            print(f"| {' | '.join(map(str, r))} |")
    for x in infos:
        print("INFO", x)
    for x in warns:
        print("WARN", x)
    for x in errors:
        print("ERROR", x)
    print(f"{len(errors)} errors, {len(warns)} warnings -> {out_dir / (piece + '.report.md')}")
    return 1 if errors else 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 1:
        sys.exit(__doc__)
    spec, prof, mat, hw = load_context(args[0])
    if "--targets" in flags:
        print_targets(spec, mat, hw)
        return 0
    if "--coupon" in flags:
        return write_coupon(args[0], spec, mat, hw)
    return check(args[0], spec, prof, mat, hw)


if __name__ == "__main__":
    sys.exit(main())
