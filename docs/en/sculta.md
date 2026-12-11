# Modeling in Sculta

> English translation of [`docs/sculta.md`](../sculta.md). Material names (`pedra`, `reboco`...) are the library's
> current names and stay in Portuguese until phase 2 (see [`translation-plan.md`](translation-plan.md)).

## Language (what we use)

- Z up, meters. Named parts: `muralha = box(...) | add(...) | cut(...) | mat("pedra", color=..., roughness=...)`.
  Each part becomes one mesh in the `.glb` with `--scene`.
- Primitives: `box(sx, sy, sz, at=..., z0=..., rot=...)`, `cyl(r, h, segs=, axis=x|y, at=, z0=)`,
  `cone(r0, r1, h, segs=, at=, z0=)`, `sphere(r, at=)`, `loft([(z, [(x, y), ...]), ...])`,
  `extrude2d([(x, y), ...], a, b) | rot(rx, ry, rz) | move(x, y, z)`.
- `at=[(...), (...)]` with a list instances the same primitive at several points (windows, merlons, studs): one line.
- List comprehensions: only `[... for i in range(n)]`.

## Pitfalls (they cost time)

| Symptom | Cause | Fix |
|---|---|---|
| Clothing "swallows" the legs, reads as a dress | `loft` is solid: whatever is inside disappears | Cut the opening (prism `extrude2d(...) \| rot(90,0,0)`) where the body shows; the side profile is still given by the flaps |
| Collar/accessory sticks out like a shelf in front of the chest | A revolved ring does not follow the torso | Shell: `loft` of the measured torso sections (`sections` of `blender_figure.py`) + 7 cm; V edge with two `cut(box \| rot(0,±20,0))` |
| Part at the wrong height | `at=` positions by the **center**; `z0=` overrides the `at` z | Use `z0=` to rest the base; for points in the air, explicit z in `at` |
| `non-manifold result ... (auto-rolled back)` | Parts that only **touch** (face, edge or vertex), or coplanar faces | Overlap a few cm or move apart. E.g. a radius-1.8 cylinder touching a box face → 1.85; a wall ending exactly at the tower base → extended 0.15 m inward |
| Error on a line that is the start of the part | The error points at the part, not the operation | Bisect: compile the part adding one line at a time (`sed -n start,Np` + `mat(...)` in a temp file) |
| Stacked blocks give non-manifold | Height equal to the step (touching faces) | Height 3 cm larger than the step (overlap) and outer faces on slightly different planes |
| `--render` with a file gives "unexpected extra input file" | Subcommand syntax | Validate through Godot (screenshots) |
| `ERR: unexpected character ':'` | `//` comment | `.sculta` comments use `#` |
| `ERR: expected 3-tuple` | `at=(x,y)` | `at=` is always `(x,y,z)`, even with `z0=` |
| Rotated piece ends up elsewhere | `rot`/`scale` pivot on the **world origin** | Model at the origin, rotate, then `move`. `rot(+a,0,0)` takes +z to −y |
| Pleats/flutes vanish in a `loft` | `loft` decimates dense sections (120 → ~72 points) | `sweep(profile, [p0,p1], scale_end=k)` keeps the vertices (on a +z path the profile's x becomes y) |
| Heavy `sphere(r, at=[list])` | High resolution (~860 tris each) | `sphere(r, segs=8, ...)` for beads and small volumes |
| `add()` of tubes/cylinders goes non-manifold | Tubes touching (spacing < 2r) | Interleaved rows as separate parts (parts may overlap) |
| `cut(sphere, at=[90 points])` takes minutes and fails | Many curved cuts on a curved surface | Pitting and alveoli go in the material |
| `bevel(...)` says "folds faces" | Strata steps thinner than the bevel | Bevel smaller than the step, or none |
| Added ellipsoids show seams / chips read as holes at 85 m | Anatomy as separate volumes; flat-bottomed chips | Add relief into the `loft` sections (a function in the generator); chips = shallow plates (3–10 cm) |
| Attached piece (lappet, hair) lags behind / reads as a "pole" after moving the head | It inherited the group transform instead of following the volume | Attached pieces in final coordinates, outside the group; check at 3/4 front **and** 3/4 back |
| Thin fold or pleat reads as a scratch | Thin constant-radius tube | Thick `sweep` with a buried center (relief = r − depth) and `scale_end` < 1 so it fades without an edge |
| Limb in two segments shows a ring at the joint | Two `sweep`s with the same radius at the joint | One segment |
| Missing chunk reads as a round hole | Cavity made with an ellipsoid | Irregular-polygon `extrude2d` prism, stepped bottom, aligned to the tangent |
| `extrude2d` says "non-positive area" | Clockwise polygon | CCW outline |
| `mcp__sculta__eval` with `out=` ruins the `.glb` | Writes only the last part | `out` only in the CLI, or a test path |
| Slab/block with bevel, chips or a crack without booleans | — | Polygon `loft` (concave is fine) with 3 sections, the last one shrunk; `loft \| cut \| rot \| move` inside `add()` for per-piece variation |
| Rock top looks "flat" | Last stratum is flat | 2–3 final sections off-center and smaller (faceted cap) |

Large coordinate lists (windows, sills, quoins, studs): generate them with a Python script and paste into the `.sculta`
(the `.sculta` itself notes that it was generated).

## Architecture recipes (castle)

- **Roofs:** **square** tower → 4-sided pyramid; round tower → cone. Never a round cone on a square tower. Both with a
  **curved eave**: `loft` with 4 sections (wide shallow flare at ~1.18× the wall radius, then 0.93×, 0.5× and the tip
  at radius ~0.04). The eave is always larger than the wall.
- **Ridge:** `cyl(0.15, length, axis=x, at=(.., .., z_ridge - 0.08))` on the main body/wing roofs.
- **Thick walls:** window cut 2.4 m deep centered on the face (1.2 m inward) + arch `cyl(0.45, 2.4, axis=y)`; glass set
  back ~0.9 m from the face. The reveal and inner shadow show up close and far.
- **Battered base:** `loft` from the plan widened 0.6 m at z≈-0.1 to the wall plan (inset 5 cm) at z≈2. Keep the top of
  the batter below the lowest sill (otherwise the window cut notches the batter).
- **Ashlar** (`mat("cantaria")`, light stone): string course between floors (0.22 m box projecting 15 cm), cornice on
  top, quoins alternating 0.95×0.55 and 0.55×0.95 every 0.5 m (height 0.53), sills under each window.
- **Windows:** glass in its own parts: `mat("janela")` (lit, fake interior) and `mat("janela_escura")`. Simple emissives
  (`mat("luz")`) with `emissive` ≤ 1 per channel (above that it blows out to white).
- **Gate:** planks recessed in the arch (box + half-cylinder, 16 cm), grooves with `cut(box(0.025, 0.04, ...))`,
  crossbars and studs in `metal`.
- **Wall lantern:** arm (thin box out of the wall), rod, cap `cone(..., segs=4)`, 4 vertical rods, base, and glass in a
  `luz` part. The actual light is created in Godot.
- **Flagpole:** thin cylinder above the finial + sphere; the flag is created in Godot.
- **Gutter and downpipe:** `metal` cylinders under the eave and down a corner (clear of windows and quoins).
- Other cheap details that pay off: corbels under jettied floors, merlons, finials, mansards, chimneys.

## Bran-style top (Dracula's castle), what sells realism most

References: photos of Bran Castle (Wikimedia Commons). The silhouette against the sky is what the cinematic shows most.

- **Keep with a lookout:** the tallest square tower does not end in a plain pyramid: parapet (boxes 0.45 m thick,
  1.3 m tall) + merlons 0.7×0.45×0.75 + a 3×3 m watch room in the middle with its own 4-sided pyramid and finial.
- **Steep cones with "kicked" eaves:** `loft` with 5 sections (1.23× the wall radius, 1.06×, 0.77×, 0.4×, tip), cone
  height ~4× the radius; a small dormer (box + 2-slope `extrude2d`) piercing the cone.
- **Tall thin chimneys** (0.75 m, 5–6 m above the eave) with a `cantaria` cap (base, body and lid).
- **Front cross gable with half-timbering:** 2-slope roof crossing the main slope. The roof is **solid**: cut the tip
  (`cut` of a smaller triangle, ~0.85 m deep) **all the way behind** the gable wall, otherwise the bottom of the cut is
  still tile. `madeira` beams 12 cm in front of the wall (overlapping 2 cm).
- **Brackets** under the eaves: 0.16×1.1 beam out of the wall + strut inclined 40°, every 0.8 m.
- **Stone balcony on corbels** (3 steps of receding boxes) in front of a 1st-floor window.
- **Light plaster** (`mat("reboco")`) on the main body and round towers; exposed stone only on the keep.

After recompiling the `.glb`, run `--import` before screenshots and `--bake-gi`: without it Godot uses the old import
(screenshots and GI come out with the previous model).

## Material names recognized by the library

`pedra`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`, `janela`, `janela_escura`, `sandstone`, `sandstone_fine`, `paving`, `rock_desert`, `sand` (and `casca`, `chao` for
other uses). A name with no matching file in `shared/materials/` keeps the Sculta color (e.g. `luz`).
