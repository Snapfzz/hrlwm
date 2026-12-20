"""Manifest and reproduce, on a small fake repository whose tools write deterministic files."""
import json
import tempfile
import unittest
from pathlib import Path

from hrlwm.pack import manifest as mf

PACK = "p"
TOOL = '''import os, sys
a = sys.argv[1:]
def opt(k, d):
    return a[a.index(k) + 1] if k in a else d
repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
{body}
'''
RAW = '''out = opt("--out", os.path.join(repo, "packs", "p", "records"))
bd = opt("--build-dir", os.path.join(repo, "build", "p"))
os.makedirs(out, exist_ok=True); os.makedirs(bd, exist_ok=True)
src = open(os.path.join(repo, "packs", "p", "sources", "a.txt"), encoding="utf-8").read()
for n, text in (("records.tsv", src.upper()), ("name-occurrences.tsv", "n"), ("warnings.tsv", "w")):
    open(os.path.join(out, n), "w", encoding="utf-8").write(text + SALT)
for n in ("gaps-raw.tsv", "fids-records.tsv", "raw-summary.json"):
    open(os.path.join(bd, n), "w").write(n)
'''
QUOTES = '''bd = opt("--build-dir", os.path.join(repo, "build", "p"))
os.makedirs(bd, exist_ok=True)
rec = open(os.path.join(repo, "packs", "p", "records", "records.tsv"), encoding="utf-8").read()
for n in ("quote-ladder.tsv", "gaps-quotes.tsv", "fids-claims.tsv", "quote-summary.json"):
    open(os.path.join(bd, n), "w").write(n + rec)
sys.exit(1)
'''


def make_repo(root, salt=""):
    root = Path(root)

    def w(rel, text):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    w("packages/tools/historical/build-records.py", TOOL.format(body="SALT = %r\n" % salt + RAW))
    w("packages/tools/historical/quote-ladder.py", TOOL.format(body=QUOTES))
    for d in mf.SDK_DIRS:
        w(f"packages/python/hrlwm/{d}/mod.py", "x = 1\n")
    for f in mf.SDK_FILES:
        w(f"packages/python/hrlwm/{f}", "x = 1\n")
    w("packages/formal/core/lean-toolchain", "leanprover/lean4:v0\n")
    w(f"packs/{PACK}/pack.lock.json", json.dumps({"version": "1.0.0", "content_sha256": "ab" * 32}))
    w(f"packs/{PACK}/sources/a.txt", "hello\n")
    for specs in mf.stage_specs(PACK).values():
        for rel in specs["inputs"]:
            if not rel.endswith("records.tsv"):
                w(rel, "input\n")
    return root


class Manifest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = make_repo(tmp.name)
        import subprocess, sys
        self.run_tool = lambda stage: subprocess.run(mf.command(self.repo, PACK, stage), cwd=self.repo).returncode
        self.assertEqual(self.run_tool("raw"), 0)
        self.assertEqual(self.run_tool("quotes"), 1)

    def write(self):
        return mf.write_manifest(self.repo, PACK, exit_codes={"quotes": 1})[0]

    def test_manifest_is_deterministic_and_has_no_paths_or_times(self):
        a = self.write()
        b = self.write()
        self.assertEqual(a, b)
        text = json.dumps(a)
        self.assertNotIn(str(self.repo), text)
        self.assertEqual(len(a["run_id"]), 12)
        self.assertEqual(set(a["stages"]), {"raw", "quotes"})
        self.assertEqual(a["stages"]["quotes"]["exit_code"], 1)
        self.assertEqual(a["pack"]["version"], "1.0.0")

    def test_reproduce_passes_when_nothing_changed_and_leaves_the_tree_alone(self):
        self.write()
        before = (self.repo / f"packs/{PACK}/records/records.tsv").read_bytes()
        ok, problems = mf.reproduce(self.repo, PACK, log=lambda *_: None)
        self.assertEqual((ok, problems), (True, []))
        self.assertEqual((self.repo / f"packs/{PACK}/records/records.tsv").read_bytes(), before)

    def test_reproduce_refuses_when_an_input_changed(self):
        self.write()
        (self.repo / f"packs/{PACK}/sources/a.txt").write_text("changed\n", encoding="utf-8")
        ok, problems = mf.reproduce(self.repo, PACK, log=lambda *_: None)
        self.assertFalse(ok)
        self.assertTrue(any("sources" in p and "changed" in p for p in problems))

    def test_reproduce_fails_when_the_tool_is_not_deterministic(self):
        # the tool's output depends on something outside the hashed inputs
        (self.repo / "packages/tools/historical/build-records.py").write_text(
            TOOL.format(body="import time\nSALT = str(time.time())\n" + RAW), encoding="utf-8")
        self.run_tool("raw")
        self.assertEqual(self.run_tool("quotes"), 1)
        self.write()
        ok, problems = mf.reproduce(self.repo, PACK, log=lambda *_: None)
        self.assertFalse(ok)
        self.assertTrue(any("records.tsv" in p and "DIFFERENT" in p for p in problems))

    def test_verify_outputs_detects_a_hand_edited_file(self):
        m = self.write()
        self.assertEqual(mf.verify_outputs(self.repo, PACK, m), [])
        (self.repo / f"packs/{PACK}/records/warnings.tsv").write_text("edited", encoding="utf-8")
        self.assertEqual(len(mf.verify_outputs(self.repo, PACK, m)), 1)

    def test_a_changed_tool_changes_the_run_id(self):
        a = self.write()["run_id"]
        (self.repo / "packages/python/hrlwm/bind/mod.py").write_text("x = 2\n", encoding="utf-8")
        self.assertNotEqual(self.write()["run_id"], a)

    def test_exit_code_difference_is_reported(self):
        m = self.write()
        m["stages"]["quotes"]["exit_code"] = 0
        p = mf.manifest_path(self.repo, PACK)
        p.write_text(json.dumps(m), encoding="utf-8")
        ok, problems = mf.reproduce(self.repo, PACK, log=lambda *_: None)
        self.assertFalse(ok)
        self.assertTrue(any("exit code" in x for x in problems))

    def test_missing_manifest_is_an_error_not_a_pass(self):
        with self.assertRaises(FileNotFoundError):
            mf.load_manifest(self.repo, PACK)


if __name__ == "__main__":
    unittest.main()
