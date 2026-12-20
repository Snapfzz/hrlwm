"""Blind second labelling: packets, merge states, agreement, gold promotion, and the sample file."""
import json
import tempfile
import unittest
from pathlib import Path

from hrlwm import review
from hrlwm.cli import main

ROOT = Path(__file__).resolve().parents[2]
ITEMS = [{"id": f"i{n}", "payload": {"text": f"case {n}"}, "hidden": {"expected": "catch"}} for n in range(1, 6)]


def rev(item, by, role, label):
    return {"id": item["id"], "by": by, "role": role, "label": label, "packet_sha256": review.packet_sha(item)}


class Packets(unittest.TestCase):
    def test_packet_hides_hidden_fields_and_hash_ignores_them(self):
        p = review.packet(ITEMS)[0]
        self.assertNotIn("hidden", p)
        self.assertNotIn("expected", json.dumps(p))
        changed = dict(ITEMS[0], hidden={"expected": "clean"})
        self.assertEqual(review.packet_sha(changed), p["packet_sha256"])
        self.assertNotEqual(review.packet_sha(dict(ITEMS[0], payload={"text": "other"})), p["packet_sha256"])


class Merge(unittest.TestCase):
    def states(self, reviews):
        return {m["id"]: m for m in review.merge(ITEMS, reviews)}

    def test_ladder(self):
        a, b, c, d, e = ITEMS
        m = self.states([rev(b, "a", "first", "catch"),
                         rev(c, "a", "first", "catch"), rev(c, "b", "second", "catch"),
                         rev(d, "a", "first", "catch"), rev(d, "b", "second", "clean"),
                         rev(e, "a", "first", "catch"), rev(e, "b", "second", "clean"), rev(e, "x", "arbiter", "clean")])
        self.assertEqual(m["i1"]["label_state"], "unreviewed")
        self.assertEqual(m["i2"]["label_state"], "single")
        self.assertEqual((m["i3"]["label_state"], m["i3"]["label"]), ("double_blind", "catch"))
        self.assertEqual((m["i4"]["label_state"], m["i4"]["needs_adjudication"]), ("single", True))
        self.assertEqual((m["i5"]["label_state"], m["i5"]["label"]), ("adjudicated", "clean"))

    def test_review_on_another_packet_is_not_counted(self):
        bad = dict(rev(ITEMS[0], "a", "first", "catch"), packet_sha256="0" * 64)
        m = self.states([bad])["i1"]
        self.assertEqual(m["label_state"], "unreviewed")
        self.assertIn("not the blind packet", m["problems"][0])

    def test_same_labeller_cannot_be_first_and_second(self):
        m = self.states([rev(ITEMS[0], "a", "first", "catch"), rev(ITEMS[0], "a", "second", "catch")])["i1"]
        self.assertTrue(m["problems"])

    def test_gold_needs_adjudication_and_a_human(self):
        it = ITEMS[0]
        adj = self.states([rev(it, "agent-a", "first", "catch"), rev(it, "agent-b", "second", "clean"),
                           rev(it, "agent-c", "arbiter", "catch")])["i1"]
        self.assertIsNone(review.promote(adj))  # no human among the reviewers
        hum = self.states([rev(it, "agent-a", "first", "catch"), rev(it, "agent-b", "second", "clean"),
                           rev(it, "human-x", "arbiter", "catch")])["i1"]
        self.assertEqual(review.promote(hum)["label_state"], "gold")
        row, problems = review.label_row(review.promote(hum))
        self.assertEqual(problems, [])

    def test_label_rows_follow_the_schema(self):
        it = ITEMS[0]
        m = self.states([rev(it, "agent-a", "first", "catch"), rev(it, "agent-b", "second", "catch")])["i1"]
        row, problems = review.label_row(m)
        self.assertEqual((row["label_state"], row["agree"], problems), ("double_blind", "2/2", []))


class Stats(unittest.TestCase):
    def test_kappa(self):
        pairs = [("a", "a")] * 40 + [("b", "b")] * 40 + [("a", "b")] * 10 + [("b", "a")] * 10
        s = review.agreement(pairs)
        self.assertEqual(s["n"], 100)
        self.assertAlmostEqual(s["agreement"], 0.8)
        self.assertAlmostEqual(s["kappa"], 0.6)
        self.assertEqual(review.agreement([])["kappa"], None)

    def test_score_against_gold(self):
        gold = [{"id": "1", "label": "catch"}, {"id": "2", "label": "catch"}, {"id": "3", "label": "clean"}]
        said = [{"id": "1", "label": "catch"}, {"id": "3", "label": "catch"}]
        s = review.score(gold, said, "catch")
        self.assertEqual((s["tp"], s["fp"], s["fn"]), (1, 1, 1))
        self.assertEqual(s["precision"], 0.5)
        self.assertEqual(review.score([], said, "catch")["precision"], None)


class Files(unittest.TestCase):
    def test_shipped_gold_file_is_empty_and_the_sample_is_marked(self):
        self.assertEqual((ROOT / "benchmarks/gold/gold.jsonl").read_text(), "")
        rows = review.read_jsonl(ROOT / "benchmarks/gold/sample.jsonl")
        self.assertTrue(rows)
        for r in rows:
            self.assertTrue(r["sample"])
            self.assertTrue(all(x["by"].startswith("sample-") for x in r["reviewers"]))

    def test_cli_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            review.write_jsonl(d / "items.jsonl", ITEMS[:2])
            (d / "reviews").mkdir()
            it = ITEMS[0]
            review.write_jsonl(d / "reviews" / "a.jsonl", [rev(it, "agent-a", "first", "catch")])
            review.write_jsonl(d / "reviews" / "b.jsonl", [rev(it, "agent-b", "second", "clean"),
                                                          rev(it, "human-x", "arbiter", "catch")])
            self.assertEqual(main(["review", "packet", "--items", str(d / "items.jsonl"), "--labeller", "agent-a",
                                   "--out", str(d / "p.jsonl")]), 0)
            self.assertEqual(main(["review", "merge", "--items", str(d / "items.jsonl"), "--reviews", str(d / "reviews"),
                                   "--out", str(d / "m.jsonl")]), 0)
            self.assertEqual(main(["review", "promote", "--merged", str(d / "m.jsonl"), "--out", str(d / "g.jsonl")]), 0)
            self.assertEqual([r["id"] for r in review.read_jsonl(d / "g.jsonl")], ["i1"])
            self.assertEqual(main(["review", "stats", "--reviews", str(d / "reviews")]), 0)


if __name__ == "__main__":
    unittest.main()
