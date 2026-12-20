"""The diff buckets of `hrlwm rederive`, the era table, and (when the pack data and cargo are present) the real diff."""
import importlib.util
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/python"))
from hrlwm import rederive  # noqa: E402

ROW = ["toan-thu:a.txt:1", "toan-thu", "toan-thu/a.txt", "1", "1285", "1285", "tt", "loiViet", "text", "ab" * 20, "2", "tu_co", "noi_dung"]


def row(**kw):
    r = list(ROW)
    for k, v in kw.items():
        r[rederive.HEADER.index(k)] = v
    return r


class Buckets(unittest.TestCase):
    def test_each_bucket(self):
        cases = {
            "match": row(),
            "text_differs": row(van="other"),
            "sha1_differs": row(sha1="cd" * 20),
            "year_differs": row(nam_tu="1286", nam_den="1286"),
            "rust_year_missing": row(nam_tu="", nam_den=""),
            "kind_differs": row(kieu_muc="nienHieu"),
            "year_source_differs": row(nam_nguon="thua_ke"),
            "tier_differs": row(tang="khuVuc"),
            "dinh_viet_differs": row(dinh_viet="0"),
            "type_differs": row(loai="markup"),
            "other_differs": row(dong="2"),
        }
        for want, rs in cases.items():
            self.assertEqual(rederive.bucket(ROW, rs), want)
        self.assertEqual(rederive.bucket(row(nam_tu="", nam_den=""), ROW), "python_year_missing")

    def test_missing_records(self):
        a, b = row(), row(ma="toan-thu:a.txt:2")
        counts, diffs = rederive.compare({a[0]: a}, [a[0]], {b[0]: b}, [b[0]])
        self.assertEqual((counts["missing_in_rust"], counts["missing_in_python"]), (1, 1))
        self.assertEqual({d[0] for d in diffs}, {"missing_in_rust", "missing_in_python"})


class EraTable(unittest.TestCase):
    def test_table_is_the_builders_table(self):
        spec = importlib.util.spec_from_file_location("br", ROOT / "packages/tools/historical/build-records.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        lines = (ROOT / "packages/tools/historical/eras.tsv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "dynasty\tname\tstart")
        self.assertEqual([tuple(l.split("\t")) for l in lines[1:]], [(d, n, str(s)) for d, n, s in m.ERAS])


@unittest.skipUnless((ROOT / "packs/dai-viet-1516-1631/records/records.tsv").is_file() and shutil.which("cargo"),
                     "needs: the fetched pack and cargo")
class RealPack(unittest.TestCase):
    def test_rust_and_python_agree_on_every_record(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            s = rederive.run(ROOT, "dai-viet-1516-1631", out_dir=d)
        self.assertTrue(s["ok"], s["buckets"])
        self.assertEqual(s["buckets"]["match"], s["python_records"])


if __name__ == "__main__":
    unittest.main()
