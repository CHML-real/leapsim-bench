"""Regression tests for safe reuse and reporting of benchmark results."""
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.results = self.root / "results"
        shutil.copytree(ROOT / "results", self.results)
        self.config = self.root / "sweep.json"
        shutil.copyfile(ROOT / "configs/sweep.json", self.config)

    def script(self, name, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / name), *map(str, args)],
            cwd=self.root, text=True, capture_output=True,
        )

    def sweep(self, *args):
        return self.script("run_sweep.py", "--config", self.config, "--out", self.results / "sweep", *args)

    def summarize(self):
        return self.script("summarize.py", "--config", self.config, "--results", self.results)

    def change_json(self, path, update):
        data = json.loads(path.read_text(encoding="utf-8"))
        update(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_unknown_selection_leaves_matrix_untouched(self):
        path = self.results / "sweep/claims_matrix.json"
        before = path.read_bytes()
        proc = self.sweep("--only", "typo")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("unknown sweep configurations: typo", proc.stderr)
        self.assertEqual(path.read_bytes(), before)

    def test_changed_seed_count_rejects_reuse_before_running(self):
        path = self.results / "sweep/claims_matrix.json"
        before = path.read_bytes()
        self.change_json(self.config, lambda cfg: cfg.update(seeds=20))
        proc = self.sweep("--only", "baseline")
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("seeds does not match", proc.stderr)
        self.assertEqual(proc.stdout, "")
        self.assertEqual(path.read_bytes(), before)

    def test_summary_rejects_stale_world_and_preserves_previous_summary(self):
        path = self.results / "SUMMARY.md"
        before = path.read_bytes()
        self.change_json(self.config, lambda cfg: cfg["configs"][0].update(world_kw={"signal": 9}))
        proc = self.summarize()
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("world_kw does not match", proc.stderr)
        self.assertEqual(path.read_bytes(), before)

    def test_summary_rejects_changed_commit(self):
        path = self.results / "sweep/m_24.json"
        self.change_json(path, lambda data: data["config"]["commits"].update(leapsim="0" * 40))
        proc = self.summarize()
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("commits does not match", proc.stderr)

    def test_summary_rejects_matrix_disagreeing_with_source(self):
        self.change_json(self.results / "sweep/claims_matrix.json", lambda matrix: matrix.clear())
        proc = self.summarize()
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("claim matrix differs", proc.stderr)

    def test_summary_rejects_missing_sweep_result(self):
        (self.results / "sweep/m_24.json").unlink()
        proc = self.summarize()
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("m_24.json", proc.stderr)

    def test_cli_rejects_zero_seeds(self):
        for runner in ("run_seeds.py", "run_e6b_ablation.py"):
            with self.subTest(runner=runner):
                proc = self.script(runner, "--seeds", "0")
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertIn("expected a positive integer", proc.stderr)

    def test_summary_reproduces_both_c3_definitions(self):
        path = self.results / "SUMMARY.md"
        before = path.read_bytes()
        proc = self.summarize()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        actual = path.read_bytes()
        self.assertEqual(actual, before)
        self.assertIn(b"Original C3", actual)
        self.assertIn(b"amended after the initial sweep", actual)
