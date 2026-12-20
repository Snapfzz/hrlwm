"""Triage carry-over: instance and pattern verdicts, expiry, sampling."""
import json
import tempfile
import unittest
from pathlib import Path

from hrlwm import triage
from hrlwm.bind.gaps import make_gap, write_gaps
from hrlwm.cli import main


def cand(fid, code="year_not_found", subject="toan-thu:f:1", anchor="a" * 64):
    return triage.Candidate(fid, triage.pattern_key(code, subject), code, subject, anchor)


class Carry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.v = Path(self.tmp.name) / "verdicts.jsonl"

    def test_instance_verdict_carries_when_the_anchor_is_unchanged(self):
        cs = [cand("f1"), cand("f2")]
        triage.record(self.v, cs, "f1", "intended", "human-a")
        rows = triage.carry(cs, triage.read_verdicts(self.v))
        self.assertEqual((rows[0]["state"], rows[0]["verdict"], rows[0]["carried_from"]), ("carried", "intended", "instance"))
        self.assertEqual(rows[1]["state"], "unreviewed")

    def test_changed_evidence_sends_it_back_to_unreviewed(self):
        triage.record(self.v, [cand("f1")], "f1", "real", "human-a")
        rows = triage.carry([cand("f1", anchor="b" * 64)], triage.read_verdicts(self.v))
        self.assertEqual((rows[0]["state"], rows[0]["verdict"]), ("expired", ""))

    def test_pattern_verdict_covers_new_instances_and_instance_wins(self):
        cs = [cand("f1"), cand("f2")]
        key = triage.pattern_key("year_not_found", "toan-thu:f:1")
        triage.record(self.v, cs, key, "misread", "human-a", key_kind="pattern")
        triage.record(self.v, cs, "f2", "real", "human-b")
        rows = triage.carry(cs, triage.read_verdicts(self.v))
        self.assertEqual((rows[0]["verdict"], rows[0]["carried_from"]), ("misread", "pattern"))
        self.assertEqual((rows[1]["verdict"], rows[1]["carried_from"]), ("real", "instance"))
        other = triage.carry([cand("f9", subject="cuong-muc:f:1")], triage.read_verdicts(self.v))
        self.assertEqual(other[0]["state"], "unreviewed")  # another source is another pattern

    def test_pattern_verdict_expires_when_the_reason_definition_changes(self):
        key = triage.pattern_key("year_not_found", "toan-thu:f:1")
        triage.record(self.v, [], key, "intended", "human-a", key_kind="pattern")
        verdicts = triage.read_verdicts(self.v)
        verdicts[0]["evidence_sha256"] = "0" * 64  # as if the definition had been different when it was judged
        self.assertEqual(triage.carry([cand("f1")], verdicts)[0]["state"], "expired")

    def test_later_verdict_replaces_earlier(self):
        cs = [cand("f1")]
        triage.record(self.v, cs, "f1", "real", "human-a")
        triage.record(self.v, cs, "f1", "intended", "human-b")
        self.assertEqual(triage.carry(cs, triage.read_verdicts(self.v))[0]["verdict"], "intended")

    def test_resample_is_deterministic_and_about_five_percent(self):
        cs = [cand(f"{i:012x}") for i in range(4000)]
        for c in cs:
            triage.record(self.v, cs[:0] + [c], c.fid, "real", "human-a")
        a = triage.carry(cs, triage.read_verdicts(self.v), seed=1)
        b = triage.carry(cs, triage.read_verdicts(self.v), seed=1)
        self.assertEqual(a, b)
        n = sum(r["resample"] == "true" for r in a)
        self.assertTrue(120 < n < 280, n)
        c = triage.carry(cs, triage.read_verdicts(self.v), seed=2)
        self.assertNotEqual(a, c)

    def test_bad_verdicts_are_refused(self):
        with self.assertRaises(ValueError):
            triage.record(self.v, [cand("f1")], "f1", "maybe", "x")
        with self.assertRaises(ValueError):
            triage.record(self.v, [cand("f1")], "nope", "real", "x")
        self.v.write_text('{"key": "k", "key_kind": "instance", "verdict": "none", "by": "x"}\n')
        with self.assertRaises(ValueError):
            triage.read_verdicts(self.v)

    def test_cli_round_trip_from_gap_tables(self):
        d = Path(self.tmp.name)
        gaps = [make_gap("year_not_found", "toan-thu:f:3", "f:3", "words one"),
                make_gap("year_not_found", "toan-thu:f:4", "f:4", "words two")]
        write_gaps(d / "gaps.tsv", gaps)
        self.assertEqual(main(["triage", "candidates", "--gaps", str(d / "gaps.tsv"), "--out", str(d / "c.tsv")]), 0)
        cands = triage.read_candidates(d / "c.tsv")
        self.assertEqual(main(["triage", "record", "--candidates", str(d / "c.tsv"), "--verdicts", str(d / "v.jsonl"),
                               "--key", cands[0].fid, "--verdict", "intended", "--by", "human-a"]), 0)
        # a new run: the first gap moved to another line, the second is gone, a new one appeared
        write_gaps(d / "gaps2.tsv", [make_gap("year_not_found", "toan-thu:f:9", "f:9", "words  one"),
                                     make_gap("year_not_found", "toan-thu:f:5", "f:5", "words three")])
        main(["triage", "candidates", "--gaps", str(d / "gaps2.tsv"), "--out", str(d / "c2.tsv")])
        main(["triage", "carry", "--candidates", str(d / "c2.tsv"), "--verdicts", str(d / "v.jsonl"), "--out", str(d / "t.tsv")])
        lines = (d / "t.tsv").read_text(encoding="utf-8").splitlines()[1:]
        states = sorted(l.split("\t")[3] for l in lines)
        self.assertEqual(states, ["carried", "unreviewed"])


if __name__ == "__main__":
    unittest.main()
