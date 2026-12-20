"""Label schema, reason codes, the Lean mirror of both, and the migrated benchmark cases."""
import glob
import json
import re
import unittest
from pathlib import Path

from hrlwm.bench.cases import migrate_case, unmigrate_case
from hrlwm.schema import REASONS, SCHEMA, family_of, gap_as_label_row, strength, validate_case, validate_row

ROOT = Path(__file__).resolve().parents[2]
BASIS_LEAN = (ROOT / "packages/formal/core/Hrlwm/Basis.lean").read_text(encoding="utf-8")
EVIDENCE_LEAN = (ROOT / "packages/formal/core/Hrlwm/Evidence.lean").read_text(encoding="utf-8")


def camel(s):
    head, *rest = s.split("_")
    return head + "".join(w.capitalize() for w in rest)


def constructors(source, name):
    m = re.search(r"inductive %s where\n(.*?)\n  deriving" % name, source, re.S)
    return [c for c in re.findall(r"\|\s*([A-Za-z0-9]+)", m.group(1))]


def arms(source, fn):
    body = re.search(r"def %s [^\n]*\n(.*?)(?=\n\S|\n\n)" % re.escape(fn), source, re.S).group(1)
    out = {}
    for lhs, rhs in re.findall(r"((?:\|\s*\.\w+(?:\s+\.\.)?\s*)+)=>\s*\.(\w+)", body):
        for ctor in re.findall(r"\.(\w+)", lhs):
            out[ctor] = rhs
    return out


class ReasonTable(unittest.TestCase):
    def test_codes_are_unique_snake_case_with_known_family_and_stage(self):
        self.assertGreaterEqual(len(REASONS), 20)
        for r in REASONS.values():
            self.assertRegex(r.code, r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
            self.assertIn(r.family, SCHEMA["families"])
            self.assertIn(r.stage, SCHEMA["stages"])
            self.assertTrue(r.definition.strip() and r.example.strip(), r.code)

    def test_family_is_total(self):
        for code in REASONS:
            self.assertEqual(family_of(code), REASONS[code].family)
        with self.assertRaises(KeyError):
            family_of("not_a_code")


class LeanMirror(unittest.TestCase):
    """packages/formal/core/Hrlwm/Basis.lean and Evidence.lean state the same vocabularies as the Python schema."""

    def test_enums(self):
        for lean, key in (("Basis", "basis"), ("Status", "status"), ("Family", "families"), ("Stage", "stages")):
            self.assertEqual(constructors(BASIS_LEAN, lean), [camel(v) for v in SCHEMA[key]], lean)
        self.assertEqual(constructors(BASIS_LEAN, "LabelState"), [camel(v) for v in SCHEMA["label_state"]])
        self.assertEqual(constructors(BASIS_LEAN, "Verdict"), [camel(v) for v in SCHEMA["verdict"]])

    def test_reason_codes_same_set_same_order(self):
        self.assertEqual(constructors(BASIS_LEAN, "ReasonCode"), [camel(c) for c in REASONS])

    def test_reason_family_and_stage_functions(self):
        fam, stg = arms(BASIS_LEAN, "family"), arms(BASIS_LEAN, "stage")
        for code, r in REASONS.items():
            self.assertEqual(fam[camel(code)], camel(r.family), code)
            self.assertEqual(stg[camel(code)], camel(r.stage), code)

    def test_evidence_forms_and_bases(self):
        forms = constructors(EVIDENCE_LEAN, "Evidence")
        self.assertEqual(forms, list(SCHEMA["evidence_forms"]))
        basis = arms(EVIDENCE_LEAN, "basis")
        self.assertEqual(basis, SCHEMA["evidence_forms"])
        reason = arms(EVIDENCE_LEAN, "reason")
        self.assertEqual(set(reason), set(forms))
        for form, code in reason.items():
            self.assertIn(code, [camel(c) for c in REASONS], form)


def good(**kw):
    row = {"kind": "finding", "layer": "pack", "basis": "mechanical", "status": "candidate", "verdict": "real",
           "label_state": "single", "label_by": "rule-x", "reason_code": "life_outside_span", "agree": "1/1"}
    row.update(kw)
    return row


class Validator(unittest.TestCase):
    def fields(self, row, **kw):
        return {p.field for p in validate_row(row, **kw)}

    def test_good_row(self):
        self.assertEqual(validate_row(good()), [])

    def test_enum_and_required(self):
        self.assertIn("basis", self.fields(good(basis="oracle")))
        self.assertIn("status", self.fields(good(status="")))
        self.assertIn("reason_code", self.fields(good(reason_code="nope")))
        self.assertIn("reason_code", self.fields(good(reason_code="")))
        self.assertIn("label_by", self.fields(good(label_by="")))
        self.assertIn("agree", self.fields(good(agree="3/2")))

    def test_proved_needs_proving_form_and_existing_decl(self):
        row = good(basis="proved", evidence_form="outsideLife", lean_decl="Hrlwm.t")
        self.assertEqual(validate_row(row, known_decls={"Hrlwm.t"}), [])
        self.assertIn("lean_decl", self.fields(row, known_decls={"other"}))
        self.assertIn("evidence_form", self.fields(good(basis="proved", evidence_form="quoteMissing", lean_decl="x")))
        self.assertIn("lean_decl", self.fields(good(basis="proved", evidence_form="outsideLife")))

    def test_model_not_confirmed_before_double_blind(self):
        row = good(basis="model", status="confirmed", quote_match="exact", kind="claim", label_state="single")
        self.assertIn("status", self.fields(row))
        ok = dict(row, label_state="double_blind", reviewers=[{"by": "a", "role": "first"}, {"by": "b", "role": "second"}])
        self.assertEqual(validate_row(ok), [])

    def test_confirmed_quote_row_needs_a_match(self):
        row = good(kind="claim", status="confirmed", reason_code="")
        self.assertIn("quote_match", self.fields(row))
        self.assertIn("quote_match", self.fields(dict(row, quote_match="not_found")))
        self.assertEqual(validate_row(dict(row, quote_match="variant_folded")), [])

    def test_unbound_is_for_gaps(self):
        self.assertIn("status", self.fields(good(status="unbound")))
        self.assertIn("status", self.fields(good(kind="gap", status="candidate")))

    def test_gold_needs_human(self):
        row = good(label_state="gold", reviewers=[{"by": "agent-a", "role": "first"}])
        self.assertIn("label_state", self.fields(row))
        row = good(label_state="gold", reviewers=[{"by": "human-ab", "role": "first"}])
        self.assertEqual(validate_row(row), [])

    def test_strength_is_derived(self):
        self.assertEqual(strength(good(status="confirmed")), "strong")
        self.assertEqual(strength(good(status="candidate")), "weak")
        self.assertEqual(strength(good(basis="model", status="confirmed", label_state="single")), "weak")
        self.assertEqual(strength(good(basis="model", status="confirmed", label_state="double_blind", agree="2/2")), "medium")
        self.assertEqual(strength(good(basis="curated", status="confirmed", label_state="single")), "medium")

    def test_gap_rows_follow_the_schema(self):
        for code in (c for c, r in REASONS.items() if r.stage in ("raw", "quote")):
            stage = REASONS[code].stage
            self.assertEqual(validate_row(gap_as_label_row({"stage": stage, "reason_code": code})), [], code)


class MigratedCases(unittest.TestCase):
    FILES = sorted(glob.glob(str(ROOT / "benchmarks/evals/historical/pack-world/eval/bench/*/dev.jsonl")))

    def test_every_committed_case_has_a_valid_label_and_no_old_fields(self):
        self.assertTrue(self.FILES)
        total = 0
        for path in self.FILES:
            for line in Path(path).read_text(encoding="utf-8").splitlines():
                case = json.loads(line)
                total += 1
                self.assertNotIn("trang_thai_nhan", case)
                self.assertNotIn("label_by", case)
                self.assertEqual(validate_case(case), [], case["id"])
        self.assertGreaterEqual(total, 209)

    def test_committed_labellers_use_neutral_ids(self):
        import re
        seen = set()
        for path in self.FILES:
            for line in Path(path).read_text(encoding="utf-8").splitlines():
                label = json.loads(line)["label"]
                seen.add(label["label_by"])
                seen.update(r["by"] for r in label.get("reviewers", []))
        self.assertTrue(seen)
        for who in seen:
            self.assertRegex(who, r"^(agent-[A-Z]|kit-author)$", who)

    def test_migration_loses_nothing(self):
        old = {"id": "X", "family": "G1", "label_by": "agent-a", "trang_thai_nhan": "chua_doi_chieu_doc_lap",
               "provenance": {"kind": "moved"}}
        new = migrate_case(old)
        self.assertEqual(new["label"]["basis"], "model")
        self.assertEqual((new["label"]["label_state"], new["label"]["status"]), ("single", "unverified"))
        self.assertEqual(unmigrate_case(new), old)
        self.assertEqual(list(unmigrate_case(new)), list(old))
        self.assertEqual(migrate_case(new), new)
        kit = migrate_case(dict(old, label_by="kit-author"))
        self.assertEqual(kit["label"]["basis"], "curated")
        with self.assertRaises(ValueError):
            migrate_case(dict(old, label_by="someone"))
        with self.assertRaises(ValueError):
            migrate_case(dict(old, trang_thai_nhan="khac"))


if __name__ == "__main__":
    unittest.main()
