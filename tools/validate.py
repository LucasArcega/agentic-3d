"""Validate a project in one command: import, shots on desktop (Forward+) and web (Compatibility),
contact sheet, error scan, and optionally benchmark, triangle count, GI bake and web export.

Usage:
  python tools/validate.py <project> [--full] [--bake] [--export] [--only=desktop|web] [--shots=a,b]
                                     [--skip-import] [--show] [--args=--no=a,b] [--tag=NAME] [--godot=PATH]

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

Output: build/validate/<project>/ with one PNG per shot and renderer, contact.png (rows = shots,
columns = desktop | web) and report.md. Exit code 1 if anything failed (script/shader errors, budget).

validate.json:
  {
    "scene": "projetos/<project>/<scene>.tscn",
    "shot_delay": {"desktop": 6, "web": 5},
    "shots": [{"name": "overview", "args": ["--cam=yaw,pitch,dist,fx,fy,fz"]}, ...],
               optional per shot: "resolution": "1448x1086" (window size), "ref": "projetos/<p>/modelos/x.ref.png"
               (writes <shot>_<renderer>_vs_ref.png: reference | render | 50% blend, for the visual-reviewer
               "reference" mode; tools/plan_check.py prints this shot from the plan camera)
    "bench": {"args": [["--cine-t=22"], ...], "seconds": 6, "resolution": "1920x1080"},
    "budget": {"fps_min": 23.0, "web_tris_max": 700000},
    "bake_delay": 60,
    "ignore_errors": ["leaked"]
  }
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_GODOT = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/"
    "Godot_v4.7.2-stable_win64_console.exe")
ERROR_RE = re.compile(r"SCRIPT ERROR|SHADER ERROR|Parse Error|Failed to load|Cannot open|^ERROR:", re.M)
WEB = ["--rendering-method", "gl_compatibility"]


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


class Run:
    def __init__(self, godot: str, ignore: list[str], show: bool = False):
        self.godot = godot
        self.show = show
        self.ignore = ignore
        self.errors: list[str] = []
        self.lines: list[str] = []

    def godot_run(self, label: str, engine_args: list[str], user_args: list[str], timeout: int = 300) -> str:
        cmd = [self.godot, "--path", str(ROOT), *engine_args]
        if user_args:
            cmd += ["--", *user_args]
        t0 = time.time()
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                 timeout=timeout, **hidden_window(self.show)).stdout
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
                sheet.paste(Image.open(p).convert("RGB").resize((w, h)), (c * w, y + pad))
            else:
                draw.text((c * w + 8, y + pad + h // 2), "(missing)", fill=(220, 80, 80), font=font)
    sheet.save(out)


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
    a = ap.parse_args()

    cfg_path = ROOT / "projetos" / a.project / "validate.json"
    if not cfg_path.exists():
        print(f"missing {cfg_path}", file=sys.stderr)
        return 2
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    scene = cfg["scene"]
    out_dir = ROOT / "build" / "validate" / a.project / a.tag if a.tag else ROOT / "build" / "validate" / a.project
    extra_args = a.args.split()
    out_dir.mkdir(parents=True, exist_ok=True)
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
    shots = cfg.get("shots", [{"name": "default", "args": []}])
    if a.shots:
        wanted = a.shots.split(",")
        shots = [s for s in shots if s["name"] in wanted]
    renderers = ["desktop", "web"] if not a.only else [a.only]
    delay = cfg.get("shot_delay", {"desktop": 6, "web": 5})
    print(f"shots ({len(shots)} x {len(renderers)})", flush=True)

    def shot(job):
        s, r = job
        png = out_dir / f"{s['name']}_{r}.png"
        png.unlink(missing_ok=True)
        engine = ([] if r == "desktop" else WEB) + (["--resolution", s["resolution"]] if s.get("resolution") else []) + [scene]
        user = ["--mute", *s.get("args", []), *extra_args, f"--shot={png}", f"--shot-delay={delay[r]}"]
        n_err = len(run.errors)
        run.godot_run(f"{s['name']} {r}", engine, user, timeout=120)
        if not png.exists() and run.errors[n_err:] and "timeout" in run.errors[-1]:
            del run.errors[n_err:]  # one retry: a first run right after an import has hung once
            run.godot_run(f"{s['name']} {r} (retry)", engine, user, timeout=120)
        if not png.exists():
            run.errors.append(f"{s['name']} {r}: no image written")
        return png

    jobs = [(s, r) for s in shots for r in renderers]
    with ThreadPoolExecutor(max_workers=2) as pool:
        pngs = list(pool.map(shot, jobs))
    rows = [(s["name"], [pngs[i * len(renderers) + k] for k in range(len(renderers))]) for i, s in enumerate(shots)]
    if rows:
        contact_sheet(rows, renderers, out_dir / "contact.png")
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
                    report.append(f"Reference comparison: `{cmp.relative_to(ROOT).as_posix()}`")
        report.append("")

    budget = cfg.get("budget", {})
    if a.full:
        bench = cfg.get("bench", {})
        print("benchmark (desktop)", flush=True)
        report += ["## Benchmark (desktop)", "", "| args | fps | 1% low | gpu ms |", "|---|---|---|---|"]
        for extra in bench.get("args", [[]]):
            out = run.godot_run(f"bench {' '.join(extra)}", ["--resolution", bench.get("resolution", "1920x1080"), scene],
                                ["--mute", f"--bench={bench.get('seconds', 6)}", *extra, *extra_args])
            m = re.search(r"BENCH fps=([\d.]+)\s+1%lento=([\d.]+) fps.*?gpu=([\d.]+) ms", out)
            if not m:
                run.errors.append(f"bench {extra}: no BENCH line")
                continue
            fps, low, gpu = map(float, m.groups())
            report.append(f"| {' '.join(extra)} | {fps:.1f} | {low:.1f} | {gpu:.1f} |")
            if fps < budget.get("fps_min", 0):
                run.errors.append(f"bench {extra}: {fps:.1f} fps < budget {budget['fps_min']}")
        print("triangles (web)", flush=True)
        out = run.godot_run("tris web", WEB + [scene], ["--mute", "--tris", *extra_args])
        m = re.search(r"TRIS total=(\d+)", out)
        if m:
            tris = int(m.group(1))
            report += ["", f"Web triangles: {tris:,}".replace(",", ".")]
            if tris > budget.get("web_tris_max", 1 << 62):
                run.errors.append(f"web tris {tris} > budget {budget['web_tris_max']}")
        else:
            run.errors.append("tris web: no TRIS line")
        report.append("")

    if a.export:
        print("export web", flush=True)
        run.godot_run("export web", ["--headless", "--export-release", "Web", "build/web/index.html"], [], timeout=900)
        pck = ROOT / "build/web/index.pck"
        if pck.exists():
            report += [f"Web export: `build/web/` ({pck.stat().st_size / 1e6:.0f} MB pck)", ""]

    report += ["## Result", ""]
    report += [f"- {e}" for e in run.errors] or ["OK: no script/shader errors, budget met."]
    report += ["", f"Total time: {time.time() - t_start:.0f} s"]
    (out_dir / "report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report[report.index("## Result"):]))
    print(f"\nreport: {(out_dir / 'report.md').relative_to(ROOT).as_posix()}")
    return 1 if run.errors else 0


if __name__ == "__main__":
    sys.exit(main())
