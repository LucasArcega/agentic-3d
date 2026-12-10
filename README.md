# Agentic 3D

**English** · [Português](README.pt-BR.md)

An agent-driven 3D pipeline: models are written as code in **[Sculta](https://www.npmjs.com/package/sculta-3d)**
(`npx -y sculta-3d`), assembled in **Godot 4.7.2** (scene, materials, lighting, physics) and shipped to **desktop
(Forward+)** and **web (Compatibility / WebGL 2)**. The goal is to grow *this* pipeline with reusable pieces in
`shared/` and `tools/`, rather than swap in external tools.

The main scene is **Dracula's Castle** (`projetos/draculas_castle/`): a gothic castle on a hill at purple dusk, an
eroded procedural terrain, a pine forest, ground cover, ivy, lit windows with fake interiors, and a 60 s single-take
cinematic, running at 24 FPS on desktop and on integrated GPUs in the browser.

## Projects

| Project | What it is |
|---|---|
| [`draculas_castle`](projetos/draculas_castle/LEIAME.md) | Main scene (desktop and web): the castle, terrain, forest and cinematic |
| [`divine_triad`](projetos/divine_triad/LEIAME.md) | Egyptian desert temple with three colossi; so far only the creation plan made from a reference image |
| `teste_flange` | Physics test with the studio preset |
| `print_parts` | Functional parts for 3D printing (no Godot scene; `.3mf` for a Bambu Lab A1) |

## Layout

```
projetos/<name>/   one folder per project: scene, script, modelos/ (.sculta + .glb), gerado/ (generated data), sessoes/
shared/            reusable presets, materials, shaders and scripts (ArchDetail, MaterialLibrary, TerrainData, ...)
tools/             generators and checks (terrain, trails, vegetation textures, Poly Haven fetcher, video recorder,
                   validate.py, image_tiles.py, plan_check.py)
.claude/           skills and agents that drive the pipeline with Claude Code
assets/            CC0 Poly Haven assets and generated textures
docs/              pipeline knowledge in Portuguese; docs/en/ in English
```

Folder and material names are still Portuguese (`projetos`, `gerado`, `pedra`, `reboco`...); renaming them is phase 2
of [`docs/en/translation-plan.md`](docs/en/translation-plan.md).

## Running

Requirements: Godot 4.7.2, Node.js (for Sculta), Python 3 with `numpy` and `Pillow`.

```powershell
# open the main scene on desktop
godot --path .
# screenshot on desktop and with the web renderer
godot --path . -- --mute --shot=build/shots/desktop.png --shot-delay=6
godot --path . --rendering-method gl_compatibility -- --mute --shot=build/shots/web.png --shot-delay=4
# rebuild a model
npx -y sculta-3d eval --scene --out projetos/draculas_castle/modelos/castelo.glb projetos/draculas_castle/modelos/castelo.sculta
# export and serve the web build (http://localhost:8060)
godot --headless --path . --export-release "Web" build/web/index.html
python -m http.server 8060 --bind 127.0.0.1 --directory build/web
```

Each tool documents itself: `python tools/<tool>.py --help`. For checks, prefer `python tools/validate.py <project>`:
it takes desktop and web screenshots with the Godot window hidden, builds a contact sheet, lists errors and, with
`--full`, measures FPS and triangles. A shot with `"ref"` in `validate.json` also writes a reference | render | blend
comparison.

## Agent workflow

The pipeline is meant to be driven by [Claude Code](https://claude.com/claude-code) through the skills in
`.claude/skills/` and the agents in `.claude/agents/`, which point to `docs/` instead of copying it.

- **From image to plan:** the `image-to-plan` skill takes a reference image, asks the realism level (default:
  ultra-realistic, Octane-render look), fixes camera and scale first, and writes `modelos/<piece>.plano.md` plus a
  `.plano.json` with camera, ruler and part boxes. `tools/plan_check.py` checks support, overlaps and how the camera
  projects each part against the image; up to 5 loops with the `plan-verifier` agent list what is missing. It ends
  with one sub-plan per Sculta model.
- **From plan to scene:** the `plan-to-model` skill runs on Opus as the orchestrator. It builds what the plan
  needs (climate preset, materials, scene), sends each sub-plan to a `sculta-modeler` agent (Sonnet, or Opus for
  organic models), accepts each model only when its boxes match the plan JSON, places the camera from the plan,
  regenerates and validates against the reference image, looping fixes back to the same modeler.
- **3D printing:** the `print-part` skill makes functional parts for a Bambu Lab A1 (PLA/PETG). It asks every
  measurement that must fit real hardware, writes a `<piece>.spec.json` with fits and tolerances, models in
  millimetres from computed targets (nominal + fit gap + hole compensation), and loops `tools/print_check.py`, which
  measures the exported mesh (inscribed hole diameters, walls, overhangs, layer heights, bed) until zero errors. It
  exports `.3mf`/`.stl` and a fit-test coupon to calibrate the printer profile.
- **Model → scene:** `sculta-part` / `sculta-modeler` (compile-and-fix loop), `regenerate` (eval, import, GI/AO,
  validate, web), `validate`, `web-check`, `debug-render`, `add-material`, `polyhaven-asset`, `new-climate-preset`.
- **Review and record:** `visual-reviewer` (unbiased look at screenshots, also against a reference),
  `performance-meter`, `reference-scout`, `snapshot`, `record-video`, `session-wrapup`.
- **Model per task:** the session (Opus) plans and does creative work; Sonnet runs visual review, research, the Sculta
  loop, performance and focused plan checks; Opus also models organic shapes (statues, faces, animals); Haiku only
  runs command chains, pure measurement and code searches, never image reading.

## Documentation

| Topic | English | Português |
|---|---|---|
| Pipeline overview, files and tools | [docs/en/pipeline.md](docs/en/pipeline.md) | [docs/pipeline.md](docs/pipeline.md) |
| Modeling in Sculta | [docs/en/sculta.md](docs/en/sculta.md) | [docs/sculta.md](docs/sculta.md) |
| 3D printing | [docs/en/3d-printing.md](docs/en/3d-printing.md) | [docs/impressao-3d.md](docs/impressao-3d.md) |
| Materials and shaders | pending | [docs/materiais.md](docs/materiais.md) |
| Environment presets, sky, light, GI | pending | [docs/ambiente-e-luz.md](docs/ambiente-e-luz.md) |
| Outdoor scenery | pending | [docs/cenario-externo.md](docs/cenario-externo.md) |
| Screenshots, flags, web export | pending | [docs/validacao-e-exportacao.md](docs/validacao-e-exportacao.md) |
| Performance | pending | [docs/desempenho.md](docs/desempenho.md) |
| Translation plan | [docs/en/translation-plan.md](docs/en/translation-plan.md) | — |

## Conventions

- Code, identifiers and comments in **English**; docs in pt-BR in `docs/` and in English in `docs/en/`.
- Every visual change is validated by screenshot on desktop **and** with `--rendering-method gl_compatibility`.
- Light and sky only through shared presets; surfaces through the material library; assets only CC0 from Poly Haven
  or generated by scripts in `tools/`. Full rules in [`CLAUDE.md`](CLAUDE.md).
