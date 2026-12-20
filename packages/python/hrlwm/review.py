"""Blind second labelling and the gold set: data formats, merge, agreement.

Files (JSONL, one object per line):

    items.jsonl            what is to be labelled: {"id", "payload": {...}, optional "hidden": {...}}. `payload` is what a
                           labeller may see; `hidden` (the current label, the expected outcome, other labellers' answers)
                           never leaves the packet step.
    packets/<who>.jsonl    a blind packet for one labeller: {"id", "payload", "packet_sha256"}. Built from the items with
                           `hidden` removed.
    reviews/<who>.jsonl    one labeller's answers: {"id", "by", "role", "label", "reason_code"?, "packet_sha256", "ts"?}.
                           `role` is first, second, third or arbiter; `label` is a string from the task's label set.

Label states (governances/docs/labels.md): `unreviewed` (no review) -> `single` (one) -> `double_blind` (a first and a second review
agree; neither saw the other's) -> `adjudicated` (they disagreed and an arbiter decided, or an arbiter confirmed) ->
`gold` (adjudicated and a human reviewer is among the entries, promoted by `promote`). A disagreement without an arbiter
stays `single` and is flagged `needs_adjudication`.

`merge` computes the state and the final label of each item from the review files and refuses to count a review whose
`packet_sha256` is not the hash of the blind packet of that item (it was made on something else, or not blind).
`agreement` gives the raw agreement and Cohen's kappa of the first and second reviews, and `score` the precision and
recall of one labeller's positive labels against gold items, with Wilson 95% intervals. Nothing here invents a label: an
item without reviews is `unreviewed`, and the gold file ships empty (see benchmarks/gold/README.md).
"""
import json
import math
from collections import Counter
from pathlib import Path

from .pack.hashing import sha256_bytes
from .schema import validate_row

ROLES = ("first", "second", "third", "arbiter")


def read_jsonl(path):
    p = Path(path)
    if not p.is_file():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def packet_sha(item):
    """Hash of what a labeller is shown for an item: its id and payload, nothing hidden."""
    return sha256_bytes(json.dumps({"id": item["id"], "payload": item["payload"]}, ensure_ascii=False,
                                   sort_keys=True).encode("utf-8"))


def packet(items):
    """Blind packet rows for `items`."""
    return [{"id": it["id"], "payload": it["payload"], "packet_sha256": packet_sha(it)} for it in items]


def merge(items, reviews, label_set=None):
    """Per item: {"id", "label_state", "label", "reviewers", "needs_adjudication", "problems"}.

    `reviews` is a list of review rows from any number of labellers."""
    by_item = {}
    for r in reviews:
        by_item.setdefault(r["id"], []).append(r)
    out = []
    for it in items:
        sha = packet_sha(it)
        problems, valid = [], []
        for r in by_item.get(it["id"], []):
            if r.get("role") not in ROLES or not r.get("by") or "label" not in r:
                problems.append(f"{r.get('by', '?')}: review needs by, role in {ROLES} and label")
            elif r.get("packet_sha256") != sha:
                problems.append(f"{r['by']}: packet_sha256 is not the blind packet of this item")
            elif label_set and r["label"] not in label_set:
                problems.append(f"{r['by']}: label {r['label']!r} is not one of {sorted(label_set)}")
            else:
                valid.append(r)
        # at most one review per labeller and role counts: the last one
        latest = {}
        for r in valid:
            latest[(r["by"], r["role"])] = r
        valid = sorted(latest.values(), key=lambda r: (ROLES.index(r["role"]), r["by"]))
        roles = {}
        for r in valid:
            roles.setdefault(r["role"], r)
        state, label, needs = "unreviewed", None, False
        if valid:
            state, label = "single", valid[0]["label"]
        if "arbiter" in roles and ("first" in roles or "second" in roles):
            state, label = "adjudicated", roles["arbiter"]["label"]
        elif "first" in roles and "second" in roles:
            if roles["first"]["by"] == roles["second"]["by"]:
                problems.append("first and second review are by the same labeller")
            elif roles["first"]["label"] == roles["second"]["label"]:
                state, label = "double_blind", roles["first"]["label"]
            else:
                needs = True
        out.append({"id": it["id"], "label_state": state, "label": label,
                    "reviewers": [{k: r[k] for k in ("by", "role", "label") if k in r} | {"blind": True} for r in valid],
                    "needs_adjudication": needs, "problems": problems})
    return out


def promote(merged_row):
    """The label row of an adjudicated item with a human reviewer, as `gold`; None when it does not qualify."""
    if merged_row["label_state"] != "adjudicated":
        return None
    if not any(r["by"].startswith("human") for r in merged_row["reviewers"]):
        return None
    return dict(merged_row, label_state="gold")


def label_row(merged_row):
    """A label block (governances/docs/labels.md) for a merged item, validated by the schema; returns (row, problems)."""
    row = {"kind": "case", "layer": "bench", "basis": "human" if any(r["by"].startswith("human") for r in
                                                                       merged_row["reviewers"]) else "model",
           "status": "confirmed" if merged_row["label_state"] in ("double_blind", "adjudicated", "gold") else "candidate",
           "label_state": merged_row["label_state"], "label_by": (merged_row["reviewers"] or [{"by": "none"}])[0]["by"],
           "reviewers": merged_row["reviewers"],
           "agree": "%d/%d" % (sum(1 for r in merged_row["reviewers"] if r["label"] == merged_row["label"]),
                               len(merged_row["reviewers"])) if merged_row["reviewers"] else ""}
    return row, [str(p) for p in validate_row(row)]


def agreement(merged_pairs):
    """Raw agreement and Cohen's kappa over items that have a first and a second review. `merged_pairs` is a list of
    (first label, second label)."""
    n = len(merged_pairs)
    if n == 0:
        return {"n": 0, "agreement": None, "kappa": None}
    agree = sum(a == b for a, b in merged_pairs)
    ca, cb = Counter(a for a, _ in merged_pairs), Counter(b for _, b in merged_pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    po = agree / n
    kappa = None if pe == 1 else (po - pe) / (1 - pe)
    return {"n": n, "agreement": po, "kappa": kappa}


def pairs_from(reviews):
    first, second = {}, {}
    for r in reviews:
        if r.get("role") == "first":
            first[r["id"]] = r["label"]
        elif r.get("role") == "second":
            second[r["id"]] = r["label"]
    return [(first[i], second[i]) for i in sorted(first) if i in second]


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def score(gold_rows, labeller_reviews, positive):
    """Precision and recall of a labeller's `positive` label against gold rows ({"id", "label"})."""
    gold = {g["id"]: g["label"] for g in gold_rows}
    said = {r["id"]: r["label"] for r in labeller_reviews if r["id"] in gold}
    tp = sum(1 for i, l in said.items() if l == positive and gold[i] == positive)
    fp = sum(1 for i, l in said.items() if l == positive and gold[i] != positive)
    fn = sum(1 for i, g in gold.items() if g == positive and said.get(i) != positive)
    out = {"gold_items": len(gold), "answered": len(said), "tp": tp, "fp": fp, "fn": fn}
    out["precision"] = None if tp + fp == 0 else tp / (tp + fp)
    out["recall"] = None if tp + fn == 0 else tp / (tp + fn)
    out["precision_ci"] = wilson(tp, tp + fp) if tp + fp else None
    out["recall_ci"] = wilson(tp, tp + fn) if tp + fn else None
    return out
