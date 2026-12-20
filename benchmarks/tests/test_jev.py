"""Reading layer tests: synthetic recorded fixtures only, no network, no key."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/python"))
from hrlwm.jev import config as jconfig, run as jrun  # noqa: E402
from hrlwm.jev.client import CacheMiss, Client, CostCapExceeded, body_key  # noqa: E402
from hrlwm.jev.vote import vote  # noqa: E402

FIX = ROOT / "benchmarks" / "fixtures" / "jev"
WORLD = ROOT / "packages/examples" / "book-world"
CFG = FIX / "config.json"


class Cfg:
    agree_min = 2
    noul_true_min = 0.5

    def p_for(self, q):
        return 0.3


def ch(c, p=0.9):
    return {"q": {"choice": c, "probabilities": {c: p}}}


class VoteTests(unittest.TestCase):
    def test_two_of_three_kept(self):
        r = vote("q", "choice", [ch("a"), ch("a"), ch("b")], Cfg())
        self.assertEqual((r.value, r.agree, r.n, r.reason), ("a", 2, 3, ""))
        self.assertEqual(r.fraction, "2/3")

    def test_three_way_split_is_low_agreement(self):
        r = vote("q", "choice", [ch("a"), ch("b"), ch("c")], Cfg())
        self.assertEqual((r.value, r.reason), (None, "jev_low_agreement"))

    def test_low_probability(self):
        r = vote("q", "choice", [ch("a", 0.1)] * 3, Cfg())
        self.assertEqual(r.reason, "jev_low_probability")

    def test_all_failed(self):
        self.assertEqual(vote("q", "choice", [None] * 3, Cfg()).reason, "jev_request_failed")

    def test_one_failed_two_agree(self):
        self.assertEqual(vote("q", "choice", [None, ch("a"), ch("a")], Cfg()).value, "a")


class ConfigTests(unittest.TestCase):
    def write(self, d, **kw):
        base = json.loads(CFG.read_text())
        base.update(kw)
        p = Path(d) / "c.json"
        p.write_text(json.dumps(base))
        return p

    def test_fixture_loads(self):
        self.assertEqual(jconfig.load_config(CFG).readings, 3)

    def test_placeholder_model_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(Exception):
                jconfig.load_config(self.write(d, model="PIN-THE-MODEL-VERSION-HERE"))

    def test_example_is_refused_until_pinned(self):
        with self.assertRaises(Exception):
            jconfig.load_config(ROOT / "packages/python/hrlwm/jev/config.example.json")

    def test_agree_min_over_readings_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(Exception):
                jconfig.load_config(self.write(d, agree_min=4))


class ReplayTests(unittest.TestCase):
    def test_replay_offline_is_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            a = jrun.run(WORLD, "ch02", CFG, FIX / "cache", Path(d) / "a", pilot=True)
            b = jrun.run(WORLD, "ch02", CFG, FIX / "cache", Path(d) / "b", pilot=True)
            self.assertEqual(a["live_requests"], 0)
            self.assertEqual(a, b)
            self.assertEqual((Path(d) / "a/claims.tsv").read_bytes(), (Path(d) / "b/claims.tsv").read_bytes())
            self.assertGreater(a["claims"], 0)
            rows = (Path(d) / "a/claims.tsv").read_text().splitlines()[1:]
            self.assertTrue(all(r.split("\t")[8] == "3/3" for r in rows))

    def test_cache_miss_is_an_error_not_a_call(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(CacheMiss):
                jrun.run(WORLD, "ch02", CFG, Path(d) / "empty", Path(d) / "o", pilot=True)

    def test_changed_model_pin_changes_every_key(self):
        a = {"model": "x", "state": "s"}
        self.assertNotEqual(body_key(a), body_key({**a, "model": "y"}))
        self.assertEqual(body_key({"b": 1, "a": 2}), body_key({"a": 2, "b": 1}))

    def test_plan_counts(self):
        p = jrun.plan(WORLD, "ch02", CFG, cache=FIX / "cache", pilot=True)
        self.assertEqual((p["requests"], p["missing_from_cache"]), (21, 0))


class LiveTests(unittest.TestCase):
    """The live path with a fake transport: key handling, retry, cap."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg = jconfig.load_config(CFG)
        self.calls = []

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("HRLWM_FIXTURE_KEY", None)

    def transport(self, status_seq):
        seq = list(status_seq)

        def t(url, data, headers):
            self.calls.append((url, headers))
            s = seq.pop(0) if len(seq) > 1 else seq[0]
            return s, json.dumps({"answers": {}}) if s == 200 else "err", None
        return t

    def test_key_from_env_never_in_cache_or_log(self):
        os.environ["HRLWM_FIXTURE_KEY"] = "SECRET-VALUE-XYZ"
        c = Client(self.tmp.name, self.cfg, live=True, transport=self.transport([200]), sleep=lambda s: None)
        c.ask({"model": "m", "n": 1})
        self.assertEqual(self.calls[0][1]["Authorization"], "Bearer SECRET-VALUE-XYZ")
        for p in Path(self.tmp.name).rglob("*"):
            if p.is_file():
                self.assertNotIn("SECRET-VALUE-XYZ", p.read_text())

    def test_key_from_file(self):
        kf = Path(self.tmp.name) / "key"
        kf.write_text("FILE-KEY\n")
        cfg = jconfig.load_config(CFG)
        cfg.key_env, cfg.key_file = "", str(kf)
        c = Client(Path(self.tmp.name) / "c", cfg, live=True, transport=self.transport([200]), sleep=lambda s: None)
        c.ask({"x": 1})
        self.assertEqual(self.calls[0][1]["Authorization"], "Bearer FILE-KEY")

    def test_no_key_is_an_error(self):
        c = Client(self.tmp.name, self.cfg, live=True, transport=self.transport([200]), sleep=lambda s: None)
        with self.assertRaises(RuntimeError):
            c.ask({"x": 1})

    def test_retry_then_success_and_cache_hit(self):
        os.environ["HRLWM_FIXTURE_KEY"] = "k"
        c = Client(self.tmp.name, self.cfg, live=True, transport=self.transport([429, 503, 200]), sleep=lambda s: None)
        c.ask({"x": 1})
        c.ask({"x": 1})
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(c.hits, 1)

    def test_cost_cap(self):
        os.environ["HRLWM_FIXTURE_KEY"] = "k"
        self.cfg.cost_cap_usd = 0.0000001
        c = Client(self.tmp.name, self.cfg, live=True, transport=self.transport([200]), sleep=lambda s: None)
        with self.assertRaises(CostCapExceeded):
            c.ask({"x": "y" * 400})
        self.assertEqual(self.calls, [])

    def test_failed_requests_become_gap_rows(self):
        os.environ["HRLWM_FIXTURE_KEY"] = "k"
        d = Path(self.tmp.name)
        c = Client(d / "c", self.cfg, live=True, transport=self.transport([500]), sleep=lambda s: None)
        s = jrun.run(WORLD, "ch02", CFG, d / "c", d / "o", pilot=True, client=c)
        self.assertEqual(s["claims"], 0)
        self.assertIn("jev_request_failed", s["gaps_by_reason"])


class UncitedTests(unittest.TestCase):
    def test_examples_have_none(self):
        for c in ("ch01", "ch02", "ch03"):
            self.assertEqual(jrun.uncited_only(WORLD, c), [])

    def test_uncited_mention_is_a_gap(self):
        with tempfile.TemporaryDirectory() as d:
            w = Path(d) / "w"
            shutil.copytree(WORLD, w, ignore=shutil.ignore_patterns("lean"))
            p = w / "chapters/ch02.md"
            p.write_text(p.read_text() + " Lan went down to the mill.\n")
            gaps = jrun.uncited_only(w, "ch02")
            self.assertTrue(gaps and gaps[0].reason_code == "uncited_fact")


if __name__ == "__main__":
    unittest.main()
