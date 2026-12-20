"""Validator for the label block shared by every row that makes a claim about truth or about an error.

Rows are dicts. In JSON the label block may be nested under `label` (see `validate_case`); in TSV it is flat.
`validate_row` returns a list of `Problem`; an empty list means the row follows the schema. It checks values against
`labels.json` and `reasons.tsv` and the cross-field rules of governances/docs/labels.md.
"""
import json
import re
from dataclasses import dataclass
from pathlib import Path

from .reasons import REASONS

SCHEMA = json.loads(Path(__file__).with_name("labels.json").read_text(encoding="utf-8"))
_AGREE = re.compile(r"^(\d+)/(\d+)$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class Problem:
    field: str
    message: str

    def __str__(self):
        return f"{self.field}: {self.message}"


def label_rank(state):
    """Position of a label_state in the ladder `unreviewed < single < double_blind < adjudicated < gold`."""
    return SCHEMA["label_state"].index(state)


def _agree(value):
    m = _AGREE.match(str(value))
    if not m:
        return None
    k, n = int(m.group(1)), int(m.group(2))
    return (k, n) if 0 < n and k <= n else None


def _reviewers(row):
    r = row.get("reviewers") or []
    if isinstance(r, str):
        r = json.loads(r) if r.strip() else []
    return r


def validate_row(row, known_decls=None):
    """Check one row. `known_decls`, when given, is the set of Lean declaration names that exist in the built
    package; a `proved` row must name one of them (omit it to skip that join)."""
    out = []

    def bad(field, msg):
        out.append(Problem(field, msg))

    def enum(field, required=True):
        v = row.get(field, "")
        if v in ("", None):
            if required:
                bad(field, "missing")
            return ""
        key = {"kind": "kinds", "layer": "layers"}.get(field, field)
        if v not in SCHEMA[key]:
            bad(field, f"{v!r} is not one of {SCHEMA[key]}")
        return v

    kind = enum("kind")
    if row.get("layer") not in (None, "") and row["layer"] not in SCHEMA["layers"]:
        bad("layer", f"{row['layer']!r} is not one of {SCHEMA['layers']}")
    basis = enum("basis")
    status = enum("status")
    verdict = enum("verdict", required=False)
    state = enum("label_state")
    sev = row.get("severity", "")
    if sev not in SCHEMA["severity"]:
        bad("severity", f"{sev!r} is not one of {SCHEMA['severity']}")
    if not row.get("label_by"):
        bad("label_by", "missing")

    code = row.get("reason_code", "")
    if code and code not in REASONS:
        bad("reason_code", f"{code!r} is not in reasons.tsv")
    if (kind in ("finding", "gap") or status == "rejected") and not code:
        bad("reason_code", f"required for kind={kind!r} status={status!r}")

    agree = row.get("agree", "")
    ag = None
    if agree != "":
        ag = _agree(agree)
        if ag is None:
            bad("agree", f"{agree!r} must be k/n with 0 < n and k <= n")

    try:
        reviewers = _reviewers(row)
    except ValueError:
        reviewers = []
        bad("reviewers", "not valid JSON")
    for i, r in enumerate(reviewers):
        if not isinstance(r, dict) or r.get("role") not in SCHEMA["review_roles"] or not r.get("by"):
            bad("reviewers", f"entry {i} needs `by` and a `role` in {SCHEMA['review_roles']}")

    qm = row.get("quote_match", "")
    if qm and qm not in SCHEMA["quote_match"]:
        bad("quote_match", f"{qm!r} is not one of {SCHEMA['quote_match']}")
    for f in ("quote_sha256", "fid_full"):
        if row.get(f) and not _HEX64.match(row[f]):
            bad(f, "must be 64 lowercase hex digits")

    # cross-field rules
    if basis == "proved":
        form = row.get("evidence_form", "")
        if SCHEMA["evidence_forms"].get(form) != "proved":
            bad("evidence_form", f"basis=proved needs an evidence form that proves; got {form!r}")
        decl = row.get("lean_decl", "")
        if not decl:
            bad("lean_decl", "basis=proved needs the Lean declaration that proves it")
        elif known_decls is not None and decl not in known_decls:
            bad("lean_decl", f"{decl!r} does not exist in the built package")
    if basis == "model" and status == "confirmed" and state != "" and label_rank(state) < label_rank("double_blind"):
        bad("status", "a model-basis row is not confirmed before label_state double_blind")
    if status == "confirmed" and kind in SCHEMA["quote_bearing_kinds"] and qm not in ("exact", "normalised", "variant_folded"):
        bad("quote_match", "a confirmed quote-bearing row needs a matching quote (exact, normalised or variant_folded)")
    if status == "unbound" and kind != "gap":
        bad("status", "unbound is for kind=gap only")
    if kind == "gap" and status != "unbound":
        bad("status", "a gap row has status=unbound")
    if state == "gold" and not any(r.get("role") and r.get("by", "").startswith("human") for r in reviewers
                                   if isinstance(r, dict)):
        bad("label_state", "gold needs a human reviewer entry")
    if state in ("double_blind", "adjudicated") and len(reviewers) < 2:
        bad("reviewers", f"label_state={state} needs at least two reviewer entries")
    if verdict == "source_conflict" and basis in ("proved",):
        bad("verdict", "a source conflict is recorded, never proved")
    return out


def strength(row):
    """Derived strength: strong, medium or weak. A published function of basis, status, label_state and agree;
    never a probability."""
    if row.get("status") != "confirmed":
        return "weak"
    basis, state = row.get("basis"), row.get("label_state")
    rank = label_rank(state) if state in SCHEMA["label_state"] else 0
    if basis in ("proved", "executed", "mechanical"):
        return "strong"
    if basis in ("human", "curated"):
        return "strong" if rank >= label_rank("adjudicated") else "medium"
    if basis == "model":
        ag = _agree(row.get("agree", ""))
        if rank >= label_rank("adjudicated"):
            return "medium"
        if rank >= label_rank("double_blind") and ag and ag[0] == ag[1] and ag[1] >= 2:
            return "medium"
    return "weak"


def validate_case(case):
    """A benchmark case keeps its own fields and carries the label block under `label`. Validate that block as a
    row of kind `case` in layer `bench`."""
    block = dict(case.get("label") or {})
    if not block:
        return [Problem("label", "missing")]
    block.setdefault("kind", "case")
    block.setdefault("layer", "bench")
    problems = validate_row(block)
    if block["kind"] != "case":
        problems.append(Problem("kind", "a case label has kind=case"))
    return problems


# Label block of a gap row written by a stage: mechanical, unbound, single reader (the script).
def gap_as_label_row(gap):
    return {"kind": "gap", "layer": "raw" if gap["stage"] == "raw" else "pack", "basis": "mechanical",
            "status": "unbound", "verdict": "none", "label_state": "single", "label_by": f"rule-{gap['stage']}",
            "reason_code": gap["reason_code"], "agree": "1/1", "severity": ""}
