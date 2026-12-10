# Pipeline: overview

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
| `outdoor_dusk.tscn` + `env_dusk.tres` | Outdoor preset: dusk with HDRI and moon |
| `outdoor_dusk_purple.tscn` + `env_dusk_purple.tres` + `sky_dusk_purple.gdshader` | Outdoor preset: purple nightfall, low yellowish sun, animated procedural clouds (**current one for the castle**) |
| `outdoor_preset.gd` | Script of the outdoor presets: creates the valley mist (FogVolume) only outside Compatibility |
| `camera_outdoor.tres` | Auto exposure + background blur for outdoor scenes |
| `presets/estilizado/` | Snapshot of the earlier "PS3" look (see its `LEIAME.md`) |
| `material_library.gd` (`MaterialLibrary`) | Replaces Sculta materials with the library ones; `get_material(name)` |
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
| `python tools/gen_path.py --dir projetos/<p>/gerado --from=x,z --to=x,z [--avoid=x0,z0,x1,z1] [--via=x,z]` | `terrain_path.png`: least-cost trail (A* penalizing slope) over the terrain; `terreno` draws packed dirt and the scene keeps trees/rocks/brush off it |
| `python tools/image_tiles.py <image> [--out=DIR] [--grids=2,3]` | Zoomed, overlapping tiles of a reference image with a ruler margin in original-image pixels (`full.png`, `full_grid.png`, `g<N>_r<row>c<col>.png`, `index.md`); used by the `image-to-plan` skill |
| `python tools/check_setup.py [--sculta]` | Checks dependencies (Python, numpy, Pillow, Node, Godot 4.7.2, web templates, ffmpeg) and prints the command that fixes each missing one (see `docs/en/installation.md`) |
| `python tools/plan_check.py <piece>.plano.json [--fit-camera] [--write] [--model-plans]` | Checks a creation plan: supports, overlaps, materials, parts' boxes projected through the camera against the image; fits the camera, writes the `.plano.md` tables, one sub-plan per model and the `reference` shot for `validate.json` |
| `python tools/print_check.py <piece>.spec.json [--targets] [--coupon]` | 3D-print part: diameters to model, every spec measurement checked on the mesh (inscribed hole, walls, overhangs, layer, bed) and export of `modelos/print/<piece>.3mf/.stl/.svg/.png/.report.md`; fit-test coupon (see `docs/en/3d-printing.md`) |
| `python tools/gen_pine_frond.py` | `assets/generated/pine_frond.png` |
| `python tools/gen_ground_cover.py` | `grass_tuft.png`, `fern.png`, `ivy.png` |
| `G --headless --path . --script tools/gen_rock_lods.gd` | `rocks_mid.res` / `rocks_low.res` (simplified rocks, 2000/400 tris) |
| `npx -y sculta-3d eval --scene --out m.glb m.sculta` | Multi-part model (one mesh per part/material) |
| `powershell -File tools/gravar_video.ps1 [-Cena] [-Segundos] [-Saida]` | 1080p 24 fps MP4 of the scene with audio (Movie Maker + ffmpeg; see `docs/validacao-e-exportacao.md`) |
| MCP `elevenlabs` (`.mcp.json`, `music` node, `eleven_music_v2_5`, instrumental) | Soundtrack in `projetos/<p>/audio/` + `ORIGEM.md` with prompt and IDs (exception to the CC0-assets rule); ~900 credits per 60 s track. In Godot: `AudioStreamMP3.loop = true` by script |

Python dependencies: `numpy`, `Pillow`.

## Reference scene

`projetos/draculas_castle/` (scene `castelo.tscn`, script `castelo.gd`, model `modelos/castelo.sculta`): everything in the
docs shows up there (terrain, forest, rocks, ground cover, detailed castle, floodlights, windows, lanterns, flag, ivy,
cinematic). `projetos/teste_flange/main.tscn` is the physics test scene with the studio (falling flanges).

## Available modeling tools

- Sculta (code-based CSG modeling) and Hullyeah (convex hull): MCPs in `.mcp.json`.
- Animation: in Godot itself (no Mixamo).
