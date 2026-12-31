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
| Trapezoid `loft` comes out asymmetric (x −1.52…+1.44 for half-width 1.52) | Perimeter resampling misses the corners | Accept (~0.08 m; on a 5 m block it reaches 0.18 m and exposes the part behind) or `extrude2d` per segment; chamfered block: `add(box(...), sweep(profile, [p0,p1], scale_end=k))`, exact corners; `mirror(x)` on a part crossing x = 0 self-intersects |
| Tilted band leaves a gap under the part above | Plan box (z0, height) plus a tilt is ambiguous | Level bottom, top cut by a tilted plane (`cut`); sink the part above into that plane and report its visible z0 |

Large coordinate lists (windows, sills, quoins, studs): generate them with a Python script and paste into the `.sculta`
(the `.sculta` itself notes that it was generated).

## Principles of modeling from views

Tool-independent concepts of reference-driven polygon modeling (sources: the "First steps | 3D Modeling with Blender
for Cosplay" tutorial, Kamui Cosplay, principles 1–12; the video "I studied Japan's 3D modeling philosophy for 30
days", with the method of anime 3D/Guilty Gear veterans, principles 13–19; the "Sculpt your muscles" tutorial, PIXXO
3D, principles 20–25; Dec/2026 videos on hard-surface poles, geometry-node erosion, bas-relief by frequency
separation, decimate instead of retopology and a timelapse of the Egyptian "Green Head" in Berlin, principles 26–33).
They apply to Sculta, Blender and print parts. Lighting: `docs/ambiente-e-luz.md` (pt-BR).

| # | Principle | In the pipeline today |
|---|---|---|
| 1 | **Reference before form:** orthographic views (front + side at least) at the same scale and aligned; a crooked reference makes everything crooked | 4K views, `sheet_views.py` |
| 2 | **Form = two projections:** each point is placed in the front view (X, Z) and corrected in the side view (Y); the volume is the intersection of the silhouettes | by hand in Sculta (gap: automatic silhouette hull) |
| 3 | **Symmetry is a constraint, not a copy:** model half the piece over a fixed axis, seam welded on the symmetry plane (no gap in the middle) | mirroring in code |
| 4 | **Grow by extrusion, from little to much:** plane → extended edges → thickness only at the end, extruding the outline | `extrude2d`, `loft` |
| 5 | **Little detail until the form is right:** blocks as long as possible; refine later | form gate in `--clay` (`staged-match.md`) |
| 6 | **Quads where the mesh subdivides or deforms:** quads subdivide and smooth predictably; there triangles and 5+-sided faces cause defects; cut along edge loops (loop cut). Elsewhere principle 14 applies | no rule (gap) |
| 7 | **Smoothness controlled by crease:** subdivision rounds everything; crease keeps edges hard. Rigid piece: hard outer contour, smooth interior. This is what separates a manufactured part from a blob | subdivision only on figures (gap: hard-surface recipe) |
| 8 | **Detail by subtraction:** recesses and carving come from a cutter subtracted (boolean), not modeled into the mesh | `cut(...)`, `relief_panel.py` |
| 9 | **Face orientation:** every face has an outside; a flipped face breaks shading, booleans and printing — check it as an invariant | not checked (gap) |
| 10 | **Fit against the real body:** a wearable piece is checked on the wearer's scan, not only by measurements | none (gap) |
| 11 | **Explicit units and scale through export:** physical size survives export; fix and check it, don't discover it by trial | mm in `.sculta`, `print_check.py` |
| 12 | **Wear tells the material's story:** layers revealed on edges and exposed areas (metal base → paint → scraped where rubbed) | `edge_wear`, `spall` (`materiais.md`) |
| 13 | **Shape regions vs connecting regions:** model the shape-giving masses (torso, thigh, arm, part) separately and join them at the hinges afterwards; extra geometry in one region does not spread to the others through edge flow | separate parts in Sculta; the MPFB figure is a single mesh |
| 14 | **Topology serves the purpose:** "quads only, poles in place" is a studio convention for handing the mesh on (rigger, animation). Triangles and cuts that break the flow are fine if the final shape is right. Still renders and parts that don't deform (level 4, architecture, printing) may triangulate freely | the pipeline already triangulates in the `.glb` |
| 15 | **Refine by hand, don't subdivide and apply:** applied subdivision only multiplies vertices without giving shape; add geometry only where the shape asks for it | gap: high `subdiv` in `blender_figure` as a stand-in for shape |
| 16 | **N-gon as a shaping tool:** dissolve the edges of the region to change (it becomes one face), draw the new shape with knife/lines (muscle, cheekbone, rim) and clean up later: cleanup only removes the n-gon, triangles may stay | no equivalent (`relief_panel`/`project_relief` draw by map, not by line) |
| 17 | **Profile + front, then fill:** draw the side and front outlines, join them and fill quickly with large faces; only then sculpt the inner shapes | same as 2 (gap: silhouette hull) |
| 18 | **Effort proportional to what shows:** hair as planes, what the camera doesn't show stays rough; for a still render, don't refine topology nobody sees | plan camera and triangle budget |
| 19 | **Pose early:** the neutral reference (T-pose, views) gives proportion; the posed reference gives shape and life. Block out, pose it right away and compare with the posed reference before detailing (short leg, long neck, missing volume show up there) | partial: `joints`/`pose` in `.body.json` and `figure_rows`, but the pose usually comes after the form |
| 20 | **Anatomy from primitive masses:** a block torso + one capsule/plate per muscle group (pecs, abs as 6 plates, deltoid, biceps, oblique), placed and mirrored; each piece is closed (watertight) so the fusion works | `blender_sculpt.py` (metaballs: ellipsoids and chains) |
| 21 | **Fuse by voxel, then symmetrize:** joining the pieces and voxel-remeshing gives one continuous mesh; the remesh comes out slightly asymmetric, so symmetrize before sculpting | metaballs already fuse; symmetry is not re-applied (check) |
| 22 | **Reusable base file:** the primitive body is built once and adjusted (scale, position) per character instead of starting over | MPFB body + `.body.json` (same idea, more complete) |
| 23 | **Sculpting order:** smooth the joints → volume with clay strips → big masses with grab → separation lines with crease (back V, spine, deltoid outline) → more clay on one side of the crease → smooth where the line meets a big group → small detail (clavicle, sternal notch as inverted clay). Smooth more than you add | `blender_brush.py` (Grab, Clay Strips, Smooth... strokes) with no prescribed order (gap) |
| 24 | **Overlapping muscle = crease + volume on one side:** the line marks the edge and clay only on the upper side makes one muscle pass over the other; the line's end fades out smoothed, never stops dry | same; projected relief only gives a symmetric groove |
| 25 | **Finish with grab, not more detail:** once the lines are in, stop sculpting detail and only redistribute volume (add where missing, remove where excessive) against the reference | matches the `item-match` plateau |
| 26 | **Poles off hard edges:** a 3-edge (N) or 5-edge (E) pole diverts the support loop and dents the creased edge however much you subdivide. Put the pole inside the face or on a corner (there the flow turns with it); to move it off the edge: bevel with profile 1, or knife + merge. E-poles come from extrusion bases and support loops around a detail; N-poles from extruded corner tops; avoid 6-poles | only for meshes that subdivide (Blender); Sculta's CSG has no poles (hard-surface recipe gap) |
| 27 | **Support loops, not crease, for a hard edge on a curved surface:** crease pinches; two loops parallel to the edge give hardness without distorting the curvature. Space and relax the loops evenly | same |
| 28 | **Test the surface by its reflection:** a harsh matcap or stripes (zebra) show dents, seams and badly placed poles the scene light hides; the reflection must follow the curvature, straight where the part is straight | gap: `validate.py` has no matcap/zebra view |
| 29 | **Procedural geometric erosion:** worn edges = edges above an angle → tubes with noise-varied radius (resample the curve for resolution) → SDF/remesh → fine distortion → boolean difference in manifold mode. Face erosion = scattered points, deleted by biased noise → SDF with random radius (varied depth) → distortion → difference. Then delete loose islands by total island area. Works on any mesh and rebuilds when the model changes | gap: the shader's `edge_wear`/`spall` only touch color and normal; nothing removes stone volume (it would be a headless Blender step, level 4) |
| 30 | **Bas-relief by frequency separation:** global volume (low frequency, from estimated depth: avoids flat relief), main structure (height) and carved lines (curvature, high frequency), weighted height > volume > lines; input ≥ 2K (below that curvature turns into aliasing); soft falloff at the figure's edge (no sawtooth); a clean dark background isolates the silhouette | partial: `project_relief.py` uses one brightness band; `canny_lines.py` already finds the lines; the volume band is missing (a free local depth estimator would provide it) |
| 31 | **Polished stone fools form reading:** photo reflections and gloss hide form and invent false forms; read the form across several photos and lights, not from one shading | warning for `project_relief.py` (brightness becomes height: a highlight becomes a bump) |
| 32 | **Piece camera = each photo's camera:** references shot at different angles and focal lengths; turn the model to each photo's angle and compare side by side, with the black silhouette always in view. A broken part is rebuilt with the style's typical traits (Egyptian nose), not copied | 4K per-angle views + silhouette IoU; rebuild vs copy the damage is a plan decision |
| 33 | **Decimate instead of retopology:** decimation keeps the silhouette, is instant and deforms well enough even for animation; watch the polygon total and keep density with a vertex group where it bends (fingers, face) | `max_tris` in `blender_figure`/`blender_sculpt`/`blender_fit_mesh`; gap: density by vertex group |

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

`pedra`, `reboco`, `cantaria`, `telha`, `rocha`, `madeira`, `metal`, `janela`, `janela_escura`, `sandstone`, `sandstone_fine`, `fibre_skin`, `fibre_dark`, `pearl`, `mantle`, `paving`, `rock_desert`, `sand` (and `casca`, `chao` for
other uses). A name with no matching file in `shared/materials/` keeps the Sculta color (e.g. `luz`).
