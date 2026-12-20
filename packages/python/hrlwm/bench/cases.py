"""Move the per-case label fields of the benchmark files to the label block.

Before: top-level `label_by` and `trang_thai_nhan` on each case. After: a `label` object (governances/docs/labels.md) at the place
`label_by` was. The mapping is one to one, so `unmigrate_case` restores the old form exactly.

    label_by                       basis        reviewer role
    agent-*                        model        first
    kit-author                     curated      first
    human-*                        human        first
    rule-*                         mechanical   first

    trang_thai_nhan                label_state  status
    chua_doi_chieu_doc_lap         single       unverified   (labelled once, no independent second reading yet)
"""
import json

STATE_TO_LABEL = {"chua_doi_chieu_doc_lap": ("single", "unverified")}
LABEL_TO_STATE = {v: k for k, v in STATE_TO_LABEL.items()}


def basis_of(label_by):
    for prefix, basis in (("agent-", "model"), ("kit-author", "curated"), ("human-", "human"), ("rule-", "mechanical")):
        if label_by.startswith(prefix):
            return basis
    raise ValueError(f"cannot derive a basis from label_by={label_by!r}")


def migrate_case(case):
    """Return the case with `label` in place of `label_by` + `trang_thai_nhan`. Already-migrated cases are returned
    unchanged."""
    if "label" in case:
        return case
    by, old = case["label_by"], case["trang_thai_nhan"]
    if old not in STATE_TO_LABEL:
        raise ValueError(f"{case['id']}: unknown trang_thai_nhan {old!r}")
    state, status = STATE_TO_LABEL[old]
    label = {"basis": basis_of(by), "status": status, "verdict": "none", "label_state": state, "label_by": by,
             "agree": "1/1", "reviewers": [{"by": by, "role": "first", "blind": False}]}
    out = {}
    for k, v in case.items():
        if k == "label_by":
            out["label"] = label
        elif k != "trang_thai_nhan":
            out[k] = v
    return out


def unmigrate_case(case):
    """Inverse of `migrate_case`."""
    if "label" not in case:
        return case
    label = case["label"]
    old = LABEL_TO_STATE[(label["label_state"], label["status"])]
    out = {}
    for k, v in case.items():
        if k == "label":
            out["label_by"] = label["label_by"]
            out["trang_thai_nhan"] = old
        else:
            out[k] = v
    return out


def convert_file(path, fn=migrate_case, write=True):
    """Apply `fn` to every case of a JSONL file. Returns (cases, changed). Writes the file back when `write`."""
    with open(path, encoding="utf-8") as f:
        lines = [line for line in f.read().splitlines() if line.strip()]
    before = [json.loads(line) for line in lines]
    after = [fn(c) for c in before]
    changed = sum(1 for a, b in zip(before, after) if a != b)
    if write and changed:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for c in after:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return after, changed
