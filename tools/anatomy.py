"""Produce a multiview clay review and compare paired, manually annotated landmarks."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.ndimage import binary_fill_holes, binary_erosion

from build import executable, ROOT

VIEWS = ["front", "profile", "three_quarter", "back", "opposite"]


def measure(spec):
    result = {}
    for view, pair in spec.get("landmarks", {}).items():
        if view not in spec.get("references", {}) or view not in VIEWS:
            raise ValueError(f"no observed reference for {view}")
        points = []
        names = list(pair["reference"])
        if not names or set(names) != set(pair["render"]):
            raise ValueError("landmarks must correspond")
        for side in ("reference", "render"):
            xy = np.array([pair[side][n] for n in names], float)
            if xy.shape != (len(names), 2) or not np.isfinite(xy).all() or np.any((xy < 0) | (xy > 1)):
                raise ValueError("expected normalized xy pairs in matched crops")
            points.append(xy)
        distances = np.linalg.norm(points[1] - points[0], axis=1)
        ratios = {}
        for label, (a, b) in pair.get("segments", {}).items():
            target, actual = (np.linalg.norm(xy[names.index(a)] - xy[names.index(b)]) for xy in points)
            if not target:
                raise ValueError("zero length reference segment")
            ratios[label] = float(actual / target)
        result[view] = dict(errors=dict(zip(names, distances.tolist())), mean=float(distances.mean()), ratios=ratios)
    return result


def sheet(out, spec, size):
    pad = 26
    board = Image.new("RGB", (size * 5, (size + pad) * len(VIEWS)), "#181b22")
    draw = ImageDraw.Draw(board)
    result = {"landmarks": measure(spec), "views": {}}
    for i, view in enumerate(VIEWS):
        normal = Image.open(out / (view + ".png")).convert("RGBA")
        alpha = normal.getchannel("A")
        mask = np.asarray(alpha) > 127
        if not mask.any():
            raise ValueError(f"empty {view}")
        xyz = np.asarray(normal, dtype=float)[:, :, :3] / 127.5 - 1

        # Blender's shader camera convention has forward-facing normals at -Z.
        xyz[:, :, 2] *= -1

        def shade(light):
            intensity = (0.18 + 0.81 * np.clip(xyz @ light, 0, 1)) ** 0.65
            rgb = (intensity[:, :, None] * [243, 222, 197]).astype("uint8")
            return Image.fromarray(rgb)

        ref = spec.get("references", {}).get(view)
        cols = [("Reference" if ref else "Inferred", Image.open(ROOT / ref).convert("RGB") if ref else None),
                ("Clay", shade([-0.42, 0.52, 0.74])), ("Raking light", shade([0.97, 0.2, 0.1])),
                ("Silhouette", ImageOps.invert(alpha).convert("RGB")), ("Normals", normal)]
        for j, (label, im) in enumerate(cols):
            x, y = j * size, i * (size + pad)
            draw.text((x + 5, y + 5), view.replace("three_quarter", "3/4") + " / " + label, fill="white")
            if im:
                tile = ImageOps.contain(im, (size, size))
                origin = (x + (size - tile.width) // 2, y + pad + (size - tile.height) // 2)
                board.paste(tile, origin, alpha if j in (1, 2, 4) else None)
        interior = binary_erosion(mask)
        changes = np.linalg.norm(np.gradient(xyz, axis=0), axis=2) + np.linalg.norm(np.gradient(xyz, axis=1), axis=2)
        result["views"][view] = dict(reference=ref, occupied_fraction=float(mask.mean()), bounds=alpha.getbbox(),
                                     enclosed_gap_px=int((binary_fill_holes(mask) & ~mask).sum()),
                                     normal_change_p90=float(np.percentile(changes[interior], 90)) if interior.any() else None)
    board.save(out / "review.png")
    (out / "review.json").write_text(json.dumps(result, indent=2), encoding="utf8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("models", nargs="+", type=Path)
    p.add_argument("--spec", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--size", type=int, default=448)
    args = p.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf8")) if args.spec else {}
    args.out.mkdir(parents=True, exist_ok=True)
    subprocess.run([executable("blender45"), "-b", "--factory-startup", "--disable-autoexec",
                    "--python-exit-code", "1", "--python", str(ROOT / "tools/blender_normals.py"),
                    "--", str(args.out.resolve()), str(args.size), *[str(f.resolve()) for f in args.models]],
                   check=True, timeout=900)
    sheet(args.out, spec, args.size)
    print(args.out / "review.png")


if __name__ == "__main__":
    main()
