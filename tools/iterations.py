"""Archive editable parameters, dependencies and visual evidence. Restore only tracked files."""
import argparse
import datetime as dt
import json
import math
from pathlib import Path
import shutil
import tempfile

from PIL import Image
from build import ROOT, path, digest


def source(name):
    f = path(name)
    if f.relative_to(ROOT).parts[0] not in ("projetos", "shared", "assets", "tools"):
        raise ValueError(f"expected project source: {name}")
    return f


def record(folder, files):
    entries = {}
    for arg in files:
        src = source(arg)
        name = src.relative_to(ROOT).as_posix()
        dst = folder / "sources" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        entries[name] = digest(dst)
    data = dict(created=dt.datetime.now().astimezone().isoformat(), files=entries)
    (folder / "parameters.json").write_text(json.dumps(data, indent=2), encoding="utf8")
    return entries


def save(base, files, preview, metrics, key, mode):
    value = metrics
    for field in key.split("."):
        value = value[field]
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError("expected a finite numeric score")
    best = base / "best.json"
    prev = json.loads(best.read_text()) if best.exists() else None
    if prev and (prev["key"], prev["mode"]) != (key, mode):
        raise ValueError("use a separate series for each metric and stage")
    n = max([int(p.name[10:]) for p in base.glob("iteration_*")] + [0]) + 1
    folder = base / f"iteration_{n:03}"
    base.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        work = Path(tmp) / "record"
        entries = record(work, files)
        if prev and sorted(entries) != prev["files"]:
            raise ValueError("source set changed, start a new series")
        with Image.open(preview) as img:
            img.save(work / "preview.png")
        (work / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding="utf8")
        work.rename(folder)
    if not prev or (value > prev["score"] if mode == "max" else value < prev["score"]):
        pending = best.with_suffix(".tmp")
        pending.write_text(json.dumps(dict(iteration=folder.name, key=key, mode=mode, score=value,
                                           files=sorted(entries)), indent=2))
        pending.replace(best)
    return folder


def restore(folder, apply):
    entries = json.loads((folder / "parameters.json").read_text(encoding="utf8"))["files"]
    changes = {}
    for name, expected in entries.items():
        dst = source(name)
        src = (folder / "sources" / name).resolve()
        if not src.is_relative_to(folder.resolve() / "sources") or digest(src) != expected:
            raise ValueError(f"corrupt archive: {name}")
        if digest(dst) != expected:
            changes[name] = src
    print("restore" if apply else "dry run", list(changes))
    if not apply or not changes:
        return
    backup = ROOT / "build/recovery" / dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup.mkdir(parents=True)
    (backup.parent / ".gdignore").touch()
    record(backup, [k for k in changes if source(k).exists()])
    print("previous files:", backup)
    for name, src in changes.items():
        dest = source(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        if digest(dest) != entries[name]:
            raise IOError(f"failed restore: {name}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["save", "restore", "snapshot", "restore-snapshot"])
    p.add_argument("series")
    p.add_argument("--files", nargs="+")
    p.add_argument("--metrics", type=Path)
    p.add_argument("--key")
    p.add_argument("--mode", choices=["max", "min"], default="max")
    p.add_argument("--preview", type=Path)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    if not a.series.replace("-", "_").isidentifier():
        p.error("expected a simple series name")
    base = ROOT / "build/iterations" / a.series
    if a.action == "save":
        base.parent.mkdir(parents=True, exist_ok=True)
        (base.parent / ".gdignore").touch()
    snapshot = ROOT / "shared/presets" / a.series
    if a.action == "restore":
        choice = json.loads((base / "best.json").read_text())["iteration"]
        if not choice.startswith("iteration_") or not choice[10:].isdigit():
            p.error("invalid iteration")
        restore(base / choice, a.apply)
    elif a.action == "restore-snapshot":
        restore(snapshot, a.apply)
    elif not a.files or not a.preview:
        p.error("specify --files and --preview")
    elif a.action == "snapshot":
        snapshot.mkdir(parents=True)
        (snapshot / ".gdignore").touch()
        record(snapshot, a.files)
        with Image.open(a.preview) as img:
            img.thumbnail((1280, 720))
            img.save(snapshot / "preview.png")
        (snapshot / "LEIAME.md").write_text(
            f"# {a.series}\n\n{dt.date.today()} · parameters.json · preview.png\n\n"
            f"python tools/iterations.py restore-snapshot {a.series} [--apply]\n", encoding="utf8")
    elif a.metrics and a.key:
        print(save(base, a.files, a.preview, json.loads(a.metrics.read_text(encoding="utf8")), a.key, a.mode))
    else:
        p.error("specify --metrics and --key")


if __name__ == "__main__":
    main()
