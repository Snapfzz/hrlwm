"""The quote ladder."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

from hrlwm.bind.quotes import FOLD, Match, distribution, find, load_fold, normalise


class Ladder(unittest.TestCase):
    LINE = "封弟益稷爲昭國王，{{annotate|癸卯}}以羈之。"

    def test_exact_gives_offsets(self):
        m = find("益稷", self.LINE)
        self.assertEqual(m.kind, "exact")
        self.assertEqual(self.LINE[m.start:m.end], "益稷")
        self.assertEqual(m.norm_id, "")

    def test_normalised_ignores_punctuation_spaces_and_markup(self):
        # the comma and the braces and bar of the markup are dropped; the words inside the markup stay
        self.assertEqual(find("昭國王 annotate 癸卯", self.LINE).kind, "normalised")
        self.assertEqual(find("昭國王annotate癸卯以羈之", self.LINE).norm_id, "nfc+strip")
        self.assertEqual(find("昭國王癸卯", self.LINE).kind, "not_found")

    def test_variant_fold_is_a_later_rung(self):
        # the line has 爲, the quote 為
        m = find("益稷為昭國王", self.LINE)
        self.assertEqual(m.kind, "variant_folded")
        self.assertEqual(m.norm_id, "nfc+strip+variant-fold")
        self.assertEqual(find("国", "大越國").kind, "variant_folded")

    def test_not_found_and_none_given(self):
        self.assertEqual(find("陳益稷", self.LINE).kind, "not_found")
        self.assertEqual(find("", self.LINE).kind, "none_given")
        self.assertEqual(find("  ", self.LINE).kind, "none_given")
        self.assertEqual(find("，。", self.LINE).kind, "not_found")  # only punctuation: nothing to match

    def test_nfc_differences_are_normalised_away(self):
        self.assertEqual(find("Việt", "Việt Nam").kind, "exact")  # NFC applied to both sides first

    def test_a_distinct_character_is_never_folded(self):
        self.assertEqual(find("益稷為昭國王", "封弟益稷禹昭國王").kind, "not_found")

    def test_rungs_are_ordered_so_exact_wins(self):
        self.assertEqual(find("爲", self.LINE).kind, "exact")

    def test_distribution_has_every_bucket(self):
        d = distribution(["exact", "exact", "not_found"])
        self.assertEqual(d, {"exact": 2, "normalised": 0, "variant_folded": 0, "not_found": 1, "none_given": 0})
        with self.assertRaises(ValueError):
            distribution(["maybe"])

    def test_normalise_keeps_letters_and_digits(self):
        self.assertEqual(normalise("a-b, 1 2。【x】"), "ab12x")


class FoldTable(unittest.TestCase):
    def test_shipped_table_is_one_to_one_without_chains(self):
        self.assertGreaterEqual(len(FOLD), 10)
        for v, c in FOLD.items():
            self.assertEqual(len(v), 1)
            self.assertEqual(len(c), 1)
            self.assertNotIn(c, FOLD)

    def test_bad_tables_are_refused(self):
        def table(text):
            d = tempfile.mkdtemp()
            p = Path(d) / "t.tsv"
            p.write_text("variant\tcanonical\tnote\n" + text, encoding="utf-8")
            return p
        with self.assertRaises(ValueError):
            load_fold(table("ab\tc\tx\n"))
        with self.assertRaises(ValueError):
            load_fold(table("a\tb\tx\nb\tc\tx\n"))
        with self.assertRaises(ValueError):
            load_fold(table("a\tb\tx\na\tc\tx\n"))


def load_tool():
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("quote_ladder", root / "packages/tools/historical/quote-ladder.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Tool(unittest.TestCase):
    def test_collect_reads_only_the_data_list_and_tables(self):
        tool = load_tool()
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            lean = d / "Chronicles.lean"
            lean.write_text('def loiChep : List LoiChep := [\n  lc "lc.a" "src"\n    "src:f.txt:3" "quote a"\n    (.x) 1 1 .viet,\n'
                            '  lc "lc.b" "src" "src:f.txt:4" "quote b" (.x) 1 1 .viet\n]\nexample := lc "x" "s" "bg1" "not data" y\n',
                            encoding="utf-8")
            for rel, header, row in (("culture/culture-catalog.tsv", "ma\tnguon\ttrich", "vh\tf.txt:1\tq1"),
                                     ("economy/goods.tsv", "id\tnguon\ttrich", "g\t\t"),
                                     ("economy/routes.tsv", "id\tnguon\ttrich", "r\tf.txt:2\tq2"),
                                     ("economy/tax-corvee.tsv", "id\tnguon\ttrich", "t\tf.txt:2\tq3"),
                                     ("chronicles/proposal-v9.tsv", "id\tban_ghi_ma\ttrich", "p\tsrc:f.txt:3\tq4")):
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                (d / rel).write_text(header + "\n" + row + "\n", encoding="utf-8")
            got = list(tool.collect(str(d), str(lean), {}))
        ids = [(t, i) for t, i, _, _ in got]
        self.assertEqual(ids[:2], [("chronicle-claims", "lc.a"), ("chronicle-claims", "lc.b")])
        self.assertNotIn(("chronicle-claims", "x"), ids)
        self.assertEqual(len(got), 7)

    def test_resolve_accepts_a_record_id_or_a_locator(self):
        tool = load_tool()
        self.assertEqual(tool.resolve("src:f.txt:3", {"src:f.txt:3": ("src/f.txt", 3)}), ("src/f.txt", 3))
        self.assertEqual(tool.resolve("a/b.txt:12", {}), ("a/b.txt", 12))
        self.assertIsNone(tool.resolve("prose locator", {}))


if __name__ == "__main__":
    unittest.main()
