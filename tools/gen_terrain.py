"""Gera o relevo do cenário externo: morro central + serras ao fundo, com erosão hidráulica.

Uso:
    python tools/gen_terrain.py --out projetos/<nome>/gerado [--seed 3] [--drops 160000] [--preview saida.png]

Saídas (na pasta --out do projeto):
  terrain.bin       float32: [N, tamanho_m, topo_y, platô_m] + N*N alturas (linha = z, coluna = x)
  terrain_flow.png  R = escoamento (ravinas úmidas), G = sedimento depositado; mapeia o quadrado
                    [-tamanho/2, +tamanho/2] em x/z. Usado pelo shader do terreno.
A cena lê o .bin com TerrainData (shared/terrain_data.gd). Precisa de numpy e Pillow.
"""
import argparse
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
N = 513
SIZE = 420.0
HILL_HEIGHT = 34.0
HILL_RADIUS = 32.0
PLATEAU = 21.0


def value_noise(x, z, freq, rng):
    """Ruído de gradiente (Perlin) remapeado para 0..1; domínio girado por chamada (sem padrão em grade)."""
    g = 256
    ang = rng.uniform(0, 2 * np.pi, (g, g))
    gxs, gzs = np.cos(ang), np.sin(ang)
    th = rng.uniform(0, 2 * np.pi)
    off = rng.uniform(0, 1000, 2)
    u = (x * np.cos(th) - z * np.sin(th)) * freq + off[0]
    v = (x * np.sin(th) + z * np.cos(th)) * freq + off[1]
    i0, j0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - i0, v - j0

    def dot(ii, jj, du, dv):
        return gxs[jj % g, ii % g] * du + gzs[jj % g, ii % g] * dv

    n00 = dot(i0, j0, fu, fv)
    n10 = dot(i0 + 1, j0, fu - 1, fv)
    n01 = dot(i0, j0 + 1, fu, fv - 1)
    n11 = dot(i0 + 1, j0 + 1, fu - 1, fv - 1)
    su = fu * fu * fu * (fu * (fu * 6 - 15) + 10)
    sv = fv * fv * fv * (fv * (fv * 6 - 15) + 10)
    a = n00 * (1 - su) + n10 * su
    b = n01 * (1 - su) + n11 * su
    return np.clip((a * (1 - sv) + b * sv) * 0.7071 + 0.5, 0, 1)


def fbm(x, z, freq, octaves, rng, ridged=False):
    total, amp, norm = 0.0, 1.0, 0.0
    for _ in range(octaves):
        n = value_noise(x, z, freq, rng)
        if ridged:
            n = 1.0 - np.abs(n * 2 - 1)
            n = n * n
        total = total + n * amp
        norm += amp
        amp *= 0.5
        freq *= 2.0
    return total / norm


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def base_height(rng):
    xs = np.linspace(-SIZE / 2, SIZE / 2, N)
    X, Z = np.meshgrid(xs, xs)  # H[z, x]
    # leve distorção do domínio: o morro não fica um sino perfeito
    wx = (fbm(X, Z, 0.012, 3, rng) - 0.5) * 22
    wz = (fbm(X, Z, 0.012, 3, rng) - 0.5) * 22
    Xw, Zw = X + wx, Z + wz
    r = np.sqrt(Xw ** 2 + Zw ** 2)
    hill = HILL_HEIGHT * np.exp(-(r ** 2) / (2 * HILL_RADIUS ** 2))
    # serras ao fundo: cristas (ridged) + massa de baixa frequência
    far = smoothstep(70, 190, np.sqrt(X ** 2 + Z ** 2))
    mass = fbm(Xw, Zw, 0.006, 3, rng) * 40
    crest = fbm(Xw, Zw, 0.014, 5, rng, ridged=True) * 28
    detail = (fbm(X, Z, 0.05, 4, rng) - 0.5) * 4
    return X, Z, hill + far * (mass + crest) + detail


def erode(H, drops, rng, cell):
    """Erosão hidráulica por gotas, em lotes vetorizados. Devolve (H, escoamento, depósito)."""
    n = H.shape[0]
    flow = np.zeros_like(H)
    depo = np.zeros_like(H)
    inertia, capacity, min_slope = 0.08, 6.0, 0.01
    k_dep, k_ero, evap, gravity, steps = 0.25, 0.25, 0.03, 9.8, 48
    batch = 8192
    hflat = H.reshape(-1)

    def sample(px, pz):
        ix, iz = px.astype(int), pz.astype(int)
        fx, fz = px - ix, pz - iz
        i00 = iz * n + ix
        h00, h10 = hflat[i00], hflat[i00 + 1]
        h01, h11 = hflat[i00 + n], hflat[i00 + n + 1]
        gx = (h10 - h00) * (1 - fz) + (h11 - h01) * fz
        gz = (h01 - h00) * (1 - fx) + (h11 - h10) * fx
        h = h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz
        return h, gx / cell, gz / cell, i00, fx, fz

    def splat(arr, i00, fx, fz, amt):
        a = arr.reshape(-1)
        np.add.at(a, i00, amt * (1 - fx) * (1 - fz))
        np.add.at(a, i00 + 1, amt * fx * (1 - fz))
        np.add.at(a, i00 + n, amt * (1 - fx) * fz)
        np.add.at(a, i00 + n + 1, amt * fx * fz)

    done = 0
    while done < drops:
        m = min(batch, drops - done)
        done += m
        px = rng.uniform(1, n - 2, m)
        pz = rng.uniform(1, n - 2, m)
        dx = np.zeros(m); dz = np.zeros(m)
        vel = np.ones(m); water = np.ones(m); sed = np.zeros(m)
        alive = np.ones(m, bool)
        for _ in range(steps):
            idx = np.nonzero(alive)[0]
            if idx.size == 0:
                break
            h, gx, gz, i00, fx, fz = sample(px[idx], pz[idx])
            ndx = dx[idx] * inertia - gx * (1 - inertia)
            ndz = dz[idx] * inertia - gz * (1 - inertia)
            ln = np.sqrt(ndx ** 2 + ndz ** 2)
            ok = ln > 1e-6
            ndx = np.where(ok, ndx / np.maximum(ln, 1e-6), 0)
            ndz = np.where(ok, ndz / np.maximum(ln, 1e-6), 0)
            npx, npz = px[idx] + ndx, pz[idx] + ndz
            inside = ok & (npx >= 1) & (npx < n - 2) & (npz >= 1) & (npz < n - 2)
            alive[idx[~inside]] = False
            idx, h, i00, fx, fz = idx[inside], h[inside], i00[inside], fx[inside], fz[inside]
            ndx, ndz, npx, npz = ndx[inside], ndz[inside], npx[inside], npz[inside]
            nh = sample(npx, npz)[0]
            dh = nh - h
            w, v, s = water[idx], vel[idx], sed[idx]
            cap = np.maximum(-dh, min_slope) * v * w * capacity
            deposit_mask = (s > cap) | (dh > 0)
            amt_dep = np.where(dh > 0, np.minimum(dh, s), (s - cap) * k_dep)
            amt_ero = np.minimum((cap - s) * k_ero, -dh)
            amt = np.where(deposit_mask, amt_dep, -amt_ero)  # + deposita, - escava
            splat(H, i00, fx, fz, amt)
            splat(depo, i00, fx, fz, np.maximum(amt, 0))
            splat(flow, i00, fx, fz, w)
            sed[idx] = s - amt
            vel[idx] = np.sqrt(np.maximum(v * v + (-dh) * gravity, 0.01))
            water[idx] = w * (1 - evap)
            px[idx], pz[idx], dx[idx], dz[idx] = npx, npz, ndx, ndz
    return H, flow, depo


def blur(a, k=1):
    out = a.copy()
    for _ in range(k):
        p = np.pad(out, 1, mode="edge")
        out = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 4 * p[1:-1, 1:-1]) / 8
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--drops", type=int, default=160000)
    ap.add_argument("--preview")
    ap.add_argument("--out", required=True, help="pasta do projeto, ex.: projetos/draculas_castle/gerado")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    X, Z, H = base_height(rng)
    cell = SIZE / (N - 1)
    H, flow, depo = erode(H, a.drops, rng, cell)
    H = blur(H, 1)  # tira os picos de 1 célula da erosão
    # platô do castelo: achata o topo e funde com a encosta
    r = np.sqrt(X ** 2 + Z ** 2)
    top_y = float(H[r < 6].mean())
    t = smoothstep(PLATEAU, PLATEAU + 8, r)
    H = top_y * (1 - t) + H * t

    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "terrain.bin", "wb") as f:
        f.write(struct.pack("<4f", N, SIZE, top_y, PLATEAU))
        f.write(H.astype("<f4").tobytes())
    fl = np.log1p(blur(flow, 2))
    fl = np.clip(fl / np.percentile(fl, 99.5), 0, 1)
    dp = np.clip(blur(depo, 2) / max(np.percentile(depo, 99.5), 1e-6), 0, 1)
    img = np.stack([fl, dp, np.zeros_like(fl)], -1)
    Image.fromarray((img * 255).astype(np.uint8)).save(out / "terrain_flow.png")
    if a.preview:
        gz, gx = np.gradient(H, cell)
        shade = np.clip(0.5 + (-gx * 0.6 - gz * 0.6) / np.sqrt(1 + gx ** 2 + gz ** 2), 0, 1)
        Image.fromarray((shade * 255).astype(np.uint8)).save(a.preview)
    print(f"ok N={N} topo={top_y:.2f} faixa={H.min():.1f}..{H.max():.1f}")


if __name__ == "__main__":
    main()
