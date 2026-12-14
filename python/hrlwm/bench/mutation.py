"""Classify what happened to one mutation, by reason.

A mutant counts as killed for the right reason only when the property under test is what failed: a theorem or
`native_decide` example that states it, or the check program's own report. A mutant that merely does not compile, or a
check that crashes, was "killed" by accident. A neutral edit (a change that must not alter behaviour) is a control: it
must pass.

`classify` maps the raw outcome of a run to a reason code from `reasons.tsv` (stage `mutation`). It is pure so it can
be tested without Lean.
"""
import re

from ..schema import family_of

# Lean prints a false statement as "Tactic `decide` proved that the proposition ... is false" (also for
# `decide +kernel`) or "Tactic `native_decide` evaluated that the proposition ... is false"; a theorem that cannot be
# closed ends in "unsolved goals" with "⊢ False" or "omega could not prove the goal". Everything below says the file is
# malformed or the names do not resolve: the property was never put to the test.
_FALSE_STATEMENT = re.compile(
    r"proved that the proposition|evaluated that the proposition|⊢ False|omega could not prove", re.S)
_MALFORMED = re.compile(
    r"unexpected token|unexpected end of input|unknown (identifier|constant|namespace|tactic|attribute|module)|"
    r"type mismatch|failed to synthesize|function expected|invalid (field|syntax|\{)|unterminated|"
    r"expected (term|token|identifier|command)|ambiguous|free variables|object file .* does not exist", re.I)


def classify_build_failure(output):
    """Reason code for a failed `lake build`. Right reason (`rejected_by_theorem`) only when a statement was
    evaluated to false and no error says the file is malformed; anything else is `compile_error`, a wrong-reason kill,
    so an unrecognised message never inflates the kill rate."""
    if _MALFORMED.search(output):
        return "compile_error"
    if _FALSE_STATEMENT.search(output):
        return "rejected_by_theorem"
    return "compile_error"


def classify(outcome, expect="reject"):
    """`outcome` is a dict:
        timed_out    bool
        build_ok     bool   (None when no build ran, for data-only mutants)
        build_output str
        check_rc     int    (None when the build failed before the check)
        check_output str
        output_same  bool   (class G: check output equals baseline; None otherwise)
    `expect` is "reject" for a mutant and "pass" for a neutral edit. Returns (reason_code, right_reason).
    `right_reason` is True for a kill that counts toward the gate, False for a wrong-reason kill, and None when the
    mutant survived or the run is void."""
    if outcome.get("timed_out"):
        return "mutant_timeout", None
    failed = None
    if outcome.get("build_ok") is False:
        failed = classify_build_failure(outcome.get("build_output", ""))
    elif outcome.get("check_rc") not in (0, None):
        out = outcome.get("check_output", "")
        failed = "rejected_by_check" if ("TỔNG:" in out or "[LỖI]" in out) else "check_crashed"
    elif outcome.get("output_same") is False:
        failed = "output_changed"
    if expect == "pass":
        return ("neutral_edit_rejected", False) if failed else ("neutral_edit_passed", None)
    if failed is None:
        return "mutant_survived", None
    return failed, family_of(failed) == "right_reason"


def summarise(results):
    """`results`: list of (reason_code, right_reason, expect). Returns the counts that the gate reads:
    right-reason kills, wrong-reason kills, survivors, void runs, and the control line.
    Kill rate counts right-reason kills only; `kill_rate_any` also counts wrong-reason kills, the old definition."""
    out = {"right": 0, "wrong": 0, "survived": 0, "void": 0, "neutral_total": 0, "neutral_failed": 0}
    for code, right, expect in results:
        if expect == "pass":
            out["neutral_total"] += 1
            out["neutral_failed"] += code == "neutral_edit_rejected"
        elif code == "mutant_timeout":
            out["void"] += 1
        elif code == "mutant_survived":
            out["survived"] += 1
        elif right:
            out["right"] += 1
        else:
            out["wrong"] += 1
    n = out["right"] + out["wrong"] + out["survived"]
    out["kill_rate"] = out["right"] / n if n else None
    out["kill_rate_any"] = (out["right"] + out["wrong"]) / n if n else None
    out["neutral_ok"] = out["neutral_failed"] == 0
    return out
