"""Cut a reference image into zoomed, overlapping tiles so small details can be read one region at a time.

Usage:
  python tools/image_tiles.py <image> [--out=DIR] [--grids=2,3] [--size=1024] [--overlap=0.15]

  <image>     reference image (PNG/JPG/WEBP)
  --out       output folder (default: build/tiles/<image stem>/)
  --grids     grid sizes to cut; 2 = 2x2, 3 = 3x3 (default: 2,3)
  --size      longest side of each tile after upscaling (default: 1024)
  --overlap   fraction each tile extends into its neighbours, so details on a seam appear whole (default: 0.15)

Output: full.png (the whole image, resized) and g<N>_r<row>c<col>.png per tile, plus index.md with each tile's
region in the original image (pixels and as a fraction: left/right, top/bottom). Used by the image-to-plan skill
and the plan-verifier agent.
"""
import sys
from pathlib import Path

from PIL import Image


def parse_args(argv):
    opts = {"out": None, "grids": "2,3", "size": "1024", "overlap": "0.15"}
    pos = []
    for a in argv:
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            if k not in opts:
                sys.exit(f"unknown option --{k}")
            opts[k] = v
        else:
            pos.append(a)
    if len(pos) != 1:
        sys.exit(__doc__)
    return Path(pos[0]), opts


def fit(img, size):
    scale = size / max(img.size)
    return img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS)


def main():
    src, opts = parse_args(sys.argv[1:])
    img = Image.open(src).convert("RGB")
    out = Path(opts["out"]) if opts["out"] else Path("build/tiles") / src.stem
    out.mkdir(parents=True, exist_ok=True)
    size = int(opts["size"])
    overlap = float(opts["overlap"])
    w, h = img.size

    fit(img, size).save(out / "full.png")
    lines = [f"# Tiles of {src.name} ({w}x{h})", "", "| tile | x0-x1 px | y0-y1 px | horizontal | vertical |",
             "|---|---|---|---|---|", f"| full.png | 0-{w} | 0-{h} | whole | whole |"]
    for n in (int(g) for g in opts["grids"].split(",") if g.strip()):
        tw, th = w / n, h / n
        for r in range(n):
            for c in range(n):
                x0 = max(0, round(c * tw - tw * overlap))
                x1 = min(w, round((c + 1) * tw + tw * overlap))
                y0 = max(0, round(r * th - th * overlap))
                y1 = min(h, round((r + 1) * th + th * overlap))
                name = f"g{n}_r{r + 1}c{c + 1}.png"
                fit(img.crop((x0, y0, x1, y1)), size).save(out / name)
                lines.append(f"| {name} | {x0}-{x1} | {y0}-{y1} | {x0 / w:.2f}-{x1 / w:.2f} | {y0 / h:.2f}-{y1 / h:.2f} |")
    (out / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
