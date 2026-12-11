"""Linear colour ratio reference / render over the figure pixels of model-sheet shots (realism_mode match):
the per-channel factor to multiply a material tint by (.claude/rules/realismo-nivel-4.md, "Cor por razão linear").

Usage: python tools/match_color.py <validate out dir> <shot,shot,...> <ref prefix> [--rows=y0:y1] [--tol=40]
  e.g. python tools/match_color.py build/validate/divine_triad/validate.horus_statue/r1 front,back \
       projetos/divine_triad/modelos/horus_statue --rows=22:546
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import _bg_mask  # noqa: E402


def lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def main() -> int:
    out_dir, shots, prefix = Path(sys.argv[1]), sys.argv[2].split(","), sys.argv[3]
    opts = dict(a.split("=", 1) for a in sys.argv[4:])
    tol = float(opts.get("--tol", 40))
    sa, sb = [], []
    for s in shots:
        ra = Image.open(f"{prefix}.{s}.ref.png").convert("RGB")
        rb = Image.open(out_dir / f"{s}_desktop.png").convert("RGB").resize(ra.size)
        a, b = np.asarray(ra, dtype=np.float64), np.asarray(rb, dtype=np.float64)
        if "--rows" in opts:
            y0, y1 = map(int, opts["--rows"].split(":"))
            a, b = a[y0:y1], b[y0:y1]
        sa.append(lin(a[_bg_mask(a, tol)]))
        sb.append(lin(b[_bg_mask(b, tol)]))
    ma, mb = np.concatenate(sa).mean(0), np.concatenate(sb).mean(0)
    print("reference linear", np.round(ma, 4), " render linear", np.round(mb, 4), " ratio", np.round(ma / mb, 3))
    return 0


if __name__ == "__main__":
    sys.exit(main())
