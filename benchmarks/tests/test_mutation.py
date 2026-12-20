"""Mutation-kill classification: right reason versus wrong reason, and the neutral-edit control."""
import json
import unittest
from pathlib import Path

from hrlwm.bench.mutation import classify, classify_build_failure, summarise
from hrlwm.schema import REASONS

ROOT = Path(__file__).resolve().parents[2]
# Messages copied from Lean 4.36.
DECIDE_FALSE = "t.lean:1:34: error: Tactic `decide` proved that the proposition\n  3 + 1 = 5\nis false"
NATIVE_FALSE = "t.lean:3:34: error: Tactic `native_decide` evaluated that the proposition\n  3 + 1 = 5\nis false"
UNSOLVED = "t.lean:8:33: error: unsolved goals\n⊢ False"
UNKNOWN_ID = "t.lean:6:28: error: Unknown identifier `foo`"
UNKNOWN_TACTIC = "t.lean:5:35: error: unknown tactic\nt.lean:5:31: error: unsolved goals\n⊢ 3 + 1 = 4"
SYNTH = "t.lean:7:27: error(lean.synthInstanceFailed): failed to synthesize instance of type class\n  OfNat String 4"
EOF = "t.lean:10:0: error: unexpected end of input"


class BuildFailure(unittest.TestCase):
    def test_false_statements_are_the_right_reason(self):
        for text in (DECIDE_FALSE, NATIVE_FALSE, UNSOLVED):
            self.assertEqual(classify_build_failure(text), "rejected_by_theorem", text)

    def test_malformed_files_are_the_wrong_reason(self):
        for text in (UNKNOWN_ID, UNKNOWN_TACTIC, SYNTH, EOF):
            self.assertEqual(classify_build_failure(text), "compile_error", text)

    def test_a_malformed_error_beside_a_false_statement_does_not_count(self):
        self.assertEqual(classify_build_failure(DECIDE_FALSE + "\n" + UNKNOWN_ID), "compile_error")

    def test_an_unrecognised_failure_is_not_a_right_reason(self):
        self.assertEqual(classify_build_failure("error: something new"), "compile_error")
        self.assertEqual(classify_build_failure(""), "compile_error")


class Classify(unittest.TestCase):
    def test_build_failure_by_theorem(self):
        self.assertEqual(classify({"build_ok": False, "build_output": NATIVE_FALSE}), ("rejected_by_theorem", True))

    def test_build_failure_by_syntax(self):
        self.assertEqual(classify({"build_ok": False, "build_output": EOF}), ("compile_error", False))

    def test_check_rejects_with_a_report(self):
        out = {"build_ok": True, "check_rc": 1, "check_output": "[LỖI] x\nTỔNG: 1 lỗi"}
        self.assertEqual(classify(out), ("rejected_by_check", True))
        self.assertEqual(classify({"build_ok": None, "check_rc": 1, "check_output": "TỔNG: 3"}), ("rejected_by_check", True))

    def test_check_crash_is_wrong_reason(self):
        self.assertEqual(classify({"build_ok": True, "check_rc": 1, "check_output": ""}), ("check_crashed", False))

    def test_output_change_is_right_reason(self):
        out = {"build_ok": True, "check_rc": 0, "output_same": False}
        self.assertEqual(classify(out), ("output_changed", True))

    def test_survivor_and_timeout(self):
        self.assertEqual(classify({"build_ok": True, "check_rc": 0}), ("mutant_survived", None))
        self.assertEqual(classify({"build_ok": None, "check_rc": 0, "output_same": True}), ("mutant_survived", None))
        self.assertEqual(classify({"timed_out": True}), ("mutant_timeout", None))

    def test_neutral_edit_is_a_control(self):
        self.assertEqual(classify({"build_ok": True, "check_rc": 0}, expect="pass"), ("neutral_edit_passed", None))
        self.assertEqual(classify({"build_ok": False, "build_output": EOF}, expect="pass"), ("neutral_edit_rejected", False))
        bad = {"build_ok": True, "check_rc": 1, "check_output": "TỔNG: 1"}
        self.assertEqual(classify(bad, expect="pass"), ("neutral_edit_rejected", False))

    def test_every_returned_code_is_in_the_reason_table(self):
        for code in ("rejected_by_theorem", "compile_error", "rejected_by_check", "check_crashed", "output_changed",
                     "mutant_survived", "mutant_timeout", "neutral_edit_passed", "neutral_edit_rejected"):
            self.assertEqual(REASONS[code].stage, "mutation")


class Summary(unittest.TestCase):
    def test_gate_counts_only_right_reason_kills(self):
        rows = ([("rejected_by_theorem", True, "reject")] * 6 + [("compile_error", False, "reject")] * 3
                + [("mutant_survived", None, "reject")] + [("mutant_timeout", None, "reject")]
                + [("neutral_edit_passed", None, "pass")] * 4)
        s = summarise(rows)
        self.assertEqual((s["right"], s["wrong"], s["survived"], s["void"]), (6, 3, 1, 1))
        self.assertAlmostEqual(s["kill_rate"], 0.6)
        self.assertAlmostEqual(s["kill_rate_any"], 0.9)
        self.assertTrue(s["neutral_ok"])
        self.assertEqual(s["neutral_total"], 4)

    def test_one_failed_neutral_edit_fails_the_control(self):
        s = summarise([("neutral_edit_passed", None, "pass"), ("neutral_edit_rejected", False, "pass")])
        self.assertFalse(s["neutral_ok"])
        self.assertEqual((s["right"], s["wrong"], s["survived"]), (0, 0, 0))

    def test_empty(self):
        self.assertIsNone(summarise([])["kill_rate"])


class Plan(unittest.TestCase):
    PLAN = json.loads((ROOT / "benchmarks/evals/historical/plans/dai-viet-1516-1631.json").read_text(encoding="utf-8"))

    def test_counts_and_ids(self):
        entries = self.PLAN["ke_hoach"]
        self.assertEqual(self.PLAN["so_luong"], len(entries))
        ids = [m["id"] for m in entries]
        self.assertEqual(len(ids), len(set(ids)))

    def test_neutral_entries_expect_a_pass_and_actually_change_the_text(self):
        neutral = [m for m in self.PLAN["ke_hoach"] if m["lop"] == "N"]
        self.assertGreaterEqual(len(neutral), 10)
        for m in neutral:
            self.assertEqual(m.get("expect"), "pass", m["id"])
            self.assertNotEqual(m["cu"], m["moi"], m["id"])
            self.assertTrue(m["moi"].startswith(m["cu"]), m["id"])
            text = (ROOT / m["tep"].removeprefix("hrlwm:")).read_text(encoding="utf-8")
            self.assertEqual(text.count(m["cu"]), 1, m["id"])
            self.assertTrue(m["tep"].endswith(".lean"), m["id"])

    def test_no_other_entry_expects_a_pass(self):
        self.assertTrue(all(m.get("expect", "reject") == "reject" for m in self.PLAN["ke_hoach"] if m["lop"] != "N"))


if __name__ == "__main__":
    unittest.main()
