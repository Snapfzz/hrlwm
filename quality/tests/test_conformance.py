"""The shared vectors in conformance/ agree with the Python reference implementations."""
import csv
import hashlib
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rows(name):
    with open(ROOT / "conformance" / name, encoding="utf-8", newline="") as f:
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

    def test_one_documented_divergence_exists(self):
        self.assertTrue(any(v["expect"] == "differs" for v in rows("nfc.tsv")))


if __name__ == "__main__":
    unittest.main()
