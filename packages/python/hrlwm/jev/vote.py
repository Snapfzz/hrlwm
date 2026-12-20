"""The vote: an answer is kept when at least `agree_min` of the readings pick the same option with enough probability.
The agreement k/n is the confidence that is stored; it is never a model-reported probability."""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    value: object      # the agreed option id (choice) or "true"/"false" (yes/no); None when nothing is kept
    agree: int
    n: int
    reason: str = ""   # reason code of reasons.tsv when nothing is kept

    @property
    def fraction(self):
        return f"{self.agree}/{self.n}"


def vote(question, qtype, answers, cfg):
    """`answers` has one entry per reading: the response's `answers` dict, or None when the request failed."""
    n = len(answers)
    if all(a is None for a in answers):
        return Result(None, 0, n, "jev_request_failed")
    votes = []
    for a in answers:
        ans = (a or {}).get(question) or {}
        if qtype == "noul":
            v = ans.get("noul")
            votes.append(None if v is None else ("true" if float(v) >= cfg.noul_true_min else "false"))
        else:
            key = ans.get("choice")
            p = float((ans.get("probabilities") or {}).get(key, 0.0)) if key is not None else 0.0
            votes.append(key if key is not None and p >= cfg.p_for(question) else None)
    counts = Counter(v for v in votes if v is not None)
    if not counts:
        return Result(None, 0, n, "jev_low_probability")
    top, k = sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0])))[0]
    if k >= cfg.agree_min:
        return Result(top, k, n)
    return Result(None, k, n, "jev_low_agreement")
