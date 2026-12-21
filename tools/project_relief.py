"""Relief projected from model-sheet views onto curved meshes: the carving channel for surfaces a flat panel cannot
cover (musculature, wig strands, feathers, pleats). Stage 3, "carving", of .claude/rules/staged-match.md; the flat
counterpart is tools/relief_panel.py.

    python tools/project_relief.py <piece>.project.json [--maps-only] [--blender=PATH]

Two steps, one command:
  1. here (numpy/scipy): one height map per view from the reference crop: grooves along its Canny lines plus the
     band-passed brightness, zero outside the figure and near its outline (the silhouette is not carving). Saved to
     build/project_relief/<name>/<view>.npz and <view>.height.png (mid grey = surface, dark = carved in).
  2. Blender, no window (tools/blender_project_relief.py): each part is refined to `cell`, every vertex is projected
     into each view that sees it (facing the camera and not hidden behind another part), the heights are blended by
     facing and the vertex moves along its normal. Writes one .glb per part, material names kept.
The scene loads the *_relief.glb instead of the plain part, with MaterialLibrary.apply and WITHOUT ArchDetail.

Spec (Sculta coordinates, metres, Z-up, front = -y; the same camera as the sheet shots of validate.py:
--tele, --cam pitch, --turn):
  {
    "name": "horus_statue",
    "parts": [{"in": "projetos/<p>/gerado/horus_statue_body.glb", "out": "projetos/<p>/gerado/horus_statue_body_relief.glb"}],
    "context": ["projetos/<p>/modelos/horus_statue_pedestal.glb"],     occluders only, not displaced
    "views": [{"name": "front", "image": "projetos/<p>/modelos/horus_statue.front.ref.png", "turn": 0}, ...],
    "ppm": 40,                    reference pixels per metre
    "focus": [0, 0, 7.8875],      point at the image centre (Sculta)
    "pitch": 0.06,                camera pitch in radians (the --cam pitch of the sheet shots)
    "bg_tol": 40,                 figure = farther than this from the backdrop colour (validate.py _bg_mask)
    "depth": 0.05,                metres for height 1.0
    "lines": 1.0, "line_width": 0.03, "sigma": 1.2, "density": 0.2,    grooves on the Canny lines
    "luminance": 0.5, "band": [0.04, 0.3],     band-passed brightness as height, band in metres (fine, coarse)
    "edge_margin": 0.08,          metres from the outline where the height fades to zero
    "soft": 0.8,                  blur of the height map in pixels
    "cell": 0.035, "max_tris": 250000, "sharp_angle": 50, "z_range": [z0, z1]   (z_range optional: only this band)
    "color": true,                also blend the views' colour into a vertex colour attribute (COLOR_0 of the .glb)
    "color_margin": 3,            pixels from the outline left unpainted (backdrop bleeding in), filled from neighbours
    "color_bg_dist": 0.22,        linear-RGB distance to the backdrop colour below which a pixel is not stone
    "delight": 0.7, "delight_radius": 0.6    remove the sheet's painted light: 0..1 and the low-pass radius in metres
    "patterns": [{"name", "part", "boxes", "exclude", "axis", "radius", "fade", "families": [...]}]   directed carving:
                                  clean groove families (lines or rays) instead of the photo inside the boxes
                                  (kilt pleats, nemes stripes, beard rings); see pattern() in blender_project_relief.py
    "texture": 4096,              colour only, baked into an N x N albedo texture instead of vertex colour (no
                                  displacement; tools/blender_project_texture.py): for views sharper than the mesh
    "texture_tris": 200000, "color_power": 8, "occlusion_cell": 0.02     triangle budget, view blend sharpness, depth cell
  }
Model sheets drawn by hand or by an image model are not consistent between views (5-10% drift, a hand that moves):
where two views disagree the blend softens both, so check the printed "inside the reference figure" share per view
(below ~0.85 the part does not sit where that view shows it: fix the form first, stage 1-2).
"""
from __future__ import annotations

import os
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canny_lines import canny, luminance  # noqa: E402
from validate import _bg_mask  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BLENDER = os.getenv("BLENDER_45", "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe")


def height_map(img: Image.Image, spec: dict) -> tuple[np.ndarray, np.ndarray]:
    """Height (-1.5..1.5, negative = carved in) and figure mask of one reference view."""
    ppm = spec["ppm"]
    mask = _bg_mask(np.asarray(img, dtype=np.float64), spec.get("bg_tol", 40))
    mask = ndimage.binary_fill_holes(ndimage.binary_opening(mask, iterations=1))
    lum = luminance(img)
    inside = ndimage.distance_transform_edt(mask) / ppm  # metres from the outline
    h = np.zeros_like(lum)
    if spec.get("lines", 1.0):
        edges = canny(lum, spec.get("sigma", 1.2), spec.get("density", 0.2))
        edges &= inside > spec.get("edge_margin", 0.08)  # the silhouette itself is the strongest line: drop it
        dist = ndimage.distance_transform_edt(~edges) / ppm
        h -= spec.get("lines", 1.0) * np.exp(-(dist / spec.get("line_width", 0.03)) ** 2)
    if spec.get("luminance", 0.5):
        fine, coarse = spec.get("band", [0.04, 0.3])
        # blur only with figure pixels (normalized convolution): the backdrop must not bleed into the edges
        m = mask.astype(float)

        def blur(sig):
            return ndimage.gaussian_filter(lum * m, sig) / (ndimage.gaussian_filter(m, sig) + 1e-6)
        band = blur(fine * ppm) - blur(coarse * ppm)
        h += spec.get("luminance", 0.5) * np.clip(band / (2.0 * band[mask].std() + 1e-9), -1, 1)
    h *= np.clip(inside / max(spec.get("edge_margin", 0.08), 1e-6), 0, 1)
    if spec.get("soft", 0.8) > 0:
        h = ndimage.gaussian_filter(h, spec.get("soft", 0.8))
    return np.clip(h, -1.5, 1.5).astype(np.float32), mask


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a.split("=", 1) if "=" in a else (a, "1") for a in sys.argv[1:] if a.startswith("--"))
    if len(args) != 1:
        sys.exit(__doc__)
    spec_path = Path(args[0]).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    work = ROOT / "build" / "project_relief" / spec["name"]
    work.mkdir(parents=True, exist_ok=True)
    for v in spec["views"]:
        img = Image.open(ROOT / v["image"]).convert("RGB")
        h, mask = height_map(img, spec)
        np.savez(work / f"{v['name']}.npz", height=h, mask=mask)
        Image.fromarray(np.clip(127.5 + 85.0 * h, 0, 255).astype(np.uint8)).save(work / f"{v['name']}.height.png")
        print(f"{v['name']}: height {h.min():+.2f}..{h.max():+.2f}, figure {100 * mask.mean():.0f}% of the image -> "
              f"{(work / (v['name'] + '.height.png')).relative_to(ROOT).as_posix()}")
    if "--maps-only" in opt:
        return 0
    step = "blender_project_texture.py" if spec.get("texture") else "blender_project_relief.py"
    cmd = [opt.get("--blender", BLENDER), "-b", "--python-exit-code", "1", "--python", str(Path(__file__).with_name(step)),
           "--", str(spec_path), str(work)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = [ln for ln in r.stdout.splitlines() if ln.startswith(("RELIEF", "TEXTURE", "Error", "Traceback", "  File")) or "Error" in ln]
    print("\n".join(out) if out else r.stdout[-2000:])
    if r.returncode != 0 or not any(ln.startswith("RELIEF done") for ln in out):
        print(r.stderr[-2000:])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
