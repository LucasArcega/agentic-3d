"""Base mesh from reference views with a free hosted image-to-3D model (CLAUDE.md restriction 4: AI meshes are
allowed when they cost nothing). Shape only: materials come from MaterialLibrary, fine lines from
tools/project_relief.py.

    python tools/ai_mesh.py --front=F.png [--back=B.png --left=L.png --right=R.png] --out=projetos/<p>/gerado/<name>_ai.glb
                            [--steps=30] [--octree=384] [--seed=1234] [--texture] [--space=tencent/Hunyuan3D-2mv]

Sends the images to the Hugging Face Space (third party, anonymous daily GPU quota) through gradio_client
(pip install gradio_client), saves the .glb and writes ORIGEM.md data next to it (<out>.origem.json: space, inputs,
parameters, seed, date) so the run can be repeated. The license of the generated mesh is the model's licence: record
it in the project's ORIGEM.md. --texture asks for the textured mesh too (endpoint /generation_all: colour painted from
the views, baked into the .glb), for fine detail the shape model does not carve.
"""
from __future__ import annotations

import argparse
import datetime
import json
import shutil
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for v in ("front", "back", "left", "right"):
        ap.add_argument(f"--{v}", required=v == "front")
    ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--octree", type=int, default=384)
    ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--guidance", type=float, default=5.0)
    ap.add_argument("--texture", action="store_true")
    ap.add_argument("--space", default="tencent/Hunyuan3D-2mv")
    a = ap.parse_args()

    from gradio_client import Client, handle_file

    views = {v: getattr(a, v) for v in ("front", "back", "left", "right")}
    client = Client(a.space)
    res = client.predict(
        caption=None, image=None,
        mv_image_front=handle_file(views["front"]),
        mv_image_back=handle_file(views["back"]) if views["back"] else None,
        mv_image_left=handle_file(views["left"]) if views["left"] else None,
        mv_image_right=handle_file(views["right"]) if views["right"] else None,
        steps=a.steps, guidance_scale=a.guidance, seed=a.seed, octree_resolution=a.octree,
        check_box_rembg=True, num_chunks=8000, randomize_seed=False,
        api_name="/generation_all" if a.texture else "/shape_generation")
    pick = res[1] if a.texture else res[0]
    src = pick["value"] if isinstance(pick, dict) else pick
    stats = res[3] if a.texture else res[2]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out)
    meta = {"space": a.space, "endpoint": "/generation_all" if a.texture else "/shape_generation", "views": views, "steps": a.steps, "octree": a.octree,
            "guidance": a.guidance, "seed": a.seed, "date": datetime.date.today().isoformat(), "stats": stats}
    out.with_suffix(".origem.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"AI_MESH {out} ({out.stat().st_size // 1024} KiB) stats: {stats}")


if __name__ == "__main__":
    main()
