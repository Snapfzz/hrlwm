"""The Lean lint, the axiom audit, and the generated-Lean check-in-sync test."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from hrlwm import audit
from hrlwm.gen import lean as glean

ROOT = Path(__file__).resolve().parents[2]
PACK = "dai-viet-1516-1631"
ELAN = Path.home() / ".elan" / "bin"
LAKE = shutil.which("lake") or (str(ELAN / "lake") if (ELAN / "lake").exists() else None)


class Lint(unittest.TestCase):
    def rules(self, text, rel="packages/formal/core/Hrlwm/X.lean"):
        return [r for _, r, _ in audit.lint_text(rel, text)]

    def test_each_banned_construct(self):
        self.assertEqual(self.rules("theorem t : True := sorry"), ["sorry"])
        self.assertEqual(self.rules("axiom a : False"), ["axiom"])
        self.assertEqual(self.rules("@[implemented_by f] def g := 1"), ["implemented_by/extern"])
        self.assertEqual(self.rules('@[extern "c"] def g := 1'), ["implemented_by/extern"])
        self.assertEqual(self.rules("unsafe def g := 1"), ["unsafe"])
        self.assertEqual(self.rules("opaque g : Nat"), ["opaque"])
        self.assertEqual(self.rules("set_option maxRecDepth 9000 in\ndef a := 1"),
                         ["set_option without `-- budget:`"])

    def test_comments_and_budgeted_options_are_fine(self):
        self.assertEqual(self.rules("-- sorry, an axiom, unsafe\n/- sorry /- nested sorry -/ axiom x -/\ndef a := 1"), [])
        self.assertEqual(self.rules("-- budget: the table has 400 rows\nset_option maxRecDepth 9000 in\ndef a := 1"), [])

    def test_native_decide_rules(self):
        proved = "@[proved] theorem a : True := trivial\n"
        self.assertEqual(self.rules(proved + "example : 1 = 1 := by native_decide"),
                         ["native_decide without `-- exec-check` in a file with proved theorems"])
        self.assertEqual(self.rules(proved + "-- exec-check\nexample : 1 = 1 := by native_decide"), [])
        self.assertEqual(self.rules("example : 1 = 1 := by native_decide"), [])  # not a proved file
        self.assertEqual(self.rules("-- exec-check\nexample : 1 = 1 := by native_decide",
                                    "packages/formal/packs/p/DaiViet/Gen/X.lean"), ["native_decide in generated code"])

    def test_allow_list_is_one_file(self):
        self.assertEqual(self.rules("unsafe def main := 1", "packages/formal/core/Audit.lean"), [])

    def test_the_tree_is_clean(self):
        self.assertEqual(audit.lint(ROOT), [])


class Parse(unittest.TestCase):
    def test_parse_audit_output(self):
        rows, summary = audit.parse_audit("A.b\tok\tpropext, Quot.sound\nC.d\tBAD\tLean.ofReduceBool\naudit: 2 proved theorems, 1 bad\n")
        self.assertEqual(summary, (2, 1))
        self.assertEqual(rows[1], ("C.d", "BAD", ["Lean.ofReduceBool"]))


@unittest.skipUnless(LAKE and (ROOT / "packages/formal/core/.lake/build/bin/audit").exists(), "needs: lake and the audit exe (lake build audit)")
class Axioms(unittest.TestCase):
    def env(self):
        env = dict(os.environ)
        env["PATH"] = f"{ELAN}{os.pathsep}{env['PATH']}"
        return env

    def test_core_has_proved_theorems_with_only_the_allowed_axioms(self):
        rows, summary, rc = audit.axioms(ROOT, "packages/formal/core", ["Hrlwm"])
        self.assertEqual(rc, 0)
        self.assertGreaterEqual(summary[0], 10)
        for name, status, axs in rows:
            self.assertTrue(set(axs) <= audit.ALLOWED_AXIOMS, name)

    def test_a_proved_theorem_that_uses_native_decide_is_bad(self):
        core = ROOT / "packages/formal/core"
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "Probe.lean"
            src.write_text("import Hrlwm.Proved\n@[proved] theorem probe : 2 + 2 = 4 := by native_decide\n", encoding="utf-8")
            p = subprocess.run([LAKE, "env", "lean", "-R", d, "-o", str(Path(d) / "Probe.olean"), str(src)], cwd=core,
                               env=self.env(), capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            env = self.env()
            q = subprocess.run([LAKE, "env", str(core / ".lake/build/bin/audit"), "Probe"], cwd=core,
                               env={**env, "LEAN_PATH": d + os.pathsep + subprocess.run(
                                   [LAKE, "env", "printenv", "LEAN_PATH"], cwd=core, env=env, capture_output=True,
                                   text=True).stdout.strip()}, capture_output=True, text=True)
            self.assertEqual(q.returncode, 1, q.stdout + q.stderr)
            self.assertIn("probe\tBAD\t", q.stdout)
            self.assertIn("native_decide", q.stdout)


@unittest.skipUnless((ROOT / "build" / PACK / "fids-claims.tsv").is_file(), "needs: the built pack (run build-records.py)")
class GeneratedSync(unittest.TestCase):
    """The generated Lean is committed; it must be what the generator makes from the current data."""

    def test_committed_tree_matches_a_fresh_generation(self):
        files = glean.generate(ROOT, PACK)
        self.assertEqual(glean.diff_tree(files, ROOT / "packages/formal" / "packs" / PACK), [])

    def test_headers_record_the_inputs_and_the_files_are_deterministic(self):
        a, b = glean.generate(ROOT, PACK), glean.generate(ROOT, PACK)
        self.assertEqual(a, b)
        for rel, text in a.items():
            self.assertTrue(text.startswith("-- GENERATED by `hrlwm gen lean`"), rel)
            self.assertIn("-- input records.tsv: ", text)
            self.assertNotIn("\r", text)

    def test_the_aggregator_imports_the_world_and_every_citation_shard(self):
        agg = glean.generate(ROOT, PACK)["DaiViet/Gen.lean"]
        self.assertIn("import DaiViet.Gen.World", agg)
        self.assertIn("import DaiViet.Gen.Cites.C00", agg)


if __name__ == "__main__":
    unittest.main()
