"""Reference crops in the sheet-shot geometry from separate per-view images (one figure on a flat backdrop each).

    python tools/views_to_refs.py projetos/<p>/modelos/<piece>.views.json          (the project's standard)
    python tools/views_to_refs.py --front=F.png --left=L.png --back=B.png --right=R.png --out=<prefix>
                                  --height=15.79 [--ppm=40] [--crop=300x660] [--focus_z=7.8875] [--suffix=ref]

<piece>.views.json (repo-relative paths) keeps the run repeatable and writes every scale in one go:
  {"height": 15.79, "focus_z": 7.8875, "views": {"front": "...png", "left": "...", "back": "...", "right": "..."},
   "outputs": [{"out": "projetos/<p>/modelos/<piece>", "ppm": 40, "crop": "300x660", "suffix": "ref"},
               {"out": "projetos/<p>/360/<figure>/<piece>", "ppm": 160, "crop": "1200x2640", "suffix": "hi"}]}

The counterpart of cutting views out of a single model sheet, for when each view is its own (high-resolution) image.
Per view: the figure is found against the border's median colour, scaled so its height is --height metres at --ppm
pixels per metre, its lowest row put on the ground row (crop_h / 2 + focus_z * ppm) and the centre of its base (the
pedestal: lowest 3% of the rows) on the image centre, which is x = 0 / y = 0 of the piece. Writes
<prefix>.<view>.<suffix>.png, the layout tools/project_relief.py, tools/sheet_spans.py and validate.py "ref" expect.
Run it twice for two scales: --ppm=40 for the validation refs, a higher --ppm for colour projection and AI input.
Slot names follow the shots' turn: left = turn 90 (figure facing image right), right = turn 270.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def main() -> None:
    if len(sys.argv) == 2 and sys.argv[1].endswith(".json"):
        root = Path(__file__).resolve().parent.parent
        spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        for o in spec["outputs"]:
            sys.argv = [sys.argv[0], f"--out={root / o['out']}", f"--height={spec['height']}",
                        f"--focus_z={spec.get('focus_z', 7.8875)}", f"--ppm={o['ppm']}", f"--crop={o['crop']}",
                        f"--suffix={o['suffix']}"] + [f"--{v}={root / p}" for v, p in spec["views"].items()]
            run()
        return
    run()


def run() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for v in ("front", "left", "back", "right"):
        ap.add_argument(f"--{v}")
    ap.add_argument("--out", required=True)
    ap.add_argument("--height", type=float, required=True)
    ap.add_argument("--ppm", type=float, default=40)
    ap.add_argument("--crop", default="300x660")
    ap.add_argument("--focus_z", type=float, default=7.8875)
    ap.add_argument("--suffix", default="ref")
    ap.add_argument("--bg_tol", type=float, default=40)
    a = ap.parse_args()
    cw, ch = (int(v) for v in a.crop.split("x"))
    ground = ch / 2 + a.focus_z * a.ppm
    for view in ("front", "left", "back", "right"):
        path = getattr(a, view)
        if not path:
            continue
        img = Image.open(path).convert("RGB")
        px = np.asarray(img, dtype=np.float64)
        bg = np.median(np.concatenate([px[0], px[-1], px[:, 0], px[:, -1]]), axis=0)
        mask = np.abs(px - bg).max(axis=2) > a.bg_tol
        rows = np.flatnonzero(mask.any(axis=1))
        top, bottom = rows[0], rows[-1] + 1
        base = mask[int(bottom - 0.03 * (bottom - top)):bottom]
        cols = np.flatnonzero(base.any(axis=0))
        cx = (cols[0] + cols[-1] + 1) / 2
        k = a.height * a.ppm / (bottom - top)
        scaled = img.resize((round(img.width * k), round(img.height * k)), Image.Resampling.LANCZOS)
        out = Image.new("RGB", (cw, ch), tuple(int(c) for c in bg))
        out.paste(scaled, (round(cw / 2 - cx * k), round(ground - bottom * k)))
        dst = f"{a.out}.{view}.{a.suffix}.png"
        out.save(dst)
        print(f"REF {view}: source {img.width}x{img.height}, figure rows {top}..{bottom}, scale {k:.3f} "
              f"({(bottom - top) / a.height:.0f} px/m in the source) -> {dst}")


if __name__ == "__main__":
    main()
