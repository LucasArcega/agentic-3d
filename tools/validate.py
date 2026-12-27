"""Validate a project in one command: import, shots on desktop (Forward+) and web (Compatibility),
contact sheet, error scan, and optionally benchmark, triangle count, GI bake and web export.

Usage:
  python tools/validate.py <project> [--full] [--bake] [--export] [--only=desktop|web] [--shots=a,b]
                                     [--skip-import] [--show] [--args=--no=a,b] [--tag=NAME] [--godot=PATH]
                                [--config=FILE.json]

  <project>     folder under projetos/ (reads projetos/<project>/validate.json)
  --full        also run the benchmark (desktop) and the triangle count (web), checked against the budget
  --bake        recompute cached GI/AO first (scene flag --bake-gi)
  --export      export the web build to build/web/ at the end
  --only        run shots on one renderer only
  --shots       run only these shots (names from validate.json)
  --show        show the Godot windows (default: hidden, same image and FPS)
  --args        extra scene args for every shot, bench and tris run, comma-free list separated by spaces,
                e.g. --args="--no=sdfgi,trees" to isolate a cost (keys in docs/desempenho.md)
  --tag         write to build/validate/<project>/<tag>/ so runs can be compared (before/after)
  --config      another config in the project folder instead of validate.json (a second scene of the project, e.g.
                validate.horus_statue.json for a turnaround); output goes to build/validate/<project>/<config stem>/

Output: build/validate/<project>/ with one PNG per shot and renderer, contact.png (rows = shots,
columns = desktop | web) and report.md. Exit code 1 if anything failed (script/shader errors, budget).

validate.json:
  {
    "scene": "projetos/<project>/<scene>.tscn",
    "shot_delay": {"desktop": 6, "web": 5},
    "shots": [{"name": "overview", "args": ["--cam=yaw,pitch,dist,fx,fy,fz"]}, ...],
               optional per shot: "resolution": "1448x1086" (window size), "ref": "projetos/<p>/modelos/x.ref.png"
               (writes <shot>_<renderer>_vs_ref.png: reference | render | 50% blend, for the visual-reviewer,
               and <shot>_<renderer>_dual.png: cyan = only in the reference, red = only in the render;
               "reference" mode; tools/plan_check.py prints this shot from the plan camera)
    "bench": {"args": [["--cine-t=22"], ...], "seconds": 6, "resolution": "1920x1080"},
    "budget": {"fps_min": 23.0, "web_tris_max": 700000},
    "bake_delay": 60,
    "ignore_errors": ["leaked"],
    "realism_level": 4,         optional; 4 = ultra-realistic, desktop only: no web shots, web triangles or web
                                export, and the image budget below is enforced (.claude/rules/realismo-nivel-4.md)
    "image_budget": {...}       optional overrides of IMAGE_BUDGET_L4 (a deliberate color grade may raise cast_max;
                                note why in the session note)
    "realism_mode": "photo"     level 4 target: "photo" (default, the 10-item gate) or "match" (look like the
                                reference: a shot with "ref" and "match": "<regions>.json" gets silhouette IoU per
                                figure, dE per color region and SSIM in report.md, checked against the targets;
                                in "photo" mode the same table is written but not enforced)
  }

Match spec against a model sheet (written by tools/sheet_views.py): "silhouette": "background" segments the figure
as everything farther than bg_tol from each image's own background colour (median of its border) instead of "not
sky"; "bands": {"name": [row0, row1]} give the mean colour of figure pixels in those rows (dE); "ssim_width" resizes
for SSIM, which is averaged over the figure (union of both silhouettes), not the flat backdrop; "lowpass_px" blurs
both images by the same Gaussian (reference pixels) first, so the reference's grain does not count while modelling
form (render the scene untextured too: --args="--clay", SceneBase / MaterialLibrary.clay); "lines": "inner" scores
the lines without the silhouette, threshold per item box (tools/canny_lines.py inner mode: in clay the outline
against the backdrop otherwise hides every inner line of the render).
A shot with "match" and "items" also gets <shot>_pairs/<item>_pair.png (tools/item_pairs.py): reference | render |
lines per item, for the visual-reviewer in compare mode. "items_by_shot": {"<shot>": {"<item>": box}} adds or
overrides boxes for one shot (turnaround views: the raised arm and the back pillar move from view to view).

Every desktop shot also gets image metrics in report.md (crushed blacks, clipped whites, color cast and midtone
chroma, CIELAB); at realism level 4 they are checked against the image budget.
"""
import argparse
import json
import os
import re
import uuid
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from canny_lines import compare as canny_compare, figure_mask
from item_pairs import pairs as item_pairs
from control_maps import compare as control_compare, report_lines as control_report

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GODOT = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/"
    "Godot_v4.7.2-stable_win64_console.exe")
if not DEFAULT_GODOT.exists():
    DEFAULT_GODOT = Path(shutil.which("godot_console") or shutil.which("godot") or DEFAULT_GODOT).resolve()
ERROR_RE = re.compile(r"SCRIPT ERROR|SHADER ERROR|Parse Error|Failed to load|Cannot open|^ERROR:", re.M)
WEB = ["--rendering-method", "gl_compatibility"]
# Level-4 image budget (calibrated 2026-12-10 on the castle, whose close shots had 25-34% crushed blacks and a
# midtone cast of ~45): what a photograph of the same scene would not exceed.
IMAGE_BUDGET_L4 = {"black_pct_max": 5.0, "clip_pct_max": 1.0, "cast_max": 15.0, "chroma_mid_max": 30.0}


def hidden_window(show: bool) -> dict:
    """Windows: start Godot with its window hidden (SW_HIDE via STARTUPINFO) and no console window.
    The hidden window still renders, so shots and FPS are the same. --window-minimized and --position are
    ignored by Godot, and a minimized window stops drawing (shots hang)."""
    if show or os.name != "nt":
        return {}
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0  # SW_HIDE
    return {"startupinfo": si, "creationflags": subprocess.CREATE_NO_WINDOW}


def gui_exe(godot: str, show: bool) -> str:
    """The *_console.exe is only a launcher: it starts the GUI exe as a child that does not inherit SW_HIDE,
    so the window showed up anyway. Call the GUI exe directly when hiding (stdout pipes still work)."""
    p = Path(godot)
    if show or os.name != "nt" or not p.name.endswith("_console.exe"):
        return godot
    gui = p.with_name(p.name.replace("_console.exe", ".exe"))
    return str(gui) if gui.exists() else godot


class Run:
    def __init__(self, godot: str, ignore: list[str], show: bool = False):
        self.godot = gui_exe(godot, show)
        self.show = show
        self.ignore = ignore
        self.errors: list[str] = []
        self.commands = []

    def godot_run(self, label: str, engine_args: list[str], user_args: list[str], timeout: int = 300) -> str:
        cmd = [self.godot, "--path", str(ROOT), *engine_args]
        if user_args:
            cmd += ["--", *user_args]
        t0 = time.time()
        try:
            self.commands.append(cmd)
            result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                 timeout=timeout, **hidden_window(self.show))
            out = result.stdout + "\n" + result.stderr
            if result.returncode:
                self.errors.append(f"{label}: exit {result.returncode} — {out.strip()[-600:]}")
        except subprocess.TimeoutExpired:
            self.errors.append(f"{label}: timeout after {timeout} s")
            return ""
        bad = []
        for line in out.splitlines():
            if ERROR_RE.search(line) and not any(i in line for i in self.ignore):
                bad.append(line.strip())
        if bad:
            self.errors.append(f"{label}: " + " | ".join(dict.fromkeys(bad))[:600])
        print(f"  {label}: {time.time() - t0:.0f} s" + (f"  ({len(bad)} error lines)" if bad else ""), flush=True)
        return out


def contact_sheet(rows: list[tuple[str, list[Path | None]]], cols: list[str], out: Path, w: int = 640) -> None:
    h = w * 9 // 16
    pad = 28
    sheet = Image.new("RGB", (w * len(cols), (h + pad) * len(rows)), (20, 20, 24))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for r, (name, paths) in enumerate(rows):
        y = r * (h + pad)
        for c, p in enumerate(paths):
            draw.text((c * w + 8, y + 5), f"{name} - {cols[c]}", fill=(230, 230, 230), font=font)
            if p and p.exists():
                with Image.open(p) as original:
                    tile = ImageOps.contain(original.convert("RGB"), (w, h))
                    sheet.paste(tile, (c * w + (w - tile.width) // 2, y + pad + (h - tile.height) // 2))
            else:
                draw.text((c * w + 8, y + pad + h // 2), "(missing)", fill=(220, 80, 80), font=font)
    sheet.save(out)


def to_lab(c: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """sRGB in 0..1 (H, W, 3) -> CIELAB L*, a*, b* (D65)."""
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = lin @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return 116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])


def image_metrics(png: Path) -> dict:
    """Photographic sanity of a render, in CIELAB: % of crushed blacks (L* < 3), % of clipped whites (a channel
    >= 254), color cast (length of the mean a*b* of midtones, L* 25-85) and mean midtone chroma."""
    c = np.asarray(Image.open(png).convert("RGB"), dtype=np.float64) / 255.0
    lum, a, b = to_lab(c)
    mid = (lum > 25) & (lum < 85)
    has_mid = bool(mid.any())
    return {"black_pct": float((lum < 3).mean() * 100), "clip_pct": float((c.max(-1) >= 254 / 255).mean() * 100),
            "cast": float(np.hypot(a[mid].mean(), b[mid].mean())) if has_mid else 0.0,
            "chroma_mid": float(np.hypot(a, b)[mid].mean()) if has_mid else 0.0}


def ref_compare(ref: Path, render: Path, out: Path, h: int = 540) -> None:
    """Reference | render | 50% blend, same height, render resized to the reference aspect."""
    a = Image.open(ref).convert("RGB")
    w = round(a.width * h / a.height)
    a = a.resize((w, h))
    b = Image.open(render).convert("RGB").resize((w, h))
    sheet = Image.new("RGB", (w * 3, h + 28), (20, 20, 24))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i, (img, label) in enumerate(((a, "reference"), (b, "render"), (Image.blend(a, b, 0.5), "blend 50%"))):
        sheet.paste(img, (i * w, 28))
        draw.text((i * w + 8, 5), label, fill=(230, 230, 230), font=font)
    sheet.save(out)
    # two-colour overlay at the reference size: reference grey in red, render grey in green+blue, each stretched to
    # full contrast. cyan = only in the reference, red = only in the render, grey = both. A pale clay render on a pale
    # backdrop vanishes in the 50% blend; here each limb, hand and head reads as its own colour (check them per view
    # before any projected colour or relief: staged-match.md, rule 4)
    r = ImageOps.autocontrast(Image.open(ref).convert("L"))
    d = ImageOps.autocontrast(Image.open(render).convert("L").resize(r.size, Image.LANCZOS))
    Image.merge("RGB", (r, d, d)).save(out.with_name(out.name.replace("_vs_ref", "_dual")))


# realism_mode "match" (.claude/rules/realismo-nivel-4.md, "Dois modos"): acceptance by numbers against the
# reference, from a regions file drawn once over the reference image (pixel coordinates of the reference):
#   {"figures": {"horus": [x0, y0, x1, y1], ...}   boxes where the figure stands against the sky: silhouette =
#                                                   not-sky pixels (sky = blue, b* < SKY_B), IoU render x reference
#    "regions": {"sky": [[x0, y0, x1, y1], ...], "stone": [...], ...}   rectangles; mean CIELAB per region, dE76
#    "targets": {"iou_min": 0.8, "de_max": 10, "ssim_min": 0.5}}
MATCH_TARGETS = {"iou_min": 0.8, "de_max": 10.0}  # SSIM: report only unless the spec sets "ssim_min" (staged-match.md, rule 4)
SKY_B = -8.0  # b* below this is sky (the scenes are warm stone and sand under a blue sky)


def _box_mean(x: np.ndarray, k: int) -> np.ndarray:
    """Mean over k x k windows (valid part), by summed-area table."""
    s = np.pad(x, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return (s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)


def ssim(a: np.ndarray, b: np.ndarray, k: int = 7, mask: np.ndarray | None = None) -> float:
    """Mean SSIM of two L* images (0..100), uniform k x k windows; with a mask (same size as a), only the windows
    centred on mask pixels count."""
    c1, c2 = (0.01 * 100) ** 2, (0.03 * 100) ** 2
    ma, mb = _box_mean(a, k), _box_mean(b, k)
    va, vb = _box_mean(a * a, k) - ma * ma, _box_mean(b * b, k) - mb * mb
    cov = _box_mean(a * b, k) - ma * mb
    m = ((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))
    if mask is not None:
        h = k // 2
        sel = mask[h:h + m.shape[0], h:h + m.shape[1]]
        return float(m[sel].mean()) if sel.any() else 0.0
    return float(m.mean())


def _bg_mask(rgb: np.ndarray, tol: float) -> np.ndarray:
    """Figure pixels of an image on a flat backdrop: farther than tol (RGB 0-255) from the median border colour."""
    border = np.concatenate([rgb[:4].reshape(-1, 3), rgb[-4:].reshape(-1, 3), rgb[:, :4].reshape(-1, 3),
                             rgb[:, -4:].reshape(-1, 3)])
    return np.linalg.norm(rgb - np.median(border, 0), axis=2) > tol


def _detail(l: np.ndarray, k: int = 5) -> float:
    """Local contrast: std of L* minus its k x k box blur (carving, joints, edges; not the big masses)."""
    return float((l[k // 2:-(k // 2), k // 2:-(k // 2)] - _box_mean(l, k)).std())


def item_metrics(ref: Path, render: Path, items: dict, sheet: Path, side: int = 192) -> dict:
    """Per-item structure for working one piece at a time: each box (reference pixels) is cropped from reference and
    render, resized so its longest side is `side` px, and scored by SSIM on L* and by the detail ratio (render local
    contrast / reference; < 1 = carving washed out, > 1 = too busy). Writes a sheet: reference | render per item."""
    ra = Image.open(ref).convert("RGB")
    rb = Image.open(render).convert("RGB").resize(ra.size)
    out, tiles = {}, []
    for name, (x0, y0, x1, y1) in items.items():
        s = side / max(x1 - x0, y1 - y0)
        size = (max(16, round((x1 - x0) * s)), max(16, round((y1 - y0) * s)))
        ca, cb = (im.crop((x0, y0, x1, y1)).resize(size, Image.BILINEAR) for im in (ra, rb))
        la = to_lab(np.asarray(ca, dtype=np.float64) / 255.0)[0]
        lb = to_lab(np.asarray(cb, dtype=np.float64) / 255.0)[0]
        da = _detail(la)
        out[name] = {"ssim": ssim(la, lb), "detail": _detail(lb) / da if da > 1e-6 else 0.0}
        tiles.append((name, ra.crop((x0, y0, x1, y1)), rb.crop((x0, y0, x1, y1))))
    bw, bh, pad = 440, 300, 6  # each crop fits a bw x bh box
    rows = []
    for name, ca, cb in tiles:
        f = min(bw / ca.width, bh / ca.height)
        w, th = round(ca.width * f), round(ca.height * f)
        row = Image.new("RGB", (2 * bw + 3 * pad, bh + 22), (24, 24, 24))
        row.paste(ca.resize((w, th), Image.BILINEAR), (pad, 20))
        row.paste(cb.resize((w, th), Image.BILINEAR), (2 * pad + bw, 20))
        ImageDraw.Draw(row).text((pad, 4), f"{name}  SSIM {out[name]['ssim']:.2f}  detail {out[name]['detail']:.2f}"
                                 "   (reference | render)", fill=(230, 230, 230))
        rows.append(row)
    if rows:
        cols = 2
        cw = max(r.width for r in rows)
        rh = max(r.height for r in rows)
        img = Image.new("RGB", (cw * cols, rh * ((len(rows) + cols - 1) // cols)), (24, 24, 24))
        for i, r in enumerate(rows):
            img.paste(r, ((i % cols) * cw, (i // cols) * rh))
        img.save(sheet)
    return out


def match_metrics(ref: Path, render: Path, spec: dict, overlay: Path) -> dict:
    """Silhouette IoU per figure, dE76 per region and low-res structure (SSIM) of render x reference; writes an
    overlay (reference silhouette red, render green, both yellow; region boxes outlined)."""
    ra = Image.open(ref).convert("RGB")
    rb = Image.open(render).convert("RGB").resize(ra.size)
    la = to_lab(np.asarray(ra, dtype=np.float64) / 255.0)
    lb = to_lab(np.asarray(rb, dtype=np.float64) / 255.0)
    out = {"iou": {}, "de": {}}
    ov = np.asarray(ra.convert("L").convert("RGB"), dtype=np.float64) * 0.35
    flat = spec.get("silhouette") == "background"
    if flat:
        tol = spec.get("bg_tol", 40)
        ma_full = _bg_mask(np.asarray(ra, dtype=np.float64), tol)
        mb_full = _bg_mask(np.asarray(rb, dtype=np.float64), tol)
    for name, (x0, y0, x1, y1) in spec.get("figures", {}).items():
        if flat:
            fa, fb = ma_full[y0:y1, x0:x1], mb_full[y0:y1, x0:x1]
        else:
            fa = la[2][y0:y1, x0:x1] >= SKY_B
            fb = lb[2][y0:y1, x0:x1] >= SKY_B
        union = (fa | fb).sum()
        out["iou"][name] = float((fa & fb).sum() / union) if union else 0.0
        sub = ov[y0:y1, x0:x1]
        sub[fa & ~fb] = (230, 40, 40)
        sub[fb & ~fa] = (40, 220, 60)
        sub[fa & fb] = (230, 210, 60)
    for name, boxes in spec.get("regions", {}).items():
        ma, mb = [], []
        for x0, y0, x1, y1 in boxes:
            ma.append(np.stack([c[y0:y1, x0:x1].reshape(-1) for c in la], 1))
            mb.append(np.stack([c[y0:y1, x0:x1].reshape(-1) for c in lb], 1))
        out["de"][name] = float(np.linalg.norm(np.concatenate(ma).mean(0) - np.concatenate(mb).mean(0)))
    if flat:  # mean colour of the figure pixels in a band of rows (statue, base)
        for name, (y0, y1) in spec.get("bands", {}).items():
            sa_, sb_ = ma_full[y0:y1], mb_full[y0:y1]
            if sa_.any() and sb_.any():
                ca = np.stack([c[y0:y1][sa_] for c in la], 1).mean(0)
                cb = np.stack([c[y0:y1][sb_] for c in lb], 1).mean(0)
                out["de"][name] = float(np.linalg.norm(ca - cb))
    w = spec.get("ssim_width", 256)  # structure at low resolution: big masses and carved bands, not texture
    h = round(ra.height * w / ra.width)
    lp = spec.get("lowpass_px", 0)  # same Gaussian on both: the reference's grain (pores) must not count as form
    fa, fb = (ra.filter(ImageFilter.GaussianBlur(lp)), rb.filter(ImageFilter.GaussianBlur(lp))) if lp else (ra, rb)
    sa = to_lab(np.asarray(fa.resize((w, h), Image.BILINEAR), dtype=np.float64) / 255.0)[0]
    sb = to_lab(np.asarray(fb.resize((w, h), Image.BILINEAR), dtype=np.float64) / 255.0)[0]
    union = None
    if flat:
        union = np.asarray(Image.fromarray(((ma_full | mb_full) * 255).astype(np.uint8)).resize((w, h))) > 127
    out["ssim"] = ssim(sa, sb, mask=union)
    out["ssim_width"] = w
    img = Image.fromarray(ov.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for name, boxes in spec.get("regions", {}).items():
        for x0, y0, x1, y1 in boxes:
            d.rectangle((x0, y0, x1, y1), outline=(80, 160, 255), width=2)
            d.text((x0 + 4, y0 + 2), name, fill=(80, 160, 255))
    for name, (x0, y0, x1, y1) in spec.get("figures", {}).items():
        d.rectangle((x0, y0, x1, y1), outline=(255, 255, 255), width=1)
        d.text((x0 + 4, y0 + 2), f"{name} IoU {out['iou'][name]:.2f}", fill=(255, 255, 255))
    img.save(overlay)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--bake", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--only", choices=["desktop", "web"])
    ap.add_argument("--shots")
    ap.add_argument("--skip-import", action="store_true")
    ap.add_argument("--show", action="store_true", help="show the Godot windows (default: hidden)")
    ap.add_argument("--args", default="", help="extra scene args, space separated (use --args=\"...\")")
    ap.add_argument("--tag", default="", help="output subfolder for before/after comparisons")
    ap.add_argument("--godot", default=os.environ.get("GODOT", str(DEFAULT_GODOT)))
    ap.add_argument("--config", default="", help="config file in the project folder instead of validate.json")
    a = ap.parse_args()

    for value in (a.project, a.config, a.tag):
        if value and (not re.fullmatch(r"[\w.-]+", value) or value in (".", "..")):
            ap.error(f"invalid path component: {value}")
    cfg_path = ROOT / "projetos" / a.project / (a.config or "validate.json")
    if not cfg_path.exists():
        print(f"missing {cfg_path}", file=sys.stderr)
        return 2
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    scene = cfg["scene"]
    out_dir = ROOT / "build" / "validate" / a.project
    if a.config:
        out_dir /= Path(a.config).stem
    if a.tag:
        out_dir /= a.tag
    extra_args = a.args.split()
    out_dir.mkdir(parents=True, exist_ok=True)
    result_path = out_dir / "result.json"
    result_path.unlink(missing_ok=True)
    level = int(cfg.get("realism_level", 0))
    desktop_only = level >= 4
    shots = cfg.get("shots", [{"name": "default", "args": []}])
    names = {s["name"] for s in shots}
    if not shots or len(names) != len(shots) or any(not re.fullmatch(r"[\w.-]+", n) for n in names):
        ap.error("expected unique shot names")
    if a.shots:
        wanted = set(a.shots.split(","))
        if wanted - names:
            ap.error(f"unknown shots: {sorted(wanted - names)}")
        shots = [s for s in shots if s["name"] in wanted]
    if desktop_only and (a.only == "web" or a.export):
        ap.error("desktop-only project: no web shots or export")
    if a.export:
        main_scene = re.search(r'^run/main_scene="res://([^"]+)"', (ROOT / "project.godot").read_text(encoding="utf8"), re.M)
        if not main_scene or main_scene[1] != scene.removeprefix("res://"):
            ap.error("export would launch a different main scene")
    run_id = uuid.uuid4().hex
    artifacts = {}
    metrics = {}
    def relative(path):
        return path.relative_to(ROOT).as_posix()

    run = Run(a.godot, cfg.get("ignore_errors", []), a.show)
    report: list[str] = [f"# Validation: {a.project}", "", f"Scene: `{scene}`",
                         *([f"Extra args: `{a.args}`"] if extra_args else []), ""]
    t_start = time.time()

    if not a.skip_import:
        print("import", flush=True)
        run.godot_run("import", ["--headless", "--import"], [], timeout=600)

    if a.bake:
        print("bake GI/AO", flush=True)
        run.godot_run("bake", [scene], ["--mute", "--bake-gi", f"--shot={out_dir / 'bake.png'}",
                                        f"--shot-delay={cfg.get('bake_delay', 60)}"], timeout=900)

    # shots: desktop and web of the same framing run side by side
    mode = cfg.get("realism_mode", "photo")
    renderers = [a.only] if a.only else (["desktop"] if desktop_only else ["desktop", "web"])
    if desktop_only:
        report += [f"Realism level {level}: desktop only (no web shots, web triangles or web export).", ""]
    delay = cfg.get("shot_delay", {"desktop": 6, "web": 5})
    print(f"shots ({len(shots)} x {len(renderers)})", flush=True)

    def shot(job):
        s, r = job
        png = out_dir / f"{s['name']}_{r}.png"
        png.unlink(missing_ok=True)
        engine = ([] if r == "desktop" else WEB) + (["--resolution", s["resolution"]] if s.get("resolution") else []) + [scene]
        user = ["--mute", *s.get("args", []), *extra_args, f"--shot={png}", f"--shot-delay={delay[r]}"]
        worker = Run(a.godot, run.ignore, a.show)
        worker.godot_run(f"{s['name']} {r}", engine, user, timeout=120)
        if not png.exists() and worker.errors and "timeout" in worker.errors[-1]:
            worker.errors.pop()
            worker.godot_run(f"{s['name']} {r} (retry)", engine, user, timeout=120)
        if not png.exists():
            worker.errors.append(f"{s['name']} {r}: no image written")
        return png, worker

    jobs = [(s, r) for s in shots for r in renderers]
    with ThreadPoolExecutor(max_workers=2) as pool:
        pngs = []
        for png, worker in pool.map(shot, jobs):
            pngs.append(png)
            run.commands.extend(worker.commands)
            run.errors.extend(worker.errors)
    rows = [(s["name"], [pngs[i * len(renderers) + k] for k in range(len(renderers))]) for i, s in enumerate(shots)]
    if rows:
        contact_sheet(rows, renderers, out_dir / "contact.png")
        artifacts["contact"] = relative(out_dir / "contact.png")
        artifacts["shots"] = {p.stem: relative(p) for p in pngs if p.exists()}
        artifacts["pairs"] = {}
        report += ["## Shots", "", f"Contact sheet: `{(out_dir / 'contact.png').relative_to(ROOT).as_posix()}`", ""]
        for i, s in enumerate(shots):
            ref = ROOT / s["ref"] if s.get("ref") else None
            if not ref:
                continue
            if not ref.exists():
                run.errors.append(f"{s['name']}: reference {s['ref']} not found")
                continue
            for k, r in enumerate(renderers):
                png = pngs[i * len(renderers) + k]
                if png.exists():
                    cmp = out_dir / f"{s['name']}_{r}_vs_ref.png"
                    ref_compare(ref, png, cmp)
                    artifacts[cmp.stem] = relative(cmp)
                    report.append(f"Reference comparison: `{cmp.relative_to(ROOT).as_posix()}`")
        report.append("")
        if any(s.get("ref") and s.get("match") for s in shots):
            enforce = mode == "match"
            report += ["## Match (reference)", "", "Targets enforced (realism_mode match)." if enforce else
                       "Report only: realism_mode is photo, targets not enforced.", ""]
            for i, s in enumerate(shots):
                if not s.get("ref") or not s.get("match"):
                    continue
                spec = json.loads((ROOT / s["match"]).read_text(encoding="utf-8"))
                # per-view item boxes (a raised arm or a back pillar sits elsewhere in each view of a turnaround)
                spec["items"] = {**spec.get("items", {}), **spec.get("items_by_shot", {}).get(s["name"], {})}
                tg = {**MATCH_TARGETS, **spec.get("targets", {})}
                k = renderers.index("desktop") if "desktop" in renderers else 0
                png = pngs[i * len(renderers) + k]
                if not png.exists() or not (ROOT / s["ref"]).exists():
                    continue
                rw, rh = Image.open(ROOT / s["ref"]).size
                pw, ph = Image.open(png).size
                if abs(pw / ph - rw / rh) > 0.005:
                    # a window taller than the screen is clipped: the vertical fov then covers fewer pixels and
                    # every horizontal position drifts (divine_triad: 1448x1086 came out 1448x1061, 2.3%)
                    run.errors.append(f"match {s['name']}: render {pw}x{ph} has not the reference aspect ({rw}x{rh}); "
                                      "use a smaller resolution with the same aspect")
                ovl = out_dir / f"{s['name']}_match.png"
                m = match_metrics(ROOT / s["ref"], png, spec, ovl)
                report += [f"Shot `{s['name']}`, overlay `{ovl.relative_to(ROOT).as_posix()}` (red = only in the "
                           "reference, green = only in the render)", "", "| measure | value | target |", "|---|---|---|"]
                data = metrics.setdefault("match", {})[s["name"]] = dict(m, overlay=relative(ovl))
                for name, v in m["iou"].items():
                    report.append(f"| silhouette {name} (IoU) | {v:.2f} | >= {tg['iou_min']} |")
                    if v < tg["iou_min"]:
                        (run.errors.append if enforce else (lambda _m: None))(f"match {s['name']}: silhouette {name} IoU {v:.2f} < {tg['iou_min']}")
                for name, v in m["de"].items():
                    report.append(f"| color {name} (dE) | {v:.1f} | <= {tg['de_max']} |")
                    if v > tg["de_max"]:
                        (run.errors.append if enforce else (lambda _m: None))(f"match {s['name']}: color {name} dE {v:.1f} > {tg['de_max']}")
                report.append(f"| structure (SSIM, {m['ssim_width']} px{', low-pass ' + str(spec['lowpass_px']) + ' px' if spec.get('lowpass_px') else ''}) | {m['ssim']:.2f} | {'>= ' + str(tg['ssim_min']) if 'ssim_min' in tg else 'report'} |")
                if "ssim_min" in tg and m["ssim"] < tg["ssim_min"]:
                    (run.errors.append if enforce else (lambda _m: None))(f"match {s['name']}: SSIM {m['ssim']:.2f} < {tg['ssim_min']}")
                report.append("")
                # lines (tools/canny_lines.py): Canny map of render x reference, whole image and per item
                ldir = out_dir / f"{s['name']}_lines"
                inner = {"bg_tol": spec.get("bg_tol", 40)} if spec.get("lines") == "inner" else None
                ln = canny_compare(ROOT / s["ref"], png, spec.get("items", {}), ldir, inner=inner)
                data["lines"] = ln
                data["lines_dir"] = relative(ldir)
                report.insert(len(report) - 1, f"| lines (Canny F1, whole image) | {ln['full']['f1']:.2f} | "
                              f"{'>= ' + str(tg['lines_f1_min']) if 'lines_f1_min' in tg else 'report'} |")
                if "lines_f1_min" in tg and ln["full"]["f1"] < tg["lines_f1_min"]:
                    (run.errors.append if enforce else (lambda _m: None))(f"match {s['name']}: lines F1 {ln['full']['f1']:.2f} < {tg['lines_f1_min']}")
                report += [f"Line overlay `{(ldir / 'lines_full.png').relative_to(ROOT).as_posix()}` (red = line only in "
                           "the reference: missing carving or edge; green = only in the render; yellow = both)", ""]
                # classical ControlNet-style maps (tools/control_maps.py): straight segments, parallel lines, color
                # grid, SSIM by scale
                mdir = out_dir / f"{s['name']}_maps"
                cm = control_compare(ROOT / s["ref"], png, spec.get("items", {}), mdir, de_max=tg["de_max"])
                data["maps_dir"] = relative(mdir)
                report += [f"Structure maps `{mdir.relative_to(ROOT).as_posix()}/` (segments_overlay.png: red = straight "
                           "edge only in the reference; color_grid_de.png: dE per cell with its largest axis, render - "
                           "reference):", ""] + control_report(cm, tg["de_max"])
                if spec.get("items"):
                    sheet = out_dir / f"{s['name']}_items.png"
                    im = item_metrics(ROOT / s["ref"], png, spec["items"], sheet)
                    pdir = out_dir / f"{s['name']}_pairs"
                    pairs = item_pairs(ROOT / s["ref"], png, spec["items"], pdir, inner=inner)
                    report += [f"Crop pairs for the visual-reviewer in `compare` mode (one item per call): "
                               f"`{pdir.relative_to(ROOT).as_posix()}/<item>_pair.png`", ""]
                    artifacts["pairs"][s["name"]] = {key: relative(path) for key, path in pairs.items()}
                    sil = {}
                    data.update(items=im, item_sheet=relative(sheet), silhouettes=sil)
                    if spec.get("silhouette") == "background":  # flat backdrop: silhouette IoU inside each item box
                        ra = Image.open(ROOT / s["ref"]).convert("RGB")
                        ma = figure_mask(ra, spec.get("bg_tol", 40), 0)
                        mb = figure_mask(Image.open(png).convert("RGB").resize(ra.size, Image.BICUBIC), spec.get("bg_tol", 40), 0)
                        for n, (x0, y0, x1, y1) in spec["items"].items():
                            a_, b_ = ma[y0:y1, x0:x1], mb[y0:y1, x0:x1]
                            sil[n] = (a_ & b_).sum() / max(1, (a_ | b_).sum())
                    report += [f"Items (one piece at a time, report only): photos `{sheet.relative_to(ROOT).as_posix()}`, "
                               f"lines `{(ldir / 'lines_items.png').relative_to(ROOT).as_posix()}`", "",
                               "| item | silhouette IoU | lines F1 | coverage | precision | best move (dx, dy) px -> F1 | SSIM | detail "
                               "(render / reference) |", "|---|---|---|---|---|---|---|---|"]
                    report += [f"| {n} | {('%.2f' % sil[n]) if n in sil else '-'} | {ln[n]['f1']:.2f} | {ln[n]['coverage']:.2f} | {ln[n]['precision']:.2f} | "
                               f"{ln[n]['shift']} -> {ln[n]['f1_shifted']:.2f} | {v['ssim']:.2f} | {v['detail']:.2f} |"
                               for n, v in im.items()]
                    report.append("")

    if "desktop" in renderers and rows:
        img_budget = {**IMAGE_BUDGET_L4, **cfg.get("image_budget", {})} if desktop_only else {}
        report += ["## Image (desktop)", "", "| shot | black % | clipped % | cast | midtone chroma |", "|---|---|---|---|---|"]
        k = renderers.index("desktop")
        for i, s in enumerate(shots):
            png = pngs[i * len(renderers) + k]
            if not png.exists():
                continue
            m = image_metrics(png)
            metrics.setdefault("image", {})[s["name"]] = m
            report.append(f"| {s['name']} | {m['black_pct']:.1f} | {m['clip_pct']:.1f} | {m['cast']:.1f} | {m['chroma_mid']:.1f} |")
            for key in ("black_pct", "clip_pct", "cast", "chroma_mid"):
                limit = img_budget.get(f"{key}_max")
                if limit is not None and m[key] > limit:
                    run.errors.append(f"image {s['name']}: {key} {m[key]:.1f} > level-4 budget {limit}")
        if img_budget:
            report += ["", "Level-4 budget: " + ", ".join(f"{k} {v}" for k, v in img_budget.items())]
        report.append("")

    budget = cfg.get("budget", {})
    if a.full:
        bench = cfg.get("bench", {})
        print("benchmark (desktop)", flush=True)
        report += ["## Benchmark (desktop)", "", "| args | fps | 1% low | gpu ms |", "|---|---|---|---|"]
        for extra in bench.get("args", [[]]):
            # vsync off: with the display asleep Godot is held at ~6.5 fps whatever the scene; max_fps still caps it
            out = run.godot_run(f"bench {' '.join(extra)}", ["--disable-vsync", "--resolution", bench.get("resolution", "1920x1080"), scene],
                                ["--mute", f"--bench={bench.get('seconds', 6)}", *extra, *extra_args])
            m = re.search(r"BENCH fps=([\d.]+)\s+1%lento=([\d.]+) fps.*?gpu=([\d.]+) ms", out)
            if not m:
                run.errors.append(f"bench {extra}: no BENCH line")
                continue
            fps, low, gpu = map(float, m.groups())
            metrics.setdefault("bench", []).append(dict(args=extra, fps=fps, low=low, gpu_ms=gpu))
            report.append(f"| {' '.join(extra)} | {fps:.1f} | {low:.1f} | {gpu:.1f} |")
            if fps < budget.get("fps_min", 0):
                run.errors.append(f"bench {extra}: {fps:.1f} fps < budget {budget['fps_min']}")
        if not desktop_only:
            print("triangles (web)", flush=True)
            out = run.godot_run("tris web", WEB + [scene], ["--mute", "--tris", *extra_args])
            m = re.search(r"TRIS total=(\d+)", out)
            if m:
                tris = int(m.group(1))
                metrics["web_tris"] = tris
                report += ["", f"Web triangles: {tris:,}".replace(",", ".")]
                if tris > budget.get("web_tris_max", 1 << 62):
                    run.errors.append(f"web tris {tris} > budget {budget['web_tris_max']}")
            else:
                run.errors.append("tris web: no TRIS line")
        report.append("")

    if a.export and not run.errors:
        print("export web", flush=True)
        files = [ROOT / "build/web" / ("index." + ext) for ext in ("html", "pck", "js", "wasm")]
        files[0].parent.mkdir(parents=True, exist_ok=True)
        before = {p: p.stat().st_mtime_ns for p in files if p.exists()}
        run.godot_run("export web", ["--headless", "--export-release", "Web", "build/web/index.html"], [], timeout=900)
        pck = ROOT / "build/web/index.pck"
        if any(not p.is_file() or not p.stat().st_size or before.get(p) == p.stat().st_mtime_ns for p in files):
            run.errors.append("web export missing, empty or stale")
        elif not run.errors:
            artifacts["web"] = {p.name: p.stat().st_size for p in files}
            report += [f"Web export: `build/web/` ({pck.stat().st_size / 1e6:.0f} MB pck)", ""]

    report += ["## Result", ""]
    report += [f"- {e}" for e in run.errors] or ["OK: no script/shader errors, budget met."]
    report += ["", f"Total time: {time.time() - t_start:.0f} s"]
    (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report[report.index("## Result"):]))
    print(f"\nreport: {(out_dir / 'report.md').relative_to(ROOT).as_posix()}")
    artifacts["report"] = relative(out_dir / "report.md")
    result = dict(run_id=run_id, project=a.project, scene=scene, config=relative(cfg_path), tag=a.tag,
                  renderers=renderers, level=level, commands=run.commands, artifacts=artifacts, metrics=metrics,
                  errors=run.errors, ok=not run.errors, seconds=round(time.time() - t_start, 2))
    payload = json.dumps(result, default=lambda x: x.tolist(), allow_nan=False)
    result_path.write_text(payload, encoding="utf8")
    with (ROOT / "build/validate" / a.project / "history.jsonl").open("a", encoding="utf8") as log:
        print(payload, file=log)
    print(f"result: {relative(result_path)} ({run_id})")
    return 1 if run.errors else 0


if __name__ == "__main__":
    sys.exit(main())
