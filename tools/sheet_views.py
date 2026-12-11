"""Cut the orthographic views out of a model sheet (turnaround: front, side, back...) into one reference image per view,
all at the same metric scale, plus the match spec for tools/validate.py (realism_mode "match", silhouette against a
flat background).

Usage:
  python tools/sheet_views.py projetos/<p>/modelos/<piece>.sheet.json [--check render_dir]

Spec (JSON, pixel coordinates of the sheet):
  sheet        sheet image (repo relative)
  out          output prefix (repo relative): writes <out>.<view>.ref.png and <out>.match.json
  px_per_m     sheet pixels per metre (vertical); sets the model scale
  ground_px    sheet row of the base bottom (z = 0 of the model)
  top_px       first sheet row kept (crop top)
  crop         [w, h] of every reference image, in output pixels (= sheet pixels after the per-view x scale)
  bg_tol       colour distance (0-255 RGB) from the sheet background that counts as figure (default 40)
  calib_rows   [y0, y1] rows of a rigid calibration object seen in every view (a box pedestal)
  pairs        [["front", "back"], ["left", "right"]]: views that must show the calibration object at the same
               width; each view's x is scaled so the pair agrees on the mean width (AI sheets drift ~5-10% between
               views of the same box; a single model cannot match both otherwise)
  views        {"front": {"x": [x0, x1], "turn": 0}, ...}: the view's column range on the sheet (anything outside is
               painted background, so neighbouring views and captions never enter the crop) and the model turn (deg
               about the vertical axis, applied by the scene with --turn=)
  bands        {"statue": [z0, z1], "base": [z0, z1]} heights (m) whose figure pixels give a mean colour (dE)
  targets      {"iou_min", "de_max", "ssim_min"}
  ssim_width   width the crops are resized to for SSIM (structure, not texture)
  lowpass_px   Gaussian sigma (sheet pixels) applied to reference and render before SSIM: removes the sheet's grain
               (pores, chisel marks) while modelling form; texture is a later phase

Prints, per view, the camera framing for validate.json (--ortho, --cam focus height) and the calibration widths.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def runs_extent(row: np.ndarray) -> tuple[int, int] | None:
    xs = np.where(row)[0]
    return (int(xs.min()), int(xs.max())) if len(xs) else None


def main() -> int:
    spec_path = Path(sys.argv[1])
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    sheet = Image.open(ROOT / spec["sheet"]).convert("RGB")
    a = np.asarray(sheet, dtype=np.float64)
    bg = np.median(np.concatenate([a[:8, :].reshape(-1, 3), a[-8:, :].reshape(-1, 3)]), 0)
    fg = np.linalg.norm(a - bg, axis=2) > spec.get("bg_tol", 40)
    y0, y1 = spec["calib_rows"]
    views = spec["views"]
    calib = {}
    for name, v in views.items():
        x0, x1 = v["x"]
        widths, centers = [], []
        for y in range(y0, y1 + 1):
            e = runs_extent(fg[y, x0:x1])
            if e:
                widths.append(e[1] - e[0] + 1)
                centers.append(x0 + (e[0] + e[1]) / 2)
        calib[name] = (float(np.median(widths)), float(np.median(centers)))
    scale = {n: 1.0 for n in views}
    for pair in spec.get("pairs", []):
        mean = sum(calib[n][0] for n in pair) / len(pair)
        for n in pair:
            scale[n] = mean / calib[n][0]
    w, h = spec["crop"]
    top = spec["top_px"]
    ppm = spec["px_per_m"]
    out = ROOT / spec["out"]
    for name, v in views.items():
        x0, x1 = v["x"]
        sx = scale[name]
        cx = calib[name][1]
        src_w = w / sx
        left = cx - src_w / 2
        masked = a.copy()
        masked[:, :x0] = bg
        masked[:, x1:] = bg
        img = Image.fromarray(masked.astype(np.uint8))
        # crop with background padding, then resize x only
        canvas = Image.new("RGB", (int(np.ceil(src_w)) + 2, h), tuple(int(c) for c in bg))
        canvas.paste(img.crop((int(np.floor(left)), top, int(np.floor(left)) + canvas.width, top + h)), (0, 0))
        frac = left - np.floor(left)
        ref = canvas.transform((w, h), Image.AFFINE, (1 / sx, 0, frac, 0, 1, 0), Image.BICUBIC)
        ref.save(f"{out}.{name}.ref.png")
        print(f"{name}: calib width {calib[name][0]:.0f} px, centre {cx:.1f}, x scale {sx:.3f} -> {out.name}.{name}.ref.png")
    focus_z = (spec["ground_px"] - (top + h / 2)) / ppm
    k = max(1.0, min(2.0, 960 / h))  # Godot clamps the window to the screen height (1080 p: ~1061), changing the aspect
    print(f"camera: --ortho={h / ppm:.4f}  focus height {focus_z:.4f} m  (Godot y), resolution {round(k * w)}x{round(k * h)}"
          " (keep the window below the screen height or the aspect changes)")
    print(f"calibration object: {calib[spec['pairs'][0][0]][0] * scale[spec['pairs'][0][0]] / ppm:.3f} m wide, "
          f"{calib[spec['pairs'][1][0]][0] * scale[spec['pairs'][1][0]] / ppm:.3f} m deep" if len(spec.get("pairs", [])) > 1 else "")
    match = {"silhouette": "background", "bg_tol": spec.get("bg_tol", 40),
             "figures": {"statue": [0, 0, w, h]},
             "bands": {k: [round(spec["ground_px"] - top - z1 * ppm), round(spec["ground_px"] - top - z0 * ppm)]
                       for k, (z0, z1) in spec.get("bands", {}).items()},
             "ssim_width": spec.get("ssim_width", w), "lowpass_px": spec.get("lowpass_px", 0),
             "targets": spec.get("targets", {})}
    for k in ("items", "lines"):  # per-piece boxes (view pixels, same in every view) and the line mode pass through
        if k in spec:
            match[k] = spec[k]
    Path(f"{out}.match.json").write_text(json.dumps(match, indent=1), encoding="utf-8")
    print(f"match spec: {out.name}.match.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
