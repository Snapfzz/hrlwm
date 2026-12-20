"""The shared vectors in benchmarks/conformance/ agree with the Python reference implementations."""
import csv
import hashlib
import unicodedata
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/python"))
from hrlwm import ids  # noqa: E402
from hrlwm.bind import quotes  # noqa: E402


def rows(name):
    with open(ROOT / "benchmarks/conformance" / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def cps(s):
    return "".join(chr(int(h, 16)) for h in s.split())


class Conformance(unittest.TestCase):
    def test_sha1_vectors(self):
        vectors = rows("sha1.tsv")
        self.assertGreaterEqual(len(vectors), 10)
        for v in vectors:
            self.assertEqual(hashlib.sha1(bytes.fromhex(v["input_hex"])).hexdigest(), v["sha1"], v["name"])
            self.assertIn(v["expect"], ("same", "differs"))

    def test_nfc_vectors(self):
        vectors = rows("nfc.tsv")
        self.assertGreaterEqual(len(vectors), 10)
        for v in vectors:
            self.assertEqual(unicodedata.normalize("NFC", cps(v["input_cp"])), cps(v["expected_cp"]), v["name"])
            self.assertIn(v["expect"], ("same", "differs"))

    def test_sha256_vectors(self):
        vectors = rows("sha256.tsv")
        self.assertGreaterEqual(len(vectors), 10)
        for v in vectors:
            self.assertEqual(hashlib.sha256(bytes.fromhex(v["input_hex"])).hexdigest(), v["sha256"], v["name"])

    def test_norm_vectors(self):
        vectors = rows("norm.tsv")
        self.assertGreaterEqual(len(vectors), 15)
        for v in vectors:
            self.assertEqual(quotes.normalise(cps(v["input_cp"])), cps(v["expected_cp"]), v["name"])

    def test_span_vectors(self):
        vectors = rows("span.tsv")
        self.assertGreaterEqual(len(vectors), 12)
        self.assertEqual({v["kind"] for v in vectors}, {"exact", "normalised", "variant_folded", "not_found", "none_given"})
        for v in vectors:
            m = quotes.find(cps(v["quote_cp"]), cps(v["line_cp"]))
            self.assertEqual(m.kind, v["kind"], v["name"])
            if m.kind == "exact":
                self.assertEqual((str(m.start), str(m.end)), (v["start"], v["end"]), v["name"])

    def test_fid_vectors(self):
        vectors = rows("fid.tsv")
        self.assertGreaterEqual(len(vectors), 6)
        for v in vectors:
            text = cps(v["text_cp"])
            self.assertEqual(ids.anchor(text), v["anchor_sha256"], v["name"])
            f12, full, _ = ids.fid(v["kind"], v["subject"], text, v["target"], v["reason"])
            self.assertEqual((f12, full), (v["fid"], v["sha256"]), v["name"])

    def test_vectors_are_what_the_generator_writes(self):
        import importlib.util
        import tempfile
        spec = importlib.util.spec_from_file_location("mk", ROOT / "packages/tools" / "make-conformance.py")
        mk = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mk)
        real = mk.OUT
        with tempfile.TemporaryDirectory() as d:
            mk.OUT = Path(d)
            mk.main()
            for n in ("sha256.tsv", "norm.tsv", "span.tsv", "fid.tsv"):
                self.assertEqual((Path(d) / n).read_bytes(), (real / n).read_bytes(), n)

    def test_one_documented_divergence_exists(self):
        self.assertTrue(any(v["expect"] == "differs" for v in rows("nfc.tsv")))


if __name__ == "__main__":
    unittest.main()
