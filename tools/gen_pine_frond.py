"""Gera a textura de galho de pinheiro (frond) com transparência, usada nos "cartões" de folhagem.

Uso:
    python tools/gen_pine_frond.py [--seed 3] [--out assets/generated/pine_frond.png]

Desenho: haste central da base (embaixo) até a ponta (em cima), raminhos laterais e muitas agulhas.
A cobertura é densa de propósito: com mipmaps, agulhas finas demais somem à distância e a árvore "esvazia".
Precisa de Pillow (pip install pillow).
"""
import argparse
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H = 512, 1024


def needle_color(rng, light):
    g = rng.uniform(0.55, 1.0) * light
    return (int(28 * g), int(70 * g + 10), int(40 * g), 255)


def branch(draw, rng, x0, y0, angle, length, width, depth, light):
    """Raminho com agulhas dos dois lados; ramifica recursivamente."""
    steps = max(6, int(length / 6))
    x, y = x0, y0
    for i in range(steps):
        t = i / steps
        a = angle + rng.uniform(-0.04, 0.04)
        nx, ny = x + math.cos(a) * length / steps, y - math.sin(a) * length / steps
        draw.line([(x, y), (nx, ny)], fill=(55, 40, 25, 255), width=max(1, int(width * (1 - t * 0.6))))
        # agulhas: diminuem para a ponta
        nl = (20 if depth == 0 else 14) * (1 - t * 0.5) + 5
        for side in (-1, 1):
            for _ in range(1 if depth else 2):
                na = a + side * rng.uniform(0.6, 1.1)
                ex, ey = nx + math.cos(na) * nl, ny - math.sin(na) * nl
                draw.line([(nx, ny), (ex, ey)], fill=needle_color(rng, light), width=3)
        # raminhos laterais alternados, longos na base e curtos na ponta (silhueta de galho)
        if depth == 0 and i % 5 == 2 and t < 0.88:
            side = 1 if (i // 5) % 2 == 0 else -1
            for sd in (side, -side):
                branch(draw, rng, nx, ny, a + sd * rng.uniform(0.75, 0.95),
                       length * (0.34 * (1 - t) + 0.04), max(1, width * 0.45), depth + 1, light * rng.uniform(0.8, 1.15))
        x, y = nx, ny


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "assets/generated/pine_frond.png"))
    a = ap.parse_args()
    rng = random.Random(a.seed)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # haste principal: da base (embaixo, centro) até a ponta (em cima)
    branch(d, rng, W / 2, H - 4, math.pi / 2, H - 40, 7, 0, 1.0)
    # leve suavização só na cor; alfa continua binário para o alpha scissor
    rgb = img.convert("RGB").filter(ImageFilter.GaussianBlur(0.6))
    alpha = img.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    # sangra a cor das agulhas para o fundo transparente (evita borda preta nos mipmaps)
    bled = rgb.filter(ImageFilter.MaxFilter(9))
    base = Image.composite(rgb, bled, alpha)
    out = Image.merge("RGBA", (*base.split(), alpha))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    out.save(a.out)
    print("ok", a.out, out.size)


if __name__ == "__main__":
    main()
