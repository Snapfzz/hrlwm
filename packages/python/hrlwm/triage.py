"""Triage with carry-over: judge a finding once, reuse the verdict while the evidence is unchanged.

Candidates are findings or gaps with a content-anchored id (`fid`) and a pattern key (`reason_code|source|target`).
A verdict is one of `real`, `misread` (the extractor or check was wrong), `intended` (the source or world says so on
purpose), `source_conflict` (sources disagree; both kept) or `undecidable`, and is recorded either for one instance
(`key_kind = instance`, `key = fid`) or for a pattern (`key_kind = pattern`, `key = pattern key`).

Each verdict stores the evidence it was given on:

* an instance verdict stores `anchor_sha256`, the hash of the normalised text the candidate rests on;
* a pattern verdict stores `evidence_sha256`, the hash of the definition of the reason code it judges.

`carry` takes this run's candidates and the verdicts of earlier runs and gives each candidate a state:

    carried     an instance verdict with the same fid and the same anchor, or a pattern verdict with the same key and
                the same definition hash; the verdict is reused and the row says where it came from
    expired     a verdict exists for the key but the evidence changed (the text moved under the same fid cannot happen,
                since the fid contains the anchor; an instance verdict can only expire when the anchor was stored
                differently, and a pattern verdict expires when the reason definition changed): back to unreviewed
    unreviewed  no verdict for it

An instance verdict wins over a pattern verdict. Carried rows are flagged for re-review by a deterministic sample
(`RESAMPLE` of them, chosen by a hash of the fid and the seed), so a wrong verdict cannot ride along forever.
Files are TSV (candidates, result) and JSONL (verdicts, appended to by `record`); the result has no timestamps.
"""
import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from .bind.gaps import read_gaps
from .ids import source_of
from .pack.hashing import sha256_bytes
from .schema import REASONS, SCHEMA

VERDICTS = [v for v in SCHEMA["verdict"] if v != "none"]
RESAMPLE = 0.05
CAND_COLUMNS = ["fid", "pattern_key", "reason_code", "subject_id", "anchor_sha256", "detail"]
OUT_COLUMNS = ["fid", "pattern_key", "reason_code", "state", "verdict", "carried_from", "resample"]


@dataclass(frozen=True)
class Candidate:
    fid: str
    pattern_key: str
    reason_code: str
    subject_id: str
    anchor_sha256: str
    detail: str = ""

    def row(self):
        return [getattr(self, c) for c in CAND_COLUMNS]


def definition_sha(reason_code):
    """Hash of the definition of a reason code; a pattern verdict is given against this."""
    r = REASONS[reason_code]
    return sha256_bytes(f"{r.code}|{r.family}|{r.stage}|{r.definition}".encode("utf-8"))


def pattern_key(reason_code, subject_id, target=""):
    return "|".join((reason_code, source_of(subject_id), target))


def candidates_from_gaps(paths):
    """Candidates for every gap row of the given gap tables; the anchor is the gap's `anchor_sha256`."""
    out = []
    for path in paths:
        for g in read_gaps(path):
            out.append(Candidate(g.gap_id, pattern_key(g.reason_code, g.subject_id), g.reason_code, g.subject_id,
                                 g.anchor_sha256, g.detail))
    return sorted(out, key=lambda c: (c.reason_code, c.subject_id, c.fid))


def write_candidates(path, cands):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(CAND_COLUMNS) + "\n")
        for c in cands:
            f.write("\t".join(x.replace("\t", " ").replace("\n", " ") for x in c.row()) + "\n")


def read_candidates(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if reader.fieldnames != CAND_COLUMNS:
            raise ValueError(f"{path}: header must be {CAND_COLUMNS}")
        return [Candidate(**r) for r in reader]


def read_verdicts(path):
    p = Path(path)
    if not p.is_file():
        return []
    out = []
    for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        v = json.loads(line)
        for k in ("key", "key_kind", "verdict", "by"):
            if not v.get(k):
                raise ValueError(f"{path}:{i}: verdict row without {k}")
        if v["verdict"] not in VERDICTS:
            raise ValueError(f"{path}:{i}: verdict {v['verdict']!r} is not one of {VERDICTS}")
        if v["key_kind"] not in ("instance", "pattern"):
            raise ValueError(f"{path}:{i}: key_kind {v['key_kind']!r}")
        out.append(v)
    return out


def _resampled(fid, seed):
    h = int(hashlib.sha256(f"{seed}|{fid}".encode("utf-8")).hexdigest()[:8], 16)
    return h / 0xFFFFFFFF < RESAMPLE


def carry(cands, verdicts, seed=0):
    """Rows (dicts with OUT_COLUMNS) for `cands`. Later verdicts of a key replace earlier ones."""
    inst, pat = {}, {}
    for v in verdicts:
        (inst if v["key_kind"] == "instance" else pat)[v["key"]] = v
    rows = []
    for c in cands:
        row = {"fid": c.fid, "pattern_key": c.pattern_key, "reason_code": c.reason_code, "state": "unreviewed",
               "verdict": "", "carried_from": "", "resample": "false"}
        v = inst.get(c.fid)
        if v is not None:
            if v.get("anchor_sha256") == c.anchor_sha256:
                row.update(state="carried", verdict=v["verdict"], carried_from="instance")
            else:
                row.update(state="expired")
        elif c.pattern_key in pat:
            pv = pat[c.pattern_key]
            if pv.get("evidence_sha256") == definition_sha(c.reason_code):
                row.update(state="carried", verdict=pv["verdict"], carried_from="pattern")
            else:
                row.update(state="expired")
        if row["state"] == "carried" and _resampled(c.fid, seed):
            row["resample"] = "true"
        rows.append(row)
    return rows


def write_result(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(OUT_COLUMNS) + "\n")
        for r in rows:
            f.write("\t".join(r[c] for c in OUT_COLUMNS) + "\n")


def summary(rows):
    out = {"candidates": len(rows), "carried": 0, "expired": 0, "unreviewed": 0, "resample": 0}
    by = {}
    for r in rows:
        out[r["state"]] += 1
        out["resample"] += r["resample"] == "true"
        if r["verdict"]:
            by[r["verdict"]] = by.get(r["verdict"], 0) + 1
    out["by_verdict"] = dict(sorted(by.items()))
    return out


def record(verdicts_path, cands, key, verdict, by, key_kind="instance", reviewer_id="", ts=None):
    """Append a verdict for an instance (`key` = fid) or a pattern (`key` = pattern key) and return the row."""
    if verdict not in VERDICTS:
        raise ValueError(f"verdict {verdict!r} is not one of {VERDICTS}")
    if key_kind == "instance":
        c = next((c for c in cands if c.fid == key), None)
        if c is None:
            raise ValueError(f"no candidate with fid {key}")
        row = {"key": key, "key_kind": "instance", "verdict": verdict, "reason_code": c.reason_code,
               "anchor_sha256": c.anchor_sha256}
    else:
        code = key.split("|", 1)[0]
        if code not in REASONS:
            raise ValueError(f"pattern key must start with a reason code, got {key!r}")
        row = {"key": key, "key_kind": "pattern", "verdict": verdict, "reason_code": code,
               "evidence_sha256": definition_sha(code)}
    row.update(by=by, reviewer_id=reviewer_id)
    if ts:
        row["ts"] = ts
    with open(verdicts_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return row
