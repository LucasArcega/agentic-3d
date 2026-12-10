"""Cut a reference image into zoomed, overlapping tiles so small details can be read one region at a time.

Every tile gets a ruler margin (top and left) labelled in ORIGINAL image pixels, so measurements read from any
tile are in one coordinate system. full_grid.png adds a faint grid over the whole image for locating things.

Usage:
  python tools/image_tiles.py <image> [--out=DIR] [--grids=2,3] [--size=1024] [--overlap=0.15] [--step=auto]
                                      [--no-ruler]

  <image>     reference image (PNG/JPG/WEBP)
  --out       output folder (default: build/tiles/<image stem>/)
  --grids     grid sizes to cut; 2 = 2x2, 3 = 3x3 (default: 2,3)
  --size      longest side of each tile after upscaling, without the ruler margin (default: 1024)
  --overlap   fraction each tile extends into its neighbours, so details on a seam appear whole (default: 0.15)
  --step      ruler/grid spacing in original pixels (default: auto, ~15 ticks across the full image)
  --no-ruler  plain tiles, no margin

Output: full.png, full_grid.png and g<N>_r<row>c<col>.png per tile, plus index.md with each tile's region in the
original image (pixels and as a fraction). Used by the image-to-plan skill and the plan-verifier agent; the plan
records object boxes in these original-pixel coordinates (tools/plan_check.py compares them with the camera).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

MARGIN = 34


def parse_args(argv):
    opts = {"out": None, "grids": "2,3", "size": "1024", "overlap": "0.15", "step": "auto"}
    flags = set()
    pos = []
    for a in argv:
        if a.startswith("--") and "=" in a:
            k, v = a[2:].split("=", 1)
            if k not in opts:
                sys.exit(f"unknown option --{k}")
            opts[k] = v
        elif a == "--no-ruler":
            flags.add("no-ruler")
        else:
            pos.append(a)
    if len(pos) != 1:
        sys.exit(__doc__)
    return Path(pos[0]), opts, flags


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def nice_step(span):
    raw = span / 15
    for s in (10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if s >= raw:
            return s
    return 1000


def fit(img, size):
    scale = size / max(img.size)
    return img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.LANCZOS), scale


def with_ruler(tile, x0, y0, scale, step):
    """Pad the tile with a top/left margin whose ticks are labelled in original-image pixels."""
    w, h = tile.size
    out = Image.new("RGB", (w + MARGIN, h + MARGIN), (250, 250, 250))
    out.paste(tile, (MARGIN, MARGIN))
    d = ImageDraw.Draw(out)
    f = font(13)
    minor = step / 2
    x1, y1 = x0 + w / scale, y0 + h / scale
    v = (int(x0 // minor) + 1) * minor
    while v < x1:
        px = MARGIN + (v - x0) * scale
        major = v % step == 0
        d.line([(px, MARGIN - (12 if major else 6)), (px, MARGIN - 1)], fill=(0, 0, 0), width=1)
        if major:
            d.text((px + 2, 2), str(int(v)), fill=(0, 0, 0), font=f)
        v += minor
    v = (int(y0 // minor) + 1) * minor
    while v < y1:
        py = MARGIN + (v - y0) * scale
        major = v % step == 0
        d.line([(MARGIN - (12 if major else 6), py), (MARGIN - 1, py)], fill=(0, 0, 0), width=1)
        if major:
            d.text((2, py + 1), str(int(v)), fill=(0, 0, 0), font=f)
        v += minor
    return out


def grid_overlay(img, step, size):
    small, scale = fit(img, size)
    over = small.convert("RGBA")
    layer = Image.new("RGBA", over.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(12)
    for v in range(step, img.width, step):
        x = v * scale
        d.line([(x, 0), (x, over.height)], fill=(255, 255, 255, 90), width=1)
        d.text((x + 2, 2), str(v), fill=(255, 255, 255, 230), font=f)
    for v in range(step, img.height, step):
        y = v * scale
        d.line([(0, y), (over.width, y)], fill=(255, 255, 255, 90), width=1)
        d.text((2, y + 1), str(v), fill=(255, 255, 255, 230), font=f)
    return Image.alpha_composite(over, layer).convert("RGB")


def main():
    src, opts, flags = parse_args(sys.argv[1:])
    img = Image.open(src).convert("RGB")
    out = Path(opts["out"]) if opts["out"] else Path("build/tiles") / src.stem
    out.mkdir(parents=True, exist_ok=True)
    size = int(opts["size"])
    overlap = float(opts["overlap"])
    w, h = img.size
    step = nice_step(max(w, h)) if opts["step"] == "auto" else int(opts["step"])
    ruler = "no-ruler" not in flags

    full, scale = fit(img, size)
    (with_ruler(full, 0, 0, scale, step) if ruler else full).save(out / "full.png")
    grid_overlay(img, step, size).save(out / "full_grid.png")
    lines = [f"# Tiles of {src.name} ({w}x{h})", "",
             f"Coordinates in ORIGINAL pixels (x right, y down), ruler step {step} px. "
             "Read positions on the tile margins, never in tile pixels.", "",
             "| tile | x0-x1 px | y0-y1 px | horizontal | vertical |",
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
                tile, s = fit(img.crop((x0, y0, x1, y1)), size)
                (with_ruler(tile, x0, y0, s, step) if ruler else tile).save(out / name)
                lines.append(f"| {name} | {x0}-{x1} | {y0}-{y1} | {x0 / w:.2f}-{x1 / w:.2f} | {y0 / h:.2f}-{y1 / h:.2f} |")
    (out / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
