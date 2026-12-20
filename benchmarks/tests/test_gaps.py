"""Gap rows: the SDK table and the record builder's per-line accounting (no pack data needed)."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

from hrlwm.bind.gaps import Gap, assign_ids, check_gaps, counts_by_reason, make_gap, read_gaps, sorted_gaps, write_gaps
from hrlwm.pack.hashing import finding_id, text_sha256, tree_digest
from hrlwm.schema import REASONS, validate_row, gap_as_label_row

ROOT = Path(__file__).resolve().parents[2]


def load_builder():
    spec = importlib.util.spec_from_file_location("build_records", ROOT / "packages/tools/historical/build-records.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Hashing(unittest.TestCase):
    def test_text_hash_is_nfc_stable(self):
        self.assertEqual(text_sha256("é"), text_sha256("é"))

    def test_finding_id_depends_on_content_not_position(self):
        a = finding_id("gap", "s:f:1", text_sha256("x"), "", "blank_line")
        b = finding_id("gap", "s:f:1", text_sha256("x"), "", "blank_line")
        c = finding_id("gap", "s:f:1", text_sha256("y"), "", "blank_line")
        self.assertEqual(a, b)
        self.assertNotEqual(a[0], c[0])
        self.assertEqual(len(a[0]), 12)
        self.assertEqual(len(a[1]), 64)
        self.assertEqual(a[1][:12], a[0])
        with self.assertRaises(ValueError):
            finding_id("gap", "a|b", "x")

    def test_tree_digest_is_order_and_content_sensitive(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.txt").write_text("1")
            (Path(d) / "b.txt").write_text("2")
            d1, n = tree_digest(d)
            (Path(d) / "b.txt").write_text("3")
            self.assertEqual(n, 2)
            self.assertNotEqual(d1, tree_digest(d)[0])


class GapTable(unittest.TestCase):
    def test_round_trip_sorted_and_deterministic(self):
        gaps = [make_gap("dup_by_sha1", "b:f:9", "f:9", "t\tab", "first=b:f:1"),
                make_gap("blank_line", "b:f:3", "f:3", ""),
                make_gap("blank_line", "b:f:2", "f:2", "")]
        with tempfile.TemporaryDirectory() as d:
            p1, p2 = Path(d) / "1.tsv", Path(d) / "2.tsv"
            write_gaps(p1, gaps)
            write_gaps(p2, list(reversed(gaps)))
            self.assertEqual(p1.read_bytes(), p2.read_bytes())
            self.assertEqual(read_gaps(p1), assign_ids(gaps))
        self.assertEqual(counts_by_reason(gaps), {"blank_line": 2, "dup_by_sha1": 1})
        self.assertEqual(check_gaps(gaps), [])

    def test_stage_comes_from_the_reason_and_only_gap_codes_are_allowed(self):
        self.assertEqual(make_gap("quote_not_found", "q", "", "x").stage, "quote")
        with self.assertRaises(KeyError):
            make_gap("nope", "s")
        with self.assertRaises(ValueError):
            make_gap("rejected_by_theorem", "s")

    def test_identical_rows_get_numbered_ids_not_an_error(self):
        g = make_gap("blank_line", "b:f:2", "f:2", "")
        with tempfile.TemporaryDirectory() as d:
            write_gaps(Path(d) / "x.tsv", [g, g])
            rows = read_gaps(Path(d) / "x.tsv")
        self.assertEqual(len({r.gap_id for r in rows}), 2)

    def test_check_gaps_finds_a_mismatched_stage(self):
        g = make_gap("blank_line", "b:f:2", "f:2", "")
        bad = Gap(g.gap_id, "quote", g.subject_id, g.source_ref, g.text_sha256, g.reason_code, "", g.anchor_sha256)
        self.assertEqual(len(check_gaps([bad])), 1)

    def test_every_gap_code_makes_a_valid_label_row(self):
        for code, r in REASONS.items():
            if r.stage in ("raw", "quote"):
                self.assertEqual(validate_row(gap_as_label_row({"stage": r.stage, "reason_code": code})), [], code)


class BuilderAccounting(unittest.TestCase):
    """process_text and process_tsv account for every line: lines = records + blank lines (+ table headers)."""

    @classmethod
    def setUpClass(cls):
        cls.b = load_builder()

    def test_blank_lines_and_undated_source(self):
        stats = self.b.Stats()
        recs = self.b.process_text("eebo", "a.txt", "first\n\n   \nlast\n", stats)
        self.assertEqual(len(recs), 2)
        self.assertEqual(stats.lines_total, 4)
        self.assertEqual(stats.blank_lines, 2)
        self.assertEqual(stats.lines_total, len(recs) + stats.blank_lines)
        gaps = [g for g in stats.gaps if g.reason_code == "blank_line"]
        self.assertEqual([g.subject_id for g in gaps], ["eebo:a.txt:2", "eebo:a.txt:3"])
        self.assertEqual([g.source_ref for g in gaps], ["eebo/a.txt:2", "eebo/a.txt:3"])

    def test_table_header_is_counted_not_dropped(self):
        stats = self.b.Stats()
        text = "nam_duong_lich\tnguyen_van\n1500\ta\n\n1501\tb\n"
        recs = self.b.process_tsv("sillok", "t.tsv", text, stats)
        self.assertEqual(len(recs), 2)
        self.assertEqual((stats.lines_total, stats.table_headers, stats.blank_lines), (4, 1, 1))
        self.assertEqual(stats.lines_total, len(recs) + stats.blank_lines + stats.table_headers)

    def test_impossible_ganzhi_is_a_gap_row(self):
        stats = self.b.Stats()
        # 庚未: stem 庚 (even index 6 is odd parity) and branch 未 differ in parity, so the pair does not exist.
        self.b.process_text("toan-thu", "x.txt", "庚未七年\n正文\n", stats)
        codes = {g.reason_code for g in stats.gaps}
        self.assertIn("ganzhi_invalid", codes)


if __name__ == "__main__":
    unittest.main()
