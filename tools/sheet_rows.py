"""Row-by-row silhouette runs, reference vs render, for model-sheet shots (realism_mode match): where a part is too
wide, too narrow or shifted, in metres on the image axis (0 = model axis).

Usage: python tools/sheet_rows.py <validate out dir> <ref prefix> <shot> [--ppm=40] [--ground=645.5] [--step=0.25]
       [--z=a:b]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import _bg_mask  # noqa: E402


def runs(row: np.ndarray, cx: float, ppm: float) -> str:
    xs = np.where(row)[0]
    if not len(xs):
        return "-"
    out, s, p = [], xs[0], xs[0]
    for x in list(xs[1:]) + [None]:
        if x is None or x > p + 2:
            out.append("%+.2f..%+.2f" % ((s - cx) / ppm, (p - cx) / ppm))
            if x is not None:
                s = x
        if x is not None:
            p = x
    return " ".join(out)


def main() -> int:
    out_dir, prefix, shot = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    o = dict(a.split("=", 1) for a in sys.argv[4:])
    ppm, ground, step = float(o.get("--ppm", 40)), float(o.get("--ground", 645.5)), float(o.get("--step", 0.25))
    ra = Image.open(f"{prefix}.{shot}.ref.png").convert("RGB")
    rb = Image.open(out_dir / f"{shot}_desktop.png").convert("RGB").resize(ra.size)
    A, B = _bg_mask(np.asarray(ra, float), 40), _bg_mask(np.asarray(rb, float), 40)
    cx = ra.width / 2
    z0, z1 = map(float, o.get("--z", "0:%f" % (ground / ppm)).split(":"))
    z = z1
    while z >= z0:
        y = int(round(ground - z * ppm))
        if 0 <= y < A.shape[0]:
            print("%5.2f  ref %-34s render %s" % (z, runs(A[y], cx, ppm), runs(B[y], cx, ppm)))
        z -= step
    return 0


if __name__ == "__main__":
    sys.exit(main())
