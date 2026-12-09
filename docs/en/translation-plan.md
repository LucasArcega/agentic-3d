# Translation plan (Portuguese → English source)

Goal: a bilingual project with **source code in English** (identifiers, comments, logs, help text) and documentation in
both languages (`docs/` in pt-BR, `docs/en/` in English).

## Phase 1 — done (branch `claude/english-source-phase1-*`)

Behavior unchanged; only text that nothing outside the file depends on.

| Area | What was translated |
|---|---|
| `tools/*.py` | Docstrings, comments, `print` messages, argparse descriptions and `help=` texts (every script now documents its flags in `--help`) |
| `tools/gen_rock_lods.gd` | Header doc and log message |
| `tools/gravar_video.ps1` | Comments, messages, internal variables (`$raiz`→`$root`, `$quadros`→`$frames`); **parameters kept** (they are the CLI) |
| `shared/*.gd` | Doc comments (`##`), comments and log messages. Identifiers were already English |
| `shared/*.gdshader`, `shared/materials/*.gdshader` | Comments. Uniform and function names were already English |
| `projetos/*/modelos/*.sculta` | Comments of `castelo.sculta` (`flange.sculta` has none). Part names kept |
| Docs | `README.md` (root, English), `docs/en/pipeline.md`, `docs/en/sculta.md`, this file |
| Rules | Language rule added to `CLAUDE.md` and `.claude/rules/idioma.md` |

Left out on purpose in phase 1 (being reworked by another session): `projetos/draculas_castle/castelo.gd`,
`projetos/teste_flange/main.gd`, `shared/screenshot.gd`, `shared/scene_base.gd`, `tools/validate.py`,
`docs/validacao-e-exportacao.md`. Their comments/logs should be translated once that work lands (it is meant to arrive
already in English). Frozen snapshots in `shared/presets/` are never translated.

## Phase 2 — proposed renames

Each rename must update **every** referrer in the same commit, then: `--import`, `--bake-gi` if models/paths of caches
changed, desktop + web screenshots, web export. Godot `.uid` files and `.import` files move with their source file
(prefer moving from the Godot editor or updating `res://` paths and re-importing).

### Folders and files

| Current | Proposed | Referenced by |
|---|---|---|
| `projetos/` | `projects/` | `project.godot` (`run/main_scene`), `export_presets.cfg` (filters), `CLAUDE.md`, `.claude/rules/sculta.md`, `docs/*.md`, `projetos/*/LEIAME.md`, `castelo.gd`, `castelo.tscn`, `main.gd`, `main.tscn`, all `*.import` under it, `shared/terrain_data.gd` (doc), `tools/gen_path.py`, `tools/gen_terrain.py`, `tools/gravar_video.ps1` (defaults), session notes |
| `projetos/<p>/gerado/` | `generated/` | `castelo.gd` (terrain, GI and AO caches), `export_presets.cfg` (exclude GI cache), `terrain_*.png.import`, `CLAUDE.md`, `docs/pipeline.md`, `docs/ambiente-e-luz.md`, `docs/cenario-externo.md`, `LEIAME.md`, tools' usage examples |
| `projetos/<p>/modelos/` | `models/` | `castelo.gd`, `main.gd`, `*.glb.import`, `CLAUDE.md`, `docs/pipeline.md`, `LEIAME.md`, sessions |
| `projetos/<p>/sessoes/` | `sessions/` | `CLAUDE.md`, `LEIAME.md` |
| `projetos/<p>/LEIAME.md` | `README.md` | `CLAUDE.md`, `docs/pipeline.md`; also `shared/presets/*/LEIAME.md` |
| `projetos/draculas_castle/castelo.{tscn,gd}` | `castle.{tscn,gd}` | `project.godot`, `tools/gravar_video.ps1` (default `-Cena`), `CLAUDE.md`, `docs/*`, `LEIAME.md` |
| `projetos/draculas_castle/modelos/castelo.{sculta,glb}` | `castle.{sculta,glb}` | `castelo.gd`, `docs/pipeline.md`, `LEIAME.md`, `shared/presets/estilizado/LEIAME.md` |
| `projetos/draculas_castle/gerado/castelo_{gi,ao}.res` | `castle_{gi,ao}.res` | `castelo.gd`, `export_presets.cfg` |
| `projetos/draculas_castle/audio/tema_gotico_v{1,2}.mp3`, `ORIGEM.md` | `gothic_theme_v{1,2}.mp3`, `SOURCE.md` | `castelo.gd`, `export_presets.cfg` (if filtered), `LEIAME.md` |
| `projetos/teste_flange/` | `projects/flange_test/` | `CLAUDE.md`, `docs/pipeline.md`, `main.tscn` |
| `tools/gravar_video.ps1` | `tools/record_video.ps1` | `docs/pipeline.md`, `docs/validacao-e-exportacao.md`, `LEIAME.md` |
| `docs/*.md` (pt-BR) | keep names; English copies in `docs/en/` use English names (`environment-and-lighting.md`, `materials.md`, `outdoor-scenery.md`, `performance.md`, `validation-and-export.md`) | `CLAUDE.md` index, `.claude/rules/*` |
| `.claude/rules/{exportacao,godot-cenas,materiais-e-assets,idioma}.md` | `export.md`, `godot-scenes.md`, `materials-and-assets.md`, `language.md` | nothing (loaded by path glob) |
| `shared/presets/{estilizado,anoitecer_roxo,topo_bran}/` | keep (frozen snapshots; their `.tres` contain `res://shared/presets/...` paths) | — |

### Material library names (Sculta `mat("…")` ↔ `shared/materials/<name>.tres`)

The name is the contract between the `.sculta` model, the `.glb` surface names and `MaterialLibrary`. Renaming one
means: rename the `.tres`, change `mat("…")` in every `.sculta`, regenerate the `.glb`, update the lists in code.

| Current | Proposed | Referenced by |
|---|---|---|
| `pedra` | `stone` | `castelo.sculta`, `castelo.gd` (material lists, AO list), `arch_detail.gd` (`WOBBLE`, `DRIP_MATS`), `screenshot.gd` (`--no=`), docs/rules |
| `reboco` | `plaster` | `castelo.sculta`, `castelo.gd`, `arch_detail.gd`, `ao_volume.gd` (doc), docs/rules |
| `cantaria` | `ashlar` | `castelo.sculta`, `castelo.gd`, `arch_detail.gd`, `screenshot.gd`, docs/rules |
| `telha` | `roof_tile` | `castelo.sculta`, `castelo.gd`, `arch_detail.gd`, `screenshot.gd`, docs/rules |
| `rocha` | `rock` | `castelo.sculta`, `castelo.gd`, `arch_detail.gd`, `screenshot.gd`, docs/rules |
| `madeira` | `wood` | `castelo.sculta`, `castelo.gd`, `screenshot.gd`, docs/rules |
| `metal` | `metal` (unchanged) | — |
| `janela` / `janela_escura` | `window` / `window_dark` | `castelo.sculta`, `castelo.gd`, `arch_detail.gd` (`WINDOW_MATS`), `screenshot.gd`, docs/rules |
| `casca` | `bark` | `castelo.gd` (trunks), docs |
| `chao` | `floor` | docs only |
| `folhagem` | `foliage` | `castelo.gd`, `pine_builder.gd` (doc), `ground_cover.gd` (doc); also the shader `folhagem.gdshader` (referenced by `folhagem.tres`, `grama.tres`, `hera.tres`, `samambaia.tres`) |
| `grama` | `grass` | `castelo.gd`, `ground_cover.gd` (doc) |
| `hera` | `ivy` | `castelo.gd` |
| `samambaia` | `fern` | `castelo.gd`, `ground_cover.gd` (doc) |
| `terreno` | `terrain` | `castelo.gd`; also the shader `terreno.gdshader` (referenced by `terreno.tres`) and `tools/gen_path.py` (doc) |
| `luz` (no `.tres`, emissive kept from Sculta) | `light` | `castelo.sculta`, `castelo.gd`, `material_library.gd` (doc) |
| `vidro` (no `.tres`) | `glass` | `castelo.sculta`, `castelo.gd` |

### Shader files

| Current | Proposed | Referenced by |
|---|---|---|
| `shared/materials/triplanar_relevo.gdshader` | `triplanar_relief.gdshader` | `cantaria/madeira/metal/pedra/reboco/rocha/telha.tres`, `arch_detail.gd`/`ao_volume.gd` (docs) |
| `shared/materials/terreno.gdshader` | `terrain.gdshader` | `terreno.tres` |
| `shared/materials/folhagem.gdshader` | `foliage.gdshader` | `folhagem/grama/hera/samambaia.tres` |
| `shared/materials/janela.gdshader` | `window.gdshader` | `janela.tres`, `janela_escura.tres` |
| `shared/materials/bandeira.gdshader` | `flag.gdshader` | `castelo.gd` |

Uniform names are already English: no change.

### Sculta part names (become node/mesh names in the `.glb`)

| Current | Proposed | Referenced by |
|---|---|---|
| `muralha`, `donjon`, `cantaria`, `molduras`, `telhados`, `madeira`, `janelas`, `vidro`, `lampioes` (`base`, `metal` stay) | `walls`, `keep`, `ashlar`, `frames`, `roofs`, `wood`, `windows`, `glass`, `lanterns` | `castelo.sculta`; check `castelo.gd` for node-name lookups before renaming (today it walks all `MeshInstance3D`s, so most likely only the `.glb` changes) |

### Command-line flags

| Current | Proposed | Referenced by |
|---|---|---|
| Godot user args `--shot`, `--shot-delay`, `--bench`, `--tris`, `--no=`, `--cam=`, `--cine-t=`, `--mute`, `--bake-gi` | keep (already English) | `screenshot.gd` / `scene_base.gd`, scenes, docs, `tools/validate.py` |
| `gravar_video.ps1` `-Cena -Segundos -Fps -Largura -Altura -Saida -ManterAvi` | `-Scene -Seconds -Fps -Width -Height -Output -KeepAvi` | `docs/pipeline.md`, `docs/validacao-e-exportacao.md`, `LEIAME.md` |
| Python tools flags | keep (already English) | — |

### Public GDScript API

Class names (`ArchDetail`, `AOVolume`, `MaterialLibrary`, `TerrainData`, `PineBuilder`, `GroundCover`, `FilmFinish`,
`MeshLibraryLite`) and their public methods are already English. Only oddity: `shared/mesh_set.gd` declares
`MeshLibraryLite`; proposed: rename the file to `mesh_library_lite.gd` (referenced by `rocks_*.res` via script path/uid).
Scene scripts (`castelo.gd`, `main.gd`) are covered by the other session's migration to `SceneBase`.

## Pending English docs

| pt-BR | English (to write) |
|---|---|
| `docs/materiais.md` | `docs/en/materials.md` |
| `docs/ambiente-e-luz.md` | `docs/en/environment-and-lighting.md` |
| `docs/cenario-externo.md` | `docs/en/outdoor-scenery.md` |
| `docs/validacao-e-exportacao.md` | `docs/en/validation-and-export.md` (after the validation rework lands) |
| `docs/desempenho.md` | `docs/en/performance.md` |
| `projetos/*/LEIAME.md` | English section or `README.md` per project |
| `CLAUDE.md`, `.claude/rules/*` | decide: keep pt-BR (agent instructions) or translate |
