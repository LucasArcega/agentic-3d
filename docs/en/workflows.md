# Shared Claude and Codex workflows

Run from the repository root with Python 3.10+, PyYAML, NumPy, SciPy and Pillow. Edit canonical skills in .claude/skills. Keep imported UPSTREAM.md, LICENSE and ORIGEM.md next to each local entry point. Run `python tools/check_skills.py --sync`, then `python tools/check_skills.py` and `python -m unittest discover -s tests`. Refresh client discovery if needed. The audit covers syntax, paths, operators, renderer rules and adapter drift. Use --runtime to also require executables and external assets. It does not run renders.

## Planning and builds

See the production table in `projetos/divine_triad/modelos/horus_statue.plano.json`. Each key identifies a model or an additional dependency. Specify category, backend, project-relative source and output, observed references, depends_on and validation. Generate sub-plans with `python tools/plan_check.py <plan.json> --model-plans`. Legacy plans retain an implicit Sculta route. Check actual generators before modeling.

Each project build.json declares default, targets, godot and an optional bake flag. Targets have inputs, outputs and commands (argument arrays relative to the repository root). Optional fields include depends_on for ordering, stdout for generators emitting source, and config for other scenes. An output consumed by another target creates an automatic dependency. Review trusted commands before execution. Avoid concurrent builds. The python, blender45 and blender53 tokens resolve the interpreter, BLENDER_45 and BLENDER_53. GODOT sets the engine executable. MPFB needs the extension in the 4.5 profile. Use --allow-brush-window only with active strokes and permission to open Blender 5.3.

```
python tools/build.py divine_triad --dry-run
python tools/build.py divine_triad --target osiris_head
python tools/build.py divine_triad --target isis_colossus --validate --clay --shots=reference,isis
python tools/build.py divine_triad --changed --validate
python tools/build.py draculas_castle --full --validate
python tools/build.py print_parts --target shaft_bracket
```

The first build generates the selected targets. Subsequent runs compare SHA-256 input and output hashes and the command recipe. --full forces regeneration. --target includes prerequisites only. Use --changed to propagate changes to consumers. The temple generator figure_reliefs.py defines reliefs and max_tris for the intermediate Horus and Isis body specs. With --validate, import twice and validate the selected configurations. --clay defers baking. Cache and logs live under build/assets/<project>. A failed target restores its previous files. Previously completed targets remain available. Web delivery is separate.

## Validation and recovery

Use the result.json path and run_id printed by validate.py. Check ok, errors, config, tag, scene and renderers. Read artifacts.report, contact, shots and pairs by shot and item. Apply additional stage criteria even if ok is true. Level 4 is desktop only. --export requires the selected main scene and matching templates. Only serve the result if artifacts.web lists fresh files. History in build/validate/<project>/history.jsonl preserves commands and metrics without freezing images.

```
python tools/session_report.py divine_triad --last 2
python tools/iterations.py save face_front --metrics <result.json> --key metrics.match.front.lines.face.f1 --mode max --preview <pair.png> --files <source.json> <generator.py>
python tools/iterations.py restore face_front
python tools/iterations.py restore face_front --apply
```

Use the actual metric key, min for errors and max for F1. Save valid evidence only, with fixed camera and stage. Review other views before applying. The build/iterations directory includes sources, hashes, parameters, metrics, previews and best.json. Restoration saves current files in build/recovery and verifies hashes. Rebuild after restoring. For durable snapshots use snapshot and restore-snapshot with the same files and preview syntax, without metrics. Include mutable dependencies, respect licenses and document dependencies in LEIAME.md.

## Anatomical review

`python tools/anatomy.py <mesh.glb> --out build/anatomy/face [--spec measurements.json]` accepts multiple meshes. The five orthographic views show normals, silhouettes and lighting derived from normals without cast shadows. Supported views are front, profile, opposite, three_quarter and back. Supply observed images only. The following illustrative annotations use aligned crops of equal aspect with normalized x,y coordinates from the top left.

```json
{"references":{"front":"projetos/example/front.png"},
 "landmarks":{"front":{"reference":{"jaw_l":[0.2,0.7],"jaw_r":[0.8,0.7]},
 "render":{"jaw_l":[0.21,0.7],"jaw_r":[0.79,0.7]},
 "segments":{"jaw_width":["jaw_l","jaw_r"]}}}}
```

Manually annotate each version. The report measures normalized distances and rendered to observed segment ratios. enclosed_gap_px counts gaps inside the silhouette and normal_change_p90 summarizes normal variation in the interior. Compare at fixed framing and resolution only. Inferred views only assess geometric consistency. Also review negative space, volumes and curvature transitions.
