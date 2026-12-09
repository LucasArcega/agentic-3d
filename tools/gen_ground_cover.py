"""Generate the ground-cover vegetation textures (cards with transparency) into assets/generated/:
  grass_tuft.png  grass tuft (thin blades rising from the base, at the bottom)
  ivy.png         ivy sprig (lobed leaves on stems), to cover walls
  fern.png        fern frond (stem from the base, at the bottom, to the tip, at the top, with leaflets)

Usage: python tools/gen_ground_cover.py [--seed 5]
Same scheme as tools/gen_pine_frond.py: binary alpha (alpha scissor) and color bled into the background.
"""
import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets/generated"


def finish(img, path):
    rgb = img.convert("RGB").filter(ImageFilter.GaussianBlur(0.5))
    alpha = img.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    bled = rgb.filter(ImageFilter.MaxFilter(9))
    base = Image.composite(rgb, bled, alpha)
    Image.merge("RGBA", (*base.split(), alpha)).save(path)
    cov = sum(1 for v in alpha.get_flattened_data() if v) / (img.size[0] * img.size[1])
    print("ok", path.name, img.size, f"coverage {cov:.2f}")


def grass(rng):
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(110):
        x0 = w / 2 + rng.gauss(0, 50)
        lean = rng.uniform(-0.9, 0.9)
        length = rng.uniform(0.45, 0.97) * h
        width = rng.uniform(9, 15)
        dry = rng.random() < 0.25
        g = rng.uniform(0.6, 1.0)
        col = (int(110 * g), int(100 * g), int(50 * g), 255) if dry else (int(55 * g), int(95 * g), int(35 * g), 255)
        pts = []
        steps = 14
        for i in range(steps + 1):
            t = i / steps
            x = x0 + lean * length * 0.5 * t * t
            y = h - 2 - length * t
            pts.append((x, y, width * (1 - t * 0.9)))
        for (xa, ya, wa), (xb, yb, wb) in zip(pts, pts[1:]):
            d.line([(xa, ya), (xb, yb)], fill=col, width=max(1, int(wa)))
    finish(img, OUT / "grass_tuft.png")


def fern(rng):
    w, h = 512, 1024
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    steps = 60
    x, y = w / 2, h - 4
    for i in range(steps):
        t = i / steps
        nx, ny = w / 2 + math.sin(t * 2.2) * 18, h - 4 - (h - 30) * (i + 1) / steps
        d.line([(x, y), (nx, ny)], fill=(60, 80, 30, 255), width=max(2, int(6 * (1 - t))))
        if t > 0.08:
            # leaflets: larger mid-frond, each with notches (lobes)
            size = math.sin(min(1, (t - 0.08) / 0.92) * math.pi) ** 0.7 * 200 + 12
            for side in (-1, 1):
                ang = math.radians(rng.uniform(62, 78))
                g = rng.uniform(0.75, 1.05)
                col = (int(60 * g), int(120 * g), int(35 * g), 255)
                for k in range(14):
                    s = k / 14
                    px = nx + side * math.sin(ang) * size * s
                    py = ny - math.cos(ang) * size * s
                    lobe = (1 - s) * 13 + 5
                    d.ellipse([px - lobe, py - lobe * 0.7, px + lobe, py + lobe * 0.7], fill=col)
                d.line([(nx, ny), (nx + side * math.sin(ang) * size, ny - math.cos(ang) * size)],
                       fill=(70, 100, 35, 255), width=2)
        x, y = nx, ny
    finish(img, OUT / "fern.png")


def ivy_leaf(d, cx, cy, size, ang, col, vein):
    # ivy leaf: 5 lobes (polar outline), with light veins
    pts = []
    for i in range(60):
        t = i / 60 * 2 * math.pi
        lobes = 0.72 + 0.28 * abs(math.cos(t * 2.5))
        r = size * lobes * (0.85 if math.sin(t) > 0.6 else 1.0)
        a = t + ang
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=col)
    for k in range(5):
        a = ang + (k - 2) * 0.62 - math.pi / 2
        d.line([(cx, cy), (cx + math.cos(a) * size * 0.8, cy + math.sin(a) * size * 0.8)], fill=vein, width=2)


def ivy(rng):
    w, h = 512, 512
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # stems winding from bottom to top, alternating leaves
    for stem in range(4):
        x, y = rng.uniform(80, 430), h - 2
        a = -math.pi / 2 + rng.uniform(-0.5, 0.5)
        while y > 20 and 10 < x < w - 10:
            nx, ny = x + math.cos(a) * 14, y + math.sin(a) * 14
            d.line([(x, y), (nx, ny)], fill=(70, 55, 35, 255), width=3)
            if rng.random() < 0.75:
                side = rng.choice((-1, 1))
                la = a + side * rng.uniform(0.8, 1.4)
                lx, ly = nx + math.cos(la) * 22, ny + math.sin(la) * 22
                d.line([(nx, ny), (lx, ly)], fill=(60, 70, 35, 255), width=2)
                g = rng.uniform(0.55, 1.0)
                ivy_leaf(d, lx, ly, rng.uniform(22, 38), rng.uniform(0, 6.28),
                         (int(30 * g), int(70 * g), int(25 * g), 255), (int(80 * g), int(110 * g), int(60 * g), 255))
            a += rng.uniform(-0.35, 0.35)
            a = max(-math.pi + 0.3, min(-0.3, a))
            x, y = nx, ny
    finish(img, OUT / "ivy.png")


def main():
    ap = argparse.ArgumentParser(description="Generate ground-cover vegetation cards into assets/generated/.")
    ap.add_argument("--seed", type=int, default=5, help="random seed (reproducible output)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    grass(random.Random(a.seed))
    fern(random.Random(a.seed + 1))
    ivy(random.Random(a.seed + 2))


if __name__ == "__main__":
    main()
