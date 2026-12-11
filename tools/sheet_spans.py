"""Silhouette spans per height from a model sheet, for tools/blender_fit_mesh.py --conform.

    python tools/sheet_spans.py <piece>.project.json <out.json> [--step=0.1]

Reads the views, ppm, focus and bg_tol of a tools/project_relief.py spec and writes, per height z (Sculta metres),
the figure's extent in x (front view) and in y (left view; image right = -y there): {"step": s, "rows": [[z, x0, x1,
y0, y1], ...]}. Rows where a view has no figure are left out.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canny_lines import figure_mask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    step = next((float(a.split("=")[1]) for a in sys.argv[3:] if a.startswith("--step=")), 0.1)
    ppm, fz = spec["ppm"], spec["focus"][2]
    views = {v["name"]: figure_mask(Image.open(ROOT / v["image"]).convert("RGB"), spec.get("bg_tol", 40), 0)
             for v in spec["views"] if v["name"] in ("front", "left")}
    h, w = views["front"].shape
    rows = []
    z = 0.0
    while True:
        r = int(round(h / 2 - (z - fz) * ppm))
        if r < 0:
            break
        if 0 <= r < h:
            cf, cl = np.flatnonzero(views["front"][r]), np.flatnonzero(views["left"][r])
            if cf.size and cl.size:
                x0, x1 = (cf[0] - w / 2) / ppm, (cf[-1] + 1 - w / 2) / ppm
                y0, y1 = -(cl[-1] + 1 - w / 2) / ppm, -(cl[0] - w / 2) / ppm
                rows.append([round(z, 3), round(x0, 3), round(x1, 3), round(y0, 3), round(y1, 3)])
        z += step
    Path(sys.argv[2]).write_text(json.dumps({"step": step, "rows": rows}), encoding="utf-8")
    print(f"SPANS {len(rows)} rows, z {rows[0][0]}..{rows[-1][0]} -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
