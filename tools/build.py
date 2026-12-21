"""Incremental project assets. Trusted manifests contain argv arrays, never shell strings."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]


def path(name):
    value = (ROOT / name).resolve()
    if not value.is_relative_to(ROOT):
        raise ValueError(f"outside workspace: {name}")
    return value


def digest(p):
    if not p.is_file():
        return None
    with p.open("rb") as f:
        sha = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(chunk)
        return sha.hexdigest()


def graph(nodes, targets, allow_external=False):
    order, owners = [], {}
    for name, node in nodes.items():
        for field in ("inputs", "outputs", "commands"):
            if not isinstance(node.get(field), list) or not node[field]:
                raise ValueError(f"{name}: missing {field}")
        if node.get("stdout") and (node["stdout"] not in node["outputs"] or len(node["commands"]) != 1):
            raise ValueError(f"{name}: stdout requires a single command and declared output")
        for cmd in node["commands"]:
            if not isinstance(cmd, list) or not cmd or not all(isinstance(x, str) for x in cmd):
                raise ValueError(f"{name}: expected an argv list")
            if cmd[0].startswith("blender") or cmd[0] == "python":
                for arg in cmd[1:]:
                    if arg.endswith(".py") and arg not in node["inputs"]:
                        raise ValueError(f"{name}: undeclared generator {arg}")
        for out in node["outputs"]:
            key = path(out)
            if key.is_dir() or key == ROOT or key.relative_to(ROOT).parts[0].startswith("."):
                raise ValueError(f"invalid output {out}")
            if key in owners:
                raise ValueError(f"duplicate output {out}")
            owners[key] = name

    def visit(name, stack):
        if name in order:
            return
        if name in stack or name not in nodes:
            raise ValueError(f"cycle or missing dependency: {stack + [name]}")
        node = nodes[name]
        deps = list(node.get("depends_on", []))
        for value in node["inputs"]:
            owner = owners.get(path(value))
            if owner:
                deps.append(owner)
            elif not path(value).is_file() and not (allow_external and value.startswith("assets/external/")):
                raise ValueError(f"{name}: missing input {value}")
        for dep in dict.fromkeys(deps):
            visit(dep, stack + [name])
        order.append(name)

    if not targets:
        raise ValueError("empty target list")
    for name in targets:
        visit(name, [])
    return order


def executable(tool):
    if tool == "python":
        return sys.executable
    if tool == "blender45":
        return os.getenv("BLENDER_45", "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe")
    if tool == "blender53":
        return os.getenv("BLENDER_53", str(Path.home() / "Apps/blender-5.3.1-windows-x64/blender.exe"))
    if tool == "godot":
        from validate import DEFAULT_GODOT
        return os.getenv("GODOT", str(DEFAULT_GODOT))
    return shutil.which(tool) or tool


def commands(node):
    for tool, *args in node["commands"]:
        if tool == "blender53" and not json.loads(path(args[-1]).read_text(encoding="utf8"))["strokes"]:
            continue
        yield [executable(tool), *args]


def run(cmd, log, stdout=None):
    start = time.monotonic()
    entry = dict(command=cmd)
    log.append(entry)
    print(subprocess.list2cmdline(cmd), flush=True)
    try:
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, timeout=1800)
        entry["exit"] = proc.returncode
        data = (proc.stdout + b"\n" + proc.stderr).decode("utf8", "replace")
        if (proc.returncode or re.search(r"(?m)^(ERR\b|ERROR:|SCRIPT ERROR|SHADER ERROR)|non-manifold", data)
                or ("tools/blender_brush.py" in cmd and "BRUSH wrote" not in data)):
            raise RuntimeError(data[-2000:])
        if stdout:
            path(stdout).write_bytes(proc.stdout)
        else:
            print(data[-400:])
    finally:
        entry["seconds"] = round(time.monotonic() - start, 3)


def signature(node, deps):
    sources = {k: digest(path(k)) for k in node["inputs"]}
    args = list(commands(node))
    tools = {cmd[0]: Path(cmd[0]).stat().st_mtime_ns if Path(cmd[0]).is_file() else None for cmd in args}
    return dict(inputs=sources, outputs={k: digest(path(k)) for k in node["outputs"]},
                commands=args, tools=tools, deps=deps, stdout=node.get("stdout"))


def produce(node, log):
    outputs = [path(k) for k in node["outputs"]]
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as temp:
        backups = {}
        absent = [out for out in outputs if not out.exists()]
        try:
            for i, out in enumerate(outputs):
                out.parent.mkdir(exist_ok=True, parents=True)
                if out.exists():
                    saved = Path(temp) / str(i)
                    out.replace(saved)
                    backups[out] = saved
            for cmd in commands(node):
                run(cmd, log, node.get("stdout"))
            for out in outputs:
                if not out.is_file() or not out.stat().st_size:
                    raise RuntimeError(f"missing or empty output {out}")
        except BaseException:
            for out in absent:
                out.unlink(missing_ok=True)
            for out, saved in backups.items():
                saved.replace(out)
            raise


def build(a):
    folder = path("projetos/" + a.project)
    manifest = json.loads((folder / "build.json").read_text(encoding="utf8"))
    nodes = manifest["targets"]
    targets = a.target or manifest["default"]
    order = graph(nodes, targets)
    configs = {nodes[n].get("config", "validate.json") for n in targets}
    if a.validate and manifest.get("godot"):
        for config in configs:
            spec = json.loads((folder / config).read_text(encoding="utf8"))
            if a.shots:
                names = {s["name"] for s in spec.get("shots", [{"name": "default"}])}
                missing = set(a.shots.split(",")) - names
                if missing:
                    raise ValueError(f"{config}: unknown shots {sorted(missing)}")
    cache = ROOT / "build" / "assets" / a.project
    state = cache / "state.json"
    saved = json.loads(state.read_text(encoding="utf8")) if state.exists() else {}
    dirty, log = [], []
    if not a.dry_run:
        cache.mkdir(parents=True, exist_ok=True)
        (cache.parent / ".gdignore").touch()
    try:
        for name in order:
            node = nodes[name]
            deps = node.get("depends_on", [])
            sig = signature(node, {d: saved.get(d, {}).get("outputs") for d in deps})
            changed = (a.full or sig != saved.get(name) or not all(sig["outputs"].values())
                       or any(d in deps or set(nodes[d]["outputs"]).intersection(node["inputs"]) for d in dirty))
            print("BUILD" if changed else "cached", name)
            if not changed:
                continue
            dirty.append(name)
            if a.dry_run:
                for cmd in sig["commands"]:
                    print(" ", subprocess.list2cmdline(cmd))
                continue
            if any("tools/blender_brush.py" in cmd for cmd in sig["commands"]) and not a.allow_brush_window:
                raise ValueError("active brush strokes require --allow-brush-window (interactive Blender 5.3)")
            produce(node, log)
            saved[name] = signature(node, sig["deps"])
            pending = state.with_suffix(".tmp")
            pending.write_text(json.dumps(saved, indent=2), encoding="utf8")
            pending.replace(state)
        if a.validate and manifest.get("godot"):
            if not a.dry_run:
                for _ in range(2):
                    run([executable("godot"), "--headless", "--path", ".", "--import"], log)
            else:
                print("Godot --headless --import x2")
            for config in sorted(configs):
                cmd = [sys.executable, "tools/validate.py", a.project, "--skip-import"]
                if config != "validate.json":
                    cmd.append("--config=" + config)
                if manifest.get("bake") and not a.clay:
                    cmd.append("--bake")
                if a.full:
                    cmd.append("--full")
                if a.shots:
                    cmd.append("--shots=" + a.shots)
                if a.clay:
                    cmd.extend(["--args=--clay", "--tag=clay"])
                if a.dry_run:
                    print(subprocess.list2cmdline(cmd))
                else:
                    run(cmd, log)
    finally:
        if not a.dry_run:
            with (cache / "history.jsonl").open("a", encoding="utf8") as f:
                print(json.dumps(dict(time=time.time(), targets=targets, dirty=dirty, log=log,
                                      ok=sys.exc_info()[0] is None)), file=f)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project")
    p.add_argument("--target", action="append")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--changed", action="store_true", help="default, include missing and altered outputs")
    mode.add_argument("--full", action="store_true", help="force all selected dependencies")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--validate", action="store_true", help="also import twice and validate affected scenes")
    p.add_argument("--shots", help="comma-separated validation views")
    p.add_argument("--clay", action="store_true", help="with --validate, defer GI and tag clay")
    p.add_argument("--allow-brush-window", action="store_true")
    args = p.parse_args()
    if (args.shots or args.clay) and not args.validate:
        p.error("--shots and --clay require --validate")
    if not re.fullmatch(r"[\w-]+", args.project):
        p.error("invalid project")
    try:
        build(args)
    except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
