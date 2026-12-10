# 3D printing (functional parts)

A branch of the pipeline that goes from Sculta straight to the printer (no Godot). Skill `print-part`; checker
`tools/print_check.py`; profiles in `shared/print_profiles/`. Default project: `projetos/print_parts/`.

## Flow

1. The user's measurements (calipers) → `modelos/<piece>.spec.json` with tolerances.
2. `python tools/print_check.py <spec> --targets` → diameters to model; confirm them with the user.
3. `.sculta` in `units("mm")`, parameters on top, print orientation (z=0 = build plate).
4. `python tools/print_check.py <spec>` until 0 errors → `modelos/print/<piece>.3mf/.stl/.svg/.png/.report.md`.
5. Critical fit or uncalibrated profile: `--coupon`, print it, calibrate the profile.

## Printer: Bambu Lab A1

Volume 256 × 256 × 256 mm (3 mm bed margin), 0.4 mm nozzle (0.2/0.6/0.8 available), 0.2 mm layer.
Line width ≈ 0.42 mm: minimum wall 2 lines (0.84 mm), good wall 3 lines (1.26 mm).

## Clearances and compensation (`shared/print_profiles/bambu_a1.json`)

**Diametral** clearance (hole − shaft), in mm. Sculta's `clearance()` measures the **radial** gap (half of it).

| Fit | PLA | PETG |
|---|---|---|
| `press` | 0.10 | 0.15 |
| `snug` (push by hand) | 0.20 | 0.25 |
| `slide` | 0.30 | 0.35 |
| `loose` (turns freely) | 0.45 | 0.50 |

Hole compensation (printed holes come out smaller): PLA +0.15, PETG +0.20 on the diameter; horizontal holes
(axis x/y) +0.10/+0.15 more. Typical starting values, **not measured on this printer** (`calibrated: false`) until the
coupon is printed. The model already carries the compensation: keep X-Y hole/contour compensation at 0 in Bambu Studio.

ISO hardware (`hardware_iso.json`): clearance hole, pilot for a screw cut into plastic, nut (across flats, height) and
socket head, M2 to M8. Heat-set inserts: always from the maker's datasheet.

## What the checker measures

- Closed, manifold mesh, one shell per part, base at z=0, parts not overlapping on the plate, fits the volume.
- Every spec line: `size` (bounding box), `plane` (flat face at a coordinate), `bore` (hole: **inscribed** diameter
  of the polygon, facet count read from the mesh), `boss` (pin), `spacing` (between centres), `wall_min`,
  `clearance` (radial gap in the assembled position, with `b_rot`/`b_move`).
- Warnings: overhang over 45° (PETG 40°), flat ceiling spanning more than 25 mm, faces off a layer boundary,
  horizontal hole without a teardrop, too few facets (> 0.01 mm diameter loss), tall part on a small base (brim).

## Pitfalls (Sculta in mm)

| Symptom | Cause | Fix |
|---|---|---|
| Hole smaller than the `cyl` asked for | `cyl(r, segs=n)` puts the **vertices** at `r`; the inscribed circle is `r·cos(π/n)` | `k = 1 / cos(pi / segs)` and radius `d / 2 * k`; `segs = 72` |
| 0.08 mm wall and an odd overhang at a joint | `bevel(vertical, …)` after `add` bevels the joint edge | Bevel the plate before the `add` |
| Millimetre parts become metres | Missing `units("mm")` or `--unit mm` | `units("mm")` on top (the checker requires it) |
| `.stl` opens at the wrong scale | STL stores no unit | Deliver the `.3mf` (unit is mm in the file) |
