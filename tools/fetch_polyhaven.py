"""Baixa assets CC0 do Poly Haven para assets/ (texturas PBR, HDRIs e modelos glTF).

Uso:
    python tools/fetch_polyhaven.py castle_wall_slates clay_roof_tiles_02 --res 1k
    python tools/fetch_polyhaven.py belfast_sunset_puresky --res 2k

O tipo (textura, hdri, modelo) vem da própria API. Cada asset baixado é registrado em
assets/polyhaven.json (id, tipo, resolução, licença). Arquivos já existentes são pulados.
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
UA = {"User-Agent": "agentic-3d-pipeline"}
ROOT = Path(__file__).resolve().parent.parent / "assets"
TYPES = {0: "hdris", 1: "textures", 2: "models"}
# mapas: cor, normal (OpenGL), AO/Rough/Metal empacotados e altura (para relevo/parallax)
TEXTURE_MAPS = {"Diffuse": "diff", "nor_gl": "nor_gl", "arm": "arm", "Displacement": "disp"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def download(url, dest: Path):
    if dest.exists():
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r, open(tmp, "wb") as f:
        while chunk := r.read(1 << 16):
            f.write(chunk)
    tmp.replace(dest)
    return True


def pick_res(options, res):
    if res in options:
        return res
    order = ["1k", "2k", "4k", "8k"]
    return next((r for r in order if r in options), next(iter(options)))


def fetch(asset_id, res):
    info = get_json(f"{API}/info/{asset_id}")
    kind = TYPES[info["type"]]
    files = get_json(f"{API}/files/{asset_id}")
    out = ROOT / kind / asset_id
    got = []
    if kind == "hdris":
        r = pick_res(files["hdri"], res)
        f = files["hdri"][r]["hdr"]
        dest = out / f"{asset_id}_{r}.hdr"
        download(f["url"], dest) and got.append(dest)
    elif kind == "textures":
        for key, short in TEXTURE_MAPS.items():
            if key not in files:
                continue
            r = pick_res(files[key], res)
            dest = out / f"{asset_id}_{short}_{r}.jpg"
            download(files[key][r]["jpg"]["url"], dest) and got.append(dest)
    else:
        r = pick_res(files["gltf"], res)
        g = files["gltf"][r]["gltf"]
        dest = out / f"{asset_id}_{r}.gltf"
        download(g["url"], dest) and got.append(dest)
        for rel, inc in g.get("include", {}).items():
            d = out / rel
            download(inc["url"], d) and got.append(d)
    return kind, info.get("name", asset_id), got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--res", default="1k")
    a = ap.parse_args()
    manifest_path = ROOT / "polyhaven.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8")) if manifest_path.exists() else {}
    for asset_id in a.ids:
        try:
            kind, name, got = fetch(asset_id, a.res)
        except Exception as e:  # segue para o próximo asset
            print(f"ERRO {asset_id}: {e}", file=sys.stderr)
            continue
        manifest[asset_id] = {"type": kind, "name": name, "res": a.res, "license": "CC0",
                              "url": f"https://polyhaven.com/a/{asset_id}"}
        print(f"{kind:9} {asset_id}: {len(got)} arquivo(s) novo(s)")
    ROOT.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf8")


if __name__ == "__main__":
    main()
