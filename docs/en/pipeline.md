# Pipeline: overview

[Shared workflows, builds, validation and skill synchronization](workflows.md)

> English translation of [`docs/pipeline.md`](../pipeline.md). Folder, file, material and flag names are still in
> Portuguese until phase 2 of the translation (see [`translation-plan.md`](translation-plan.md)).

```
projetos/<p>/modelos/<m>.sculta ──sculta eval --scene──► <m>.glb
                                               │ instance in Godot
                                               ▼
                         ArchDetail.process()  (imperfection, window UVs, window lights)
                                               ▼
                         MaterialLibrary.apply()  (mat("pedra") → shared/materials/pedra.tres)
                                               ▼
   environment preset (shared/outdoor_<weather>.tscn | studio.tscn) + scene (terrain, vegetation, lights, camera)
                                               ▼
               desktop/web screenshots ──► VoxelGI (cache) ──► web export (build/web) + desktop window
```

## Renderers

- Desktop: **Forward+** (SDFGI, VoxelGI, SSAO/SSIL, volumetric fog, FogVolume, TAA).
- Web: **Compatibility** (`rendering_method.web="gl_compatibility"`). None of the features above; the scene has to stay
  good-looking with only direct lights, sky, simple fog and emissives.
- Mobile: `mobile` (not validated yet).

## Shared files (`shared/`)

| File | Purpose |
|---|---|
| `studio.tscn`, `studio_environment.tres`, `floor_material.tres` | Studio preset for objects/parts |
| `studio_softbox.tscn/.gd`, `env_studio_softbox.tres` | Photo studio for furniture: large `AreaLight3D` + fill + SDFGI (Forward+), directional lights elsewhere |
| `outdoor_dusk.tscn` + `env_dusk.tres` | Outdoor preset: dusk with HDRI and moon |
| `outdoor_dusk_purple.tscn` + `env_dusk_purple.tres` + `sky_dusk_purple.gdshader` | Outdoor preset: purple nightfall, low yellowish sun, animated procedural clouds (**current one for the castle**) |
| `outdoor_preset.gd` | Script of the outdoor presets: creates the valley mist (FogVolume) only outside Compatibility |
| `camera_outdoor.tres` | Auto exposure + background blur for outdoor scenes |
| `presets/estilizado/` | Snapshot of the earlier "PS3" look (see its `LEIAME.md`) |
| `material_library.gd` (`MaterialLibrary`) | Replaces Sculta materials with the library ones; `get_material(name)`; `clay(node)` zeroes the texture detail (`--clay` flag of `SceneBase`, form stages of a reference match) |
| `arch_detail.gd` (`ArchDetail`) | Building post-process: wobble, window UVs/lights, drip mask below windows (`COLOR.r`) |
| `ao_volume.gd` (`AOVolume`) | Volumetric occlusion (3D texture from physics rays) for corners, eaves and ground contact; cached in `gerado/` |
| `terrain_data.gd` (`TerrainData`) | Reads the generated terrain; `height(x, z)`, `build_mesh()` |
| `pine_builder.gd` (`PineBuilder`) | Pine mesh (branch cards + core) |
| `ground_cover.gd` (`GroundCover`) | Grass and fern meshes |
| `film_finish.gd/.gdshader` (`FilmFinish`) | Vignette, grain and aberration on the camera |
| `screenshot.gd` (autoload) | `--shot`/`--shot-delay` (screenshot), `--bench`, `--tris`, `--no=` (measurement; see `docs/desempenho.md`) |
| `mesh_set.gd` (`MeshLibraryLite`) | List of meshes saved as a resource (simplified rocks) |
| `materials/` | Material and shader library (see `docs/materiais.md`) |

## Tools (`tools/`)

| Command | Output |
|---|---|
| `python tools/fetch_polyhaven.py <id> [...] --res 1k` | CC0 textures (color, GL normal, ARM, height), HDRIs (`--res 2k`) and models in `assets/<type>/<id>/` |
| `python tools/gen_terrain.py --out projetos/<p>/gerado [--seed] [--drops] [--preview p.png]` | The project's `terrain.bin` + `terrain_flow.png` (eroded terrain, ~5 s); the scene passes the path to `TerrainData.load_file()` and injects the `flow_map` into the `terreno` material |
| `python tools/gen_dunes.py --out projetos/<p>/gerado --core=x0,x1,y0,y1 [--flat=... --flat-level] [--ramp] [--small-height] [--preview p.png]` | Transverse-dune `terrain.bin` (same `TerrainData` format), flat over the core and the `--flat` strip (Sculta coordinates); the divine_triad command is in the docstring |
| `"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --python tools/<script>.py -- <args>` | Optional Blender step (always `-b`, no window). The **MPFB** (MakeHuman) extension is installed: `from bl_ext.blender_org.mpfb.services.humanservice import HumanService; HumanService.create_human()` gives the base human body (CC0 mesh, ~19k vertices) for organic figures; reinstall with `blender -b --online-mode --command extension install --enable mpfb` |
| `<blender 5.3> --factory-startup --python tools/blender_brush.py -- <piece>.brush.json` | Sculpt brush strokes stored in JSON replayed on a `.glb` (Grab, Draw, Clay Strips, Inflate, Smooth...): sheet orthographic view (`front/back/left/right`), start, vector, radius in m, falloff, and an optional mask by segment (only that limb moves, weight along it). Opens the window, applies, clears normals, strips the `.001` suffix from materials, exports and quits; tags the glb (`brush_spec`) and does not apply twice. Runs after the glb generator (e.g. `blender_figure.py`). Horus: forearm the joint could not move (+0.2 m in x), arm 0.61 → 0.68 front and 0.67 → 0.76 back |
| `C:\Users\lucas\Apps\blender-5.3.1-windows-x64\blender.exe --online-mode` | Portable Blender 5.3.1 (official zip, SHA-256 checked; config in `portable/`, next to 4.5, which keeps MPFB) with the **Blender Lab MCP** add-on (repository `https://lab.blender.org/`, GPL-3, not in this repository): with the window open the server starts by itself on `localhost:9876` and this session's `Blender` connector runs live code and takes screenshots. `--online-mode` is required (the add-on demands "online access" even on localhost; it lasts only for the session). **Only with a window does the sculpt brush work from a script**: `bpy.ops.sculpt.brush_stroke` with a `temp_override` of the `VIEW_3D` area and every point carrying all `OperatorStrokeElement` fields (`name, location, mouse, mouse_event, pressure, size, x_tilt, y_tilt, time, is_start`). Without a window: `blender -b --online-mode --command blender_mcp` (MCP, no brush). An open window is fine when it brings a gain to the workflow (brush, screenshots); the rest stays on `-b` |
| `blender -b --python tools/blender_sculpt.py -- <shape>.sculpt.json [--preview p.png] [--context a.glb;b.glb]` | Organic shape from metaballs (smooth fusion Sculta's CSG cannot do): ellipsoids (`ell`, negative to carve), ball chains (`chain`: beak, horn, snout), loose spheres and rims; half size = 0.572 × size already converted; Y-up glb with the material name kept |
| `blender -b --python tools/blender_rocks.py -- <clusters>.rocks.json` | Fractured boulders: a box cut by random planes (`bisect`), subdivided and noise-roughened (`cuts`/`rough` global or per cluster: a weathered pile wants more of both); `clusters` (one main boulder + half-buried satellites, height as a fraction of size) and loose `rocks`; Y-up glb with the library material. Fragments under ~0.5 m read as repeated dice |
| `blender -b --python tools/blender_chip_edges.py -- <part>.chips.json` | Broken corners and edges on stone blocks: scoops (paraboloids) that depend only on world position, so they run across a slab, `relief_panel.py` sheets and a corner with no seam or boolean. `chips` placed from the reference + random ones per `groups` (`corner`/`top`/`bottom`); plain part with `solid` (voxel remesh), relief sheet with `open`. Output: one glb with everything. In the scene: `MaterialLibrary.apply`, no `ArchDetail` |
| `blender -b --python tools/blender_soft_goods.py -- <piece>.soft.json [model,...]` | Upholstery and cloth: seamed cushions (body + panels, puckered seam), curtain with pleats read from the photo brightness, shag rug tile, bent tube, label. UV in metres for `corduroy.gdshader`; the glTF exporter flips V on both UV sets |
| `blender -b --python tools/blender_figure.py -- <figure>.body.json [--preview p.png] [--context m.glb] [--cam '{...}']` | MPFB human body posed for a colossal statue (`aim`: points hand and finger bones by world direction, read off the views; `reliefs`: tendons and veins as paths in bone space, palm-relative angles with `frame: "palm"`; `targets`: MPFB detail targets such as `arms/l-upperarm-muscle-incr` for musculature; `drapes`: broad collar and panels laid on the skin by ray casting, no Solidify): macros (gender, muscle, weight), scale, target joints in Sculta coordinates (Stretch To keeps thickness), hand/finger rotations, cut of what stays hidden, armbands hugging the arm (`bands`), torso sections for Sculta to dress (`sections`), subdivision and triangle cap → `.glb` in `gerado/` with a library material. `fit` (MPFB proportions matched to the joints before posing: torso, shoulders, upper arm, forearm, thigh, calf, by linear probing of the measure targets; MPFB stops a target at weight 1) and `deform` (preserve volume + corrective smooth on the joints) let the pose mostly rotate: Horus torso 0.90 → 0.94 front |
| `blender -b --factory-startup --disable-autoexec --python tools/blender_face.py -- <figure>_head.face.json [--preview p.png] [--measure]` | Statue head from a human base head (Blender Studio Human Base Meshes, CC0, in `assets/external/`): bakes the Multires at the requested level (`Head - Planar` keeps the planes of the face in the top levels; level 4 runs in ~40 s, level 5 takes over 5 min), fits by landmarks (chin and brow give the vertical scale, nose tip the depth, `aspect` widens the Egyptian face), cuts what the crown hides, relaxes the planes and applies `bx_sculpt` brush strokes (skill `scenario-blender-sculpting`) in scene coordinates, with points projected from the front (`front: [[x, z]...]`): heavy upper lid, brow ridge, smile, lip, nose wings, splayed ears (`grab`). `--measure` prints the source midline profile to find the landmarks. Osiris: primitive face → planar human face |
| `python tools/gen_path.py --dir projetos/<p>/gerado --from=x,z --to=x,z [--avoid=x0,z0,x1,z1] [--via=x,z]` | `terrain_path.png`: least-cost trail (A* penalizing slope) over the terrain; `terreno` draws packed dirt and the scene keeps trees/rocks/brush off it |
| `python tools/image_tiles.py <image> [--out=DIR] [--grids=2,3]` | Zoomed, overlapping tiles of a reference image with a ruler margin in original-image pixels (`full.png`, `full_grid.png`, `g<N>_r<row>c<col>.png`, `index.md`); used by the `image-to-plan` skill |
| `python tools/check_setup.py [--sculta]` | Checks dependencies (Python, numpy, Pillow, Node, Godot 4.7.2, web templates, ffmpeg) and prints the command that fixes each missing one (see `docs/en/installation.md`) |
| `python tools/plan_check.py <piece>.plano.json [--fit-camera] [--write] [--model-plans]` | Checks a creation plan: supports, overlaps, materials, parts' boxes projected through the camera against the image; fits the camera, writes the `.plano.md` tables, one sub-plan per model and the `reference` shot for `validate.json` |
| `python tools/plan_blockout.py <piece>.plano.json [--min-iou=0.85] [--max-skyline=0.04] [--no-sky]` | Blockout gate (stage 0): the plan's boxes through the plan camera over the reference (`build/blockout/<piece>/blockout.png`: reference, grey blockout, overlay), IoU/width/height/shift per model, top against the sky and a coarse-box warning (a figure in a single box); exit code 1 on failure. Before anything is modeled |
| `python tools/relief_panel.py <panel>.relief.json [--preview-only]` | Relief panel (stage 3, carving; rounded figures from an outline with `poly` and `line`): height field from the rectified crop of the reference (`source.quad` -> grooves on its Canny lines, optional luminance) and/or shapes (`rect`, `disc`, `ankh`, `bars`) -> displaced sheet with a skirt, `gerado/<panel>_relief.glb` with the library material + `.height.png`. In the scene: `MaterialLibrary.apply`, no `ArchDetail` |
| `python tools/project_relief.py <piece>.project.json [--maps-only]` (+ `tools/blender_project_relief.py`) | Relief projected onto curved surfaces (stage 3): one height map per sheet view (grooves on the Canny lines + band-passed brightness, zero outside the figure and near its outline) -> in Blender with no window, every vertex is projected into the views that see it (facing, not occluded) and moved along its normal -> `gerado/<part>_relief.glb`. Prints per view the vertices seen and the share inside the figure. Only after the secondary form passes |
| `python tools/item_pairs.py <ref> <render> --boxes <piece>.regions.json [--item name]` | Crop pair per item (reference, render, lines) with an A1-C3 grid, for the `visual-reviewer` in `compare` mode; `validate.py` writes them to `<shot>_pairs/` |
| `python tools/figure_rows.py <ref> [<render>] --box x0,y0,x1,y1 [--bg]` | Measured figure proportions: silhouette width per row as a fraction of the height, head+crown, neck and shoulders, reference x render; feeds `joints`/`pose_scale` of the `.body.json`. A joint is not skin: raising the clavicle barely widens the shoulder, and an elbow bent past ~120° pinches the MPFB skin; measure the mesh (lowest vertex, extremes per band) with `subdiv` 0 before validating. A limb thicker than the MPFB targets allow (weight 1): `thicken` in the `.body.json` (anisotropic radial scale per bone, no window); `FIGURE_BONES=spine_03,...` prints the posed bones' head, tail and 0°/90° axes for writing `reliefs` |
| `python tools/print_check.py <piece>.spec.json [--targets] [--coupon]` | 3D-print part: diameters to model, every spec measurement checked on the mesh (inscribed hole, walls, overhangs, layer, bed) and export of `modelos/print/<piece>.3mf/.stl/.svg/.png/.report.md`; fit-test coupon (see `docs/en/3d-printing.md`) |
| `python tools/validate.py <project> [--full] [--bake] [--export]` | One-command validation: desktop+web screenshots, contact sheet, errors, FPS, triangles. At realism level 4 it adds the image budget (cast, mid chroma) and, with `"realism_mode": "match"` and `"match": "<piece>.regions.json"` on the reference shot, the numeric match against the reference: silhouette IoU per figure, CIELAB ΔE per region, SSIM and Canny line F1; per-piece `items` boxes (plus `items_by_shot: {"<shot>": {...}}` for pieces that move between turnaround views, such as a raised arm or a back pillar) get line F1, coverage, precision and the best (dx, dy) move (table in `report.md`, overlays `<shot>_match.png`, `<shot>_lines/`, `<shot>_items.png`). Every shot with `"ref"` also writes `<shot>_<renderer>_dual.png` (reference grey in red, render grey in green+blue: cyan = only in the reference, red = only in the render), where limbs, hands and head are checked per view in `--clay` (a pale clay render vanishes in the 50% blend); when an item drops after a piece got closer to the reference, compare the mask runs per height band (reference × render before × after): the drop can be a neighbour's error the old piece was hiding (Horus: the straight wig stood in for high shoulders). The shot resolution must keep the reference aspect (a window taller than the screen is clipped; the validator flags it). In `--clay` the global Canny threshold is taken by the figure outline against a light background, so weakly shaded inner form leaves no line in the render (render column of `<item>_pair.png` showing only the outline = the line F1 is blind to secondary form); on a model sheet (flat backdrop) set `"lines": "inner"` in the match spec (`canny_lines.py compare --inner`): outline left out, threshold per item box from edges inside the figure, untouched items keep the same score between rounds; with `"silhouette": "background"` the Items table also reports `silhouette IoU` per item (mass, separate from the line F1); a line F1 taken without `--clay` on a piece painted with the sheet's projected colour (`project_relief.py` `"color": true`, scene `--paint`) measures projection alignment, not form; `sheet_views.py` passes `items` and `lines` from `<piece>.sheet.json` through. A PostToolUse hook in `.claude/settings.json` answers every `tools/validate.py` run with a reminder to log the round in the session note and consolidate the learning before the next change |
| `python tools/canny_lines.py edges <image>` / `compare <ref> <render> --boxes <piece>.regions.json --out-dir <dir>` | Canny line maps (the ControlNet-Canny skeleton, used to measure, not generate): white-on-black map of any image; render × reference overlay (red = line only in the reference = missing carving, green = extra line, yellow = both), per-item coverage, precision, F1 and best move. Drives modeling one piece at a time |
| `python tools/control_maps.py mlsd|color <image>` / `compare <ref> <render> --boxes ... --out-dir ...` | Classical ControlNet maps (no neural net): straight H/V/oblique segments (MLSD-like) with per-item F1, parallel line counts per item (stair steps, courses, pleats, glyph columns; peaks, not a period, because perspective changes the spacing), color grid with dE per 48 px cell labelled by its worst axis (`L+8` lighter, `b-13` less yellow), SSIM at 64/128/256/512 px. Also run by validate.py into `<shot>_maps/`. Neural estimators (pose, depth, normal, segmentation) left out by choice |
| `python tools/sheet_views.py <piece>.sheet.json` | Model sheet (several views): crop per view, x scale rectified per view pair, `<piece>.<view>.ref.png` + `<piece>.match.json` for `validate.py --config=`. Form phase: scene `--clay` and `lowpass_px` on both images; camera `--tele=<height>` (fov 5 deg, near-orthographic), never `--ortho` (Godot drops cast shadows and SSAO in orthographic views) |
| `python tools/match_color.py <dir> <shots> <ref prefix> --rows=y0:y1` / `python tools/sheet_rows.py ...` | Tint factor by linear ratio (reference / render) / silhouette widths per row in metres, reference vs render |
| `python tools/gen_pine_frond.py` | `assets/generated/pine_frond.png` |
| `python tools/gen_ground_cover.py` | `grass_tuft.png`, `fern.png`, `ivy.png` |
| `G --headless --path . --script tools/gen_rock_lods.gd` | `rocks_mid.res` / `rocks_low.res` (simplified rocks, 2000/400 tris) |
| `npx -y sculta-3d eval --scene --out m.glb m.sculta` | Multi-part model (one mesh per part/material) |
| `powershell -File tools/gravar_video.ps1 [-Cena] [-Segundos] [-Saida]` | 1080p 24 fps MP4 of the scene with audio (Movie Maker + ffmpeg; see `docs/validacao-e-exportacao.md`) |
| AI-generated mesh (image/text → mesh) or a ready-made mesh from a free collection (avoid cloud and paid; free downloads are fine, even non-commercial, in `assets/external/` when not redistributable) | Base for an organic piece that primitives and relief cannot close (statue, face, cloth). Save in `projetos/<p>/modelos/` or `gerado/` with an `ORIGEM.md` (source, link, license, prompt/image, date); then `MaterialLibrary`, triangle budget and validation like any piece. Restriction 4 of `CLAUDE.md` |
| `python tools/ai_mesh.py --front=F.png [--back --left --right] --out=<p>/gerado/<n>_ai.glb` | AI base mesh at no cost: sends the views to the `tencent/Hunyuan3D-2mv` Space (`pip install gradio_client`), saves the `.glb` and `<n>_ai.origem.json`. Shape only; ~10 s. Then `blender -b --python tools/blender_fit_mesh.py -- in.glb out.glb --height=H --center=x,y --mat=<material> --tris=N` puts it in the Sculta scale/position and cuts triangles; `--conform=<json from tools/sheet_spans.py <piece>.project.json out.json>` matches width and depth to the sheet per height band |
| `python tools/views_to_refs.py --front= --left= --back= --right= --out=<prefix> --height=<m> [--ppm --crop --suffix]` | Separate per-view images → crops in the sheet-shot geometry; run at two scales (40 px/m to validate, higher for colour). With `"texture": 4096` in the `.project.json`, `tools/project_relief.py` bakes the view colour into a texture (`tools/blender_project_texture.py`) instead of vertex colour (ceiling ~45 px/m). Project standard: `python tools/views_to_refs.py <piece>.views.json` (every scale in one go). |
| MCP `elevenlabs` (`.mcp.json`, `music` node, `eleven_music_v2_5`, instrumental) | Soundtrack in `projetos/<p>/audio/` + `ORIGEM.md` with prompt and IDs (exception to the CC0-assets rule); ~900 credits per 60 s track. In Godot: `AudioStreamMP3.loop = true` by script |

Python dependencies: `numpy`, `Pillow`.

## Reference scene

`projetos/draculas_castle/` (scene `castelo.tscn`, script `castelo.gd`, model `modelos/castelo.sculta`): everything in the
docs shows up there (terrain, forest, rocks, ground cover, detailed castle, floodlights, windows, lanterns, flag, ivy,
cinematic). `projetos/teste_flange/main.tscn` is the physics test scene with the studio (falling flanges).

## Available modeling tools

- Sculta (code-based CSG modeling) and Hullyeah (convex hull): MCPs in `.mcp.json`.
- Animation: in Godot itself (no Mixamo).

## Round shapes and the triplanar shader

Set `mesh_normal = 1` on `triplanar_relevo.gdshader` for statues and curved surfaces. The default (0) rests the texture
normals on the world planes, which suits masonry but shades a sphere like a cube.
