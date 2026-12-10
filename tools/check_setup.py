"""Check that every dependency of the pipeline is installed, and say how to fix what is missing.

Usage:
  python tools/check_setup.py           check everything (exit code 1 if a required item is missing)
  python tools/check_setup.py --sculta  also compile a tiny Sculta model (downloads sculta-3d through npx once)

Made for a new user's agent: run it, install what it reports as MISSING with the command it prints, run it again
until it ends with "ready". Guide: docs/instalacao.md (pt-BR) / docs/en/installation.md (English).
Uses only the standard library, so it runs before numpy and Pillow are installed.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GODOT_VERSION = "4.7.2"
WINGET_GODOT = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe/"
    f"Godot_v{GODOT_VERSION}-stable_win64_console.exe")

results = []  # (status, name, detail, fix)


def report(ok, name, detail="", fix="", required=True):
    status = "OK" if ok else ("MISSING" if required else "OPTIONAL")
    results.append((status, name, detail, fix))
    return ok


def run(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, str(e)


def which(name):
    return shutil.which(name) or shutil.which(name + ".cmd") or shutil.which(name + ".exe")


def check_python():
    v = sys.version_info
    report(v >= (3, 10), "Python 3.10+", f"{v.major}.{v.minor}.{v.micro}",
           "winget install -e --id Python.Python.3.12")
    for mod, pip in (("numpy", "numpy"), ("PIL", "Pillow")):
        try:
            __import__(mod)
            report(True, f"Python package {pip}")
        except ImportError:
            report(False, f"Python package {pip}", "", f"python -m pip install {pip}")


def check_node():
    node = which("node")
    if not node:
        report(False, "Node.js 18+", "node not on PATH", "winget install -e --id OpenJS.NodeJS.LTS")
        return
    _, out = run([node, "--version"])
    try:
        major = int(out.lstrip("v").split(".")[0])
    except ValueError:
        major = 0
    report(major >= 18, "Node.js 18+", out, "winget install -e --id OpenJS.NodeJS.LTS")
    report(bool(which("npx")), "npx", "", "comes with Node.js; reinstall Node.js LTS")


def godot_path():
    env = os.environ.get("GODOT")
    if env:
        return Path(env), "GODOT env var"
    if WINGET_GODOT.exists():
        return WINGET_GODOT, "winget default path"
    for name in ("godot", "godot4", f"Godot_v{GODOT_VERSION}-stable_win64_console"):
        p = which(name)
        if p:
            return Path(p), "PATH"
    return None, ""


def check_godot():
    path, source = godot_path()
    fix = (f"winget install -e --id GodotEngine.GodotEngine --version {GODOT_VERSION}"
           if os.name == "nt" else f"install Godot {GODOT_VERSION} and set GODOT=/path/to/godot")
    if not path or not path.exists():
        report(False, f"Godot {GODOT_VERSION}", "not found (GODOT env var, winget path or PATH)", fix)
        return
    _, out = run([str(path), "--version", "--headless"], timeout=60)
    line = next((ln for ln in out.splitlines() if ln[:1].isdigit()), out[:60])
    ok = line.startswith(GODOT_VERSION)
    report(ok, f"Godot {GODOT_VERSION}", f"{line} ({source}: {path})", fix)
    if ok and source == "PATH" and os.name == "nt" and not WINGET_GODOT.exists():
        report(False, "GODOT env var", "tools/validate.py looks at the winget path; point it at this exe",
               f'setx GODOT "{path}"', required=False)


def templates_dir():
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", "")) / "Godot"
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Application Support/Godot"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "godot"
    return base / "export_templates" / f"{GODOT_VERSION}.stable"


def check_templates():
    d = templates_dir()
    ok = (d / "web_release.zip").exists() or (d / "web_nothreads_release.zip").exists()
    report(ok, "Godot Web export templates", str(d),
           "see 'Export templates' in docs/en/installation.md (download .tpz, unzip templates/ into that folder)",
           required=False)


def check_optional():
    report(bool(which("git")), "git", "", "winget install -e --id Git.Git")
    report(bool(which("ffmpeg")) or Path("C:/ffmpeg/ffmpeg.exe").exists(), "ffmpeg (video recording only)", "",
           "winget install -e --id Gyan.FFmpeg", required=False)


def check_sculta():
    npx = which("npx")
    if not npx:
        report(False, "Sculta (npx sculta-3d)", "npx missing", "install Node.js first")
        return
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "probe.sculta"
        src.write_text('box(1, 1, 1) | mat("pedra")\n', encoding="utf-8")
        code, out = run([npx, "-y", "sculta-3d", "eval", "--scene", "--out", str(Path(tmp) / "probe.glb"), str(src)],
                        timeout=300)
        ok = code == 0 and (Path(tmp) / "probe.glb").exists() and "ERR" not in out
    report(ok, "Sculta (npx sculta-3d eval)", "" if ok else out[-300:], "check network access to npmjs.org")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sculta", action="store_true", help="also compile a tiny Sculta model through npx")
    a = ap.parse_args()

    check_python()
    check_node()
    check_godot()
    check_templates()
    check_optional()
    if a.sculta:
        check_sculta()

    width = max(len(r[1]) for r in results)
    for status, name, detail, fix in results:
        print(f"[{status:8}] {name:{width}}  {detail}")
        if status != "OK" and fix:
            print(f"{'':11}{'':{width}}  fix: {fix}")
    missing = [r for r in results if r[0] == "MISSING"]
    print()
    if missing:
        print(f"{len(missing)} required item(s) missing. Install them, open a NEW terminal (PATH refresh) and rerun.")
        sys.exit(1)
    print("ready: required dependencies found. Next: python tools/validate.py draculas_castle")


if __name__ == "__main__":
    main()
