import argparse
import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anatomy
import build
import check_skills
import iterations
import plan_check
import session_report
import validate


class Sandbox(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.tmp = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        for mod in (build, validate, iterations, session_report):
            stack.enter_context(patch.object(mod, "ROOT", self.tmp))
        self.project = self.tmp / "projetos/test"
        self.project.mkdir(parents=True)
        self.img = self.tmp / "preview.png"
        Image.new("RGB", (160, 90), "#808080").save(self.img)
        self.output = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.redirect_stderr(io.StringIO()))

    def test_build_dependency_cache_and_rollback(self):
        f = self.project / "a"
        f.write_text("first")
        nodes = {}
        for src, dst in ("ab", "bc"):
            inputs, outputs = ["projetos/test/" + v for v in (src, dst)]
            nodes[dst] = dict(inputs=[inputs], outputs=[outputs], commands=[
                ["python", "-c", f"import shutil; shutil.copyfile('{inputs}', '{outputs}')"]])
        config = self.project / "build.json"

        def run(dry=False):
            config.write_text(json.dumps(dict(targets=nodes, default=["c"])))
            build.build(argparse.Namespace(project="test", target=None, dry_run=dry, full=False, validate=False))

        run(True)
        self.assertFalse((self.tmp / "build").exists())
        run()
        last = self.project / "c"
        self.assertEqual(last.read_text(), "first")
        run()
        self.assertIn("cached c", self.output.getvalue())
        f.write_text("next")
        run()
        self.assertEqual(last.read_text(), "next")
        last.write_text("stale")
        run()
        self.assertEqual(last.read_text(), "next")
        nodes["c"]["commands"] = [["python", "-c", "raise SystemExit(7)"]]
        with self.assertRaises(RuntimeError):
            run()
        self.assertEqual(last.read_text(), "next")
        self.assertFalse(json.loads((self.tmp / "build/assets/test/history.jsonl").read_text().splitlines()[-1])["ok"])
        nodes["b"]["depends_on"] = ["c"]
        with self.assertRaises(ValueError):
            run()

    def test_routes_and_legacy(self):
        p = ROOT / "projetos/divine_triad/modelos/horus_statue.plano.json"
        plan = json.loads(p.read_text(encoding="utf8"))
        plan_check.model_plans(self.project / p.name, plan)
        self.assertIn("blender_figure", (self.project / "horus_statue_body.plano.md").read_text(encoding="utf8"))
        self.assertTrue((self.project / "horus_statue.model.plano.md").exists())
        plan["production"]["horus_statue_body"]["depends_on"] = ["horus_statue"]
        with self.assertRaises(ValueError):
            plan_check.production(plan)
        del plan["production"]
        self.assertEqual(plan_check.production(plan)["horus_statue"]["backend"], "sculta")

    def test_best_and_integrity(self):
        source = self.project / "parameters"
        base = self.tmp / "archive"
        for v in (0.4, 0.2, 0.3):
            source.write_text(str(v))
            iterations.save(base, ["projetos/test/parameters"], self.img, {"loss": v}, "loss", "min")
        best = base / json.loads((base / "best.json").read_text())["iteration"]
        iterations.restore(best, False)
        self.assertEqual(source.read_text(), "0.3")
        iterations.restore(best, True)
        self.assertEqual(source.read_text(), "0.2")
        (best / "sources/projetos/test/parameters").write_text("corrupt")
        with self.assertRaises(ValueError):
            iterations.restore(best, True)
        self.assertEqual(source.read_text(), "0.2")

    def test_profiles_and_shots(self):
        for project, target, expected in [
            ("divine_triad", "isis_colossus", ["isis_body", "_isis_colossus", "isis_colossus"]),
            ("divine_triad", "osiris_bust", ["osiris_body", "osiris_head", "osiris_bust"]),
            ("draculas_castle", "trail", ["terrain", "trail"]),
        ]:
            with patch.object(build, "ROOT", ROOT):
                cfg = json.loads((ROOT / "projetos" / project / "build.json").read_text())
                order = build.graph(cfg["targets"], [target], allow_external=True)
                self.assertEqual([x for x in order if x in expected], expected)
        with patch.object(build, "ROOT", ROOT), patch.object(sys, "argv", [
                "build", "divine_triad", "--target", "isis_colossus", "--dry-run",
                "--validate", "--clay", "--shots=reference,isis"]):
            build.main()
        self.assertIn("--shots=reference,isis", self.output.getvalue())
        self.assertNotIn("--bake", self.output.getvalue())
        self.assertNotIn("--export", self.output.getvalue())

    def test_brush_activation(self):
        spec = self.project / "brush.json"
        node = {"commands": [["blender53", "--python", "tools/blender_brush.py", "--", str(spec)]]}
        spec.write_text('{"strokes":[]}')
        self.assertEqual(list(build.commands(node)), [])
        spec.write_text('{"strokes":[{}]}')
        self.assertEqual(len(list(build.commands(node))), 1)

    def test_contact_sheet_preserves_aspect(self):
        vertical = self.tmp / "vertical.png"
        Image.new("RGB", (10, 60), "white").save(vertical)
        validate.contact_sheet([("front", [vertical])], ["desktop"], self.img)
        with Image.open(self.img) as img:
            self.assertEqual(img.getpixel((320, 100)), (255, 255, 255))
            self.assertNotEqual(img.getpixel((25, 100)), (255, 255, 255))

    def test_snapshot(self):
        source = self.project / "a"
        source.write_text("original")
        with patch.object(sys, "argv", ["iterations", "snapshot", "test", "--files", "projetos/test/a",
                                        "--preview", str(self.img)]):
            iterations.main()
            with self.assertRaises(FileExistsError):
                iterations.main()
        source.write_text("after")
        with patch.object(sys, "argv", ["iterations", "restore-snapshot", "test", "--apply"]):
            iterations.main()
        self.assertEqual(source.read_text(), "original")

    def test_anatomy(self):
        spec = {"references": {"front": str(self.img)}, "landmarks": {"front": {
            "reference": {"l": [0, 0.5], "r": [1, 0.5]}, "render": {"l": [0.1, 0.5], "r": [0.9, 0.5]},
            "segments": {"jaw": ["l", "r"]}}}}
        for view in anatomy.VIEWS:
            Image.new("RGBA", (80, 80), (128, 128, 0, 255)).save(self.tmp / (view + ".png"))
        anatomy.sheet(self.tmp, spec, 80)
        report = json.loads((self.tmp / "review.json").read_text())
        self.assertAlmostEqual(report["landmarks"]["front"]["ratios"]["jaw"], .8)
        self.assertIsNone(report["views"]["back"]["reference"])
        with Image.open(self.tmp / "review.png") as im:
            self.assertGreater(im.getpixel((120, 60))[0], 160)
        spec["references"].clear()
        with self.assertRaises(ValueError):
            anatomy.measure(spec)

    def invoke(self, cfg, *args, export=False, render=None):
        filename = "validate.custom.json"
        (self.project / filename).write_text(json.dumps(cfg))
        web = self.tmp / "build/web"

        def engine(run, label, engine_args, user_args, timeout=0):
            for flag in user_args:
                if flag.startswith("--shot="):
                    shutil.copyfile(render or self.img, flag.split("=", 1)[1])
            if export and label == "export web":
                for ext in ("wasm", "pck", "html", "js"):
                    (web / ("index." + ext)).write_bytes(b"mock")
            return ""

        with patch.object(sys, "argv", ["validate", "test", "--config=" + filename, *args]), \
                patch.object(validate.Run, "godot_run", engine):
            return validate.main()

    def test_export_and_profile(self):
        cfg = {"scene": "a.tscn"}
        project = self.tmp / "project.godot"
        project.write_text('run/main_scene="res://wrong.tscn"\n')
        with self.assertRaises(SystemExit):
            self.invoke(cfg, "--export")
        project.write_text('run/main_scene="res://a.tscn"\n')
        self.assertEqual(self.invoke(cfg, "--export", export=True), 0)
        result = self.tmp / "build/validate/test/validate.custom/result.json"
        first = json.loads(result.read_text())
        self.assertEqual(len(first["artifacts"]["web"]), 4)
        self.assertEqual(first["renderers"], ["desktop", "web"])
        self.assertEqual(self.invoke(cfg, "--export"), 1)
        last = json.loads(result.read_text())
        self.assertNotIn("web", last["artifacts"])
        self.assertNotEqual(first["run_id"], last["run_id"])
        cfg["realism_level"] = 4
        for arg in ("--export", "--only=web", "--shots=unknown"):
            with self.assertRaises(SystemExit):
                self.invoke(cfg, arg)
        self.assertFalse(result.exists())
        self.assertEqual(self.invoke(cfg), 0)
        self.assertEqual(json.loads(result.read_text())["renderers"], ["desktop"])
        session_report.report("test", 1)
        self.assertIn("Metrics", self.output.getvalue())

    def test_real_reference_pair_in_tagged_folder(self):
        base = ROOT / "projetos/divine_triad"
        cfg = json.loads((base / "validate.horus_statue.json").read_text())
        shot = cfg["shots"][0]
        for key in ("match", "ref"):
            src = ROOT / shot[key]
            shutil.copyfile(src, self.tmp / src.name)
            shot[key] = src.name
        self.invoke(cfg, "--shots=front", "--tag=clay", "--args=--clay", render=self.tmp / shot["ref"])
        out = self.tmp / "build/validate/test/validate.custom/clay"
        data = json.loads((out / "result.json").read_text())
        crop = self.tmp / data["artifacts"]["pairs"]["front"]["crown"]
        self.assertTrue(crop.is_file() and crop.is_relative_to(out))
        self.assertAlmostEqual(data["metrics"]["match"]["front"]["iou"]["statue"], 1)
        self.assertIn("f1", data["metrics"]["match"]["front"]["lines"]["crown"])

    def test_audit_detects_drift(self):
        file = self.project / "SKILL.md"
        file.write_text("---\nname: test\ndescription: test: invalid\n---\nBody")
        with self.assertRaises(check_skills.yaml.YAMLError):
            check_skills.inspect(file)
        self.assertTrue(list(check_skills.links(file, "tools/not_installed.py")))
        self.assertTrue(list(check_skills.conflicts("item-match", "old path")))
        self.assertFalse(list(check_skills.conflicts("item-match", "use artifacts.pairs")))

    def test_agent_adapters(self):
        text = check_skills.agent_adapter("x", {"description": "a: b", "tools": "Read, Bash"})
        meta = check_skills.yaml.safe_load(text.split("---\n")[1])
        self.assertEqual(meta["description"], "a: b")
        self.assertEqual(set(meta["permission"]), {"edit", "webfetch", "websearch", "task"})
        self.assertRaises(ValueError, check_skills.guide_text, "no markers")
        done = check_skills.guide_text("a<!-- rules:begin --><!-- rules:end -->b")
        self.assertEqual(done, check_skills.guide_text(done))


if __name__ == "__main__":
    unittest.main()
