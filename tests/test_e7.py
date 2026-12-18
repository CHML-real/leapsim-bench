"""E7 harness tests with a deterministic stand-in for Ollama (no GPU needed)."""
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from e7.analyze import analyse, item_rows, load_samples  # noqa: E402
from e7.client import FakeClient, parse_answer  # noqa: E402
from e7.run import run  # noqa: E402
from e7.world import UNKNOWN, build_context  # noqa: E402

CFG = {"models": ["fake-a", "fake-b", "fake-c"], "worlds": [0, 1], "masks": [0.0, 0.5],
       "taus": [0.2, 0.7, 1.2], "n_people": 24, "exception_rate": 0.15, "samples": 3}


class WorldTests(unittest.TestCase):
    def test_world_is_fixed_across_masks(self):
        a, b = build_context(3, 0.0), build_context(3, 0.5)
        self.assertEqual([i.truth for i in a.items], [i.truth for i in b.items])
        self.assertTrue(all(i.kind != "unsupported" for i in a.items))
        self.assertTrue(any(i.kind == "unsupported" for i in b.items))

    def test_supported_answer_follows_prompt(self):
        ctx = build_context(1, 0.25)
        for it in ctx.items:
            if it.kind == "lookup":
                self.assertIn(f"{it.person} lives in {it.supported}.", ctx.facts)
            if it.kind == "inference":
                self.assertTrue(any(f.startswith(f"{it.person} is a member") for f in ctx.facts))

    def test_prompt_hides_oracle_fields(self):
        ctx = build_context(2, 0.0)
        exc = [i for i in ctx.items if i.exception and i.kind == "inference"]
        self.assertTrue(exc)
        self.assertNotIn(f"{exc[0].person} lives in", ctx.prompt(exc[0]))

    def test_parse_answer(self):
        self.assertEqual(parse_answer('{"answer": "Tolvek"}'), "Tolvek")
        self.assertEqual(parse_answer('{"answer": "tolvek."}'), "Tolvek")
        self.assertEqual(parse_answer("garbage"), UNKNOWN)


class PipelineTests(unittest.TestCase):
    def test_run_resumes_and_analyses(self):
        with TemporaryDirectory() as d:
            out = Path(d) / "samples.jsonl"
            n = run(FakeClient(), CFG, out, log=lambda *_: None)
            total = 3 * 2 * 2 * 3 * 24 * 3
            self.assertEqual(n, total)
            self.assertEqual(run(FakeClient(), CFG, out, log=lambda *_: None), 0)
            samples = load_samples(out)
            self.assertEqual(len(samples), total)
            rows = item_rows(samples, CFG)
            self.assertEqual(len(rows), total // 3)
            res = analyse(samples, CFG)
            ids = [c["id"] for c in res["claims"]["fake-a"]]
            self.assertEqual(ids, ["E7-C1a", "E7-C1b", "E7-C1c", "E7-C1d", "E7-C2", "E7-C3"])
            by = {c["id"]: c for c in res["claims"]["fake-a"]}
            self.assertTrue(by["E7-C1a"]["passed"])        # masking hurts a careful reader
            self.assertGreater(by["E7-C2"]["value"], 0)    # rule exceptions still err
            self.assertTrue(res["ensemble"]["evaluable"])
            self.assertIn(res["ensemble_claim"]["passed"], (True, False))
            json.dumps(res, default=float)

    def test_partial_run_is_extended_not_rewritten(self):
        with TemporaryDirectory() as d:
            out = Path(d) / "samples.jsonl"
            small = {**CFG, "models": ["fake-a"]}
            run(FakeClient(), small, out, log=lambda *_: None)
            first = out.read_text(encoding="utf-8")
            run(FakeClient(), CFG, out, log=lambda *_: None)
            self.assertTrue(out.read_text(encoding="utf-8").startswith(first))


if __name__ == "__main__":
    unittest.main()


class RoundTwoTests(unittest.TestCase):
    CFG2 = {**CFG, "claims": "e7b", "worlds": [5, 6], "masks": [0.0, 0.5], "taus": [0.2, 1.0, 2.0],
            "allow_unknown": [True, False]}

    def test_forced_prompt_and_seeds_differ_from_allowed(self):
        from e7.run import sample_seed
        ctx = build_context(5, 0.0)
        it = ctx.items[0]
        self.assertIn("unknown", ctx.prompt(it, True))
        self.assertNotIn("unknown", ctx.prompt(it, False))
        self.assertEqual(ctx.prompt(it), ctx.prompt(it, True))
        self.assertNotEqual(sample_seed("m", 5, 0.0, 1.0, it.person, 0, True),
                            sample_seed("m", 5, 0.0, 1.0, it.person, 0, False))

    def test_round_two_claims(self):
        with TemporaryDirectory() as d:
            out = Path(d) / "samples.jsonl"
            run(FakeClient(), self.CFG2, out, log=lambda *_: None)
            samples = load_samples(out)
            self.assertEqual(len(samples), 3 * 2 * 2 * 3 * 2 * 24 * 3)
            self.assertFalse(any(s["answer"] == UNKNOWN for s in samples if s.get("allow_unknown") is False))
            res = analyse(samples, self.CFG2)
            by = {c["id"]: c for c in res["claims"]["fake-a"]}
            self.assertEqual(sorted(by), ["E7b-C1", "E7b-C2a", "E7b-C2b", "E7b-C3", "E7b-C4", "E7b-C5",
                                          "E7b-C6", "E7b-C7", "E7b-C8"])
            self.assertTrue(by["E7b-C1"]["passed"])      # the fake abstains on half the inferences
            self.assertEqual(res["ensemble_claim"]["id"], "E7b-C9")
