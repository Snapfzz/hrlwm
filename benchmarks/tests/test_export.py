"""Exports: deterministic TSV and SQLite, and the schema document in step with the table definitions."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from hrlwm.export import tables as T

ROOT = Path(__file__).resolve().parents[2]


def sample():
    rec = {"ma": "s:f.txt:2", "fid": "a" * 12, "nguon": "s", "tep": "s/f.txt", "dong": "2", "nam_tu": "1500",
           "nam_den": "", "kieu_muc": "tt", "tang": "loiViet", "van": "line\twith tab\nand newline é", "sha1": "b" * 40,
           "dinh_viet": "1", "nam_nguon": "tu_co", "loai": "noi_dung"}
    rec2 = dict(rec, ma="s:f.txt:1", dong="1", fid="c" * 12)
    def fill(cols):
        return {c[0]: ("1" if c[2] == "int" else "x") for c in cols}
    gap, quote, prov = fill(T.GAP_COLUMNS), fill(T.QUOTE_COLUMNS), fill(T.PROVISION_COLUMNS)
    prov.update(valid_from="3", valid_to="", known_from="3")
    return {"records": [rec, rec2], "gaps": [gap], "quotes": [quote], "provisions": [prov]}


class Exports(unittest.TestCase):
    def test_tsv_is_sorted_clean_and_repeatable(self):
        with tempfile.TemporaryDirectory() as d:
            p1, p2 = Path(d) / "a.tsv", Path(d) / "b.tsv"
            data = sample()
            T.write_tsv(p1, "records", data["records"])
            T.write_tsv(p2, "records", list(reversed(data["records"])))
            self.assertEqual(p1.read_bytes(), p2.read_bytes())
            lines = p1.read_text(encoding="utf-8").split("\n")
            self.assertEqual(lines[0].split("\t")[:3], ["id", "fid", "src_id"])
            self.assertTrue(lines[1].startswith("s:f.txt:1\t"))  # sorted by key
            self.assertEqual(len(lines), 4)  # header, two rows, trailing newline
            self.assertNotIn("\r", p1.read_text(encoding="utf-8"))
            self.assertIn("line with tab and newline é", lines[2])

    def test_sqlite_is_byte_identical_across_runs_and_typed(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.sqlite", Path(d) / "b.sqlite"
            T.write_sqlite(a, sample())
            T.write_sqlite(b, sample())
            self.assertEqual(a.read_bytes(), b.read_bytes())
            con = sqlite3.connect(str(a))
            self.assertEqual(con.execute("select src_line, year_from, year_to from records order by id").fetchall(),
                             [(1, 1500, None), (2, 1500, None)])
            self.assertEqual(con.execute("select valid_from, valid_to from provisions").fetchall(), [(3, None)])
            self.assertEqual(con.execute("pragma user_version").fetchone()[0], T.SCHEMA_VERSION)
            con.close()

    def test_committed_schema_documents_are_current(self):
        for fname, text in T.schema_files().items():
            self.assertEqual((ROOT / "governances/docs" / fname).read_text(encoding="utf-8"), text,
                             f"docs/{fname} is stale: run `hrlwm export schema`")

    def test_every_table_has_a_key_among_its_columns_and_known_types(self):
        for name, spec in T.TABLES.items():
            dst = [c[1] for c in spec["columns"]]
            self.assertTrue(set(spec["key"]) <= set(dst), name)
            self.assertTrue(all(c[2] in T.TYPES for c in spec["columns"]), name)


if __name__ == "__main__":
    unittest.main()
