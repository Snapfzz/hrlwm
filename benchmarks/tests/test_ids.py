"""Content-anchored ids: location-free, stable under whitespace and markup, collision-checked."""
import csv
import unittest
from pathlib import Path

from hrlwm import ids
from hrlwm.bind.gaps import make_gap, assign_ids

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "dai-viet-1516-1631"


class Fid(unittest.TestCase):
    def test_shape_and_canonical_string(self):
        short, full, canon = ids.fid("record", "toan-thu", "封弟益稷為昭國王")
        self.assertEqual(len(short), 12)
        self.assertEqual(full[:12], short)
        self.assertTrue(canon.startswith("fid1/n1|record|toan-thu|"))
        self.assertEqual(canon.count("|"), 5)

    def test_location_is_not_an_input(self):
        # the same words in the same source: one id, whatever line they sit on
        a = ids.fid("record", "toan-thu", "封弟益稷為昭國王")[0]
        b = ids.fid("record", "toan-thu", "封弟益稷為昭國王")[0]
        self.assertEqual(a, b)
        # the subject is the source, so another source gives another id
        self.assertNotEqual(a, ids.fid("record", "cuong-muc", "封弟益稷為昭國王")[0])
        self.assertEqual(ids.source_of("toan-thu:本紀卷之五.txt:428"), "toan-thu")

    def test_stable_under_whitespace_markup_and_unicode_form(self):
        base = ids.fid("claim", "t", "Trần Ích Tắc phong vương")[0]
        for variant in ("Trần  Ích Tắc\tphong vương ", "{{Trần Ích Tắc}} phong vương", "Trần".replace("Trần", "Trần") + " Ích Tắc phong vương"):
            self.assertEqual(ids.fid("claim", "t", variant)[0], base, variant)
        # one changed word changes the id
        self.assertNotEqual(ids.fid("claim", "t", "Trần Ích Tắc phong hầu")[0], base)

    def test_each_field_matters(self):
        base = ids.fid("finding", "s", "x", "tgt", "quote_not_found")[0]
        self.assertNotEqual(base, ids.fid("claim", "s", "x", "tgt", "quote_not_found")[0])
        self.assertNotEqual(base, ids.fid("finding", "s", "x", "other", "quote_not_found")[0])
        self.assertNotEqual(base, ids.fid("finding", "s", "x", "tgt", "year_not_found")[0])

    def test_norm_version_is_part_of_the_id(self):
        self.assertNotEqual(ids.fid("record", "s", "x", norm="n1")[0], ids.fid("record", "s", "x", norm="n2")[0])

    def test_separator_and_kind_are_refused(self):
        with self.assertRaises(ValueError):
            ids.fid("record", "a|b", "x")
        with self.assertRaises(ValueError):
            ids.fid("nothing", "a", "x")


class Allocation(unittest.TestCase):
    def test_identical_text_is_numbered_in_order(self):
        a = ids.Allocator()
        first = a.add("record", "s", "same line")[0]
        second = a.add("record", "s", "same line")[0]
        third = a.add("record", "s", "same line")[0]
        self.assertEqual(len({first, second, third}), 3)
        self.assertEqual(first, ids.fid("record", "s", "same line")[0])
        self.assertEqual(second, ids.fid("record", "s", "same line", "#2")[0])
        # a new allocator in the same order gives the same ids
        b = ids.Allocator()
        self.assertEqual([b.add("record", "s", "same line")[0] for _ in range(3)], [first, second, third])

    def test_prefix_collision_is_an_error(self):
        # force two canonical strings onto one 12-digit id by patching the hash used for the id
        a = ids.Allocator()
        real = ids.sha256_bytes
        ids.sha256_bytes = lambda data: "ab" * 32
        try:
            a.add("record", "s", "one")
            with self.assertRaises(ids.Collision):
                a.add("record", "s", "two")
        finally:
            ids.sha256_bytes = real

    def test_many_distinct_records_do_not_collide(self):
        a = ids.Allocator()
        for i in range(50000):
            a.add("record", "src%d" % (i % 7), "line number %d of a synthetic source" % i)
        self.assertEqual(len(a), 50000)

    def test_gap_ids_are_content_anchored_and_numbered(self):
        g1 = make_gap("blank_line", "s:f:2", "f:2", "")
        g2 = make_gap("blank_line", "s:f:9", "f:9", "")
        out = assign_ids([g1, g2])
        self.assertEqual(len({g.gap_id for g in out}), 2)  # two blanks in one source: numbered
        moved = assign_ids([make_gap("year_not_found", "s:f:5", "f:5", "alpha beta"),
                            ])
        shifted = assign_ids([make_gap("year_not_found", "s:g:77", "g:77", "alpha  beta")])
        self.assertEqual(moved[0].gap_id, shifted[0].gap_id)  # other file, other line, spacing: same id


@unittest.skipUnless((BUILD / "fids-records.tsv").is_file(), "needs: the built pack (run build-records.py)")
class RealPack(unittest.TestCase):
    def test_record_ids_are_unique_and_cover_every_record(self):
        with open(BUILD / "fids-records.tsv", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
        self.assertGreater(len(rows), 70000)
        self.assertEqual(len({r["fid"] for r in rows}), len(rows))
        self.assertEqual(len({r["ma"] for r in rows}), len(rows))

    def test_claim_ids_are_unique(self):
        with open(BUILD / "fids-claims.tsv", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
        self.assertGreater(len(rows), 300)
        self.assertEqual(len({r["fid"] for r in rows}), len(rows))


if __name__ == "__main__":
    unittest.main()
