"""Gaps as rows. Everything a stage drops, skips or cannot bind becomes a row with a reason code, so that the
count of each reason is a query over a file and the ledger identity `kept + dropped = total` can be checked.

Columns of a gap file (`gaps-<stage>.tsv`):

    gap_id        first 12 hex of the content-anchored id (kind `gap`)
    stage         `raw` or `quote` (see reasons.tsv)
    subject_id    location id of the thing, for a source line `<source>:<file>:<line>`
    source_ref    file and line under the pack's sources, `<path>:<line>`, or a table row id
    text_sha256   sha256 of the NFC text the gap is about
    reason_code   a code of reasons.tsv whose stage is the row's stage
    detail        free text, one line

Rows are sorted by (stage, reason_code, subject_id, gap_id); the file has no timestamps, so the same input gives the
same bytes. The run id lives in the build manifest, not in the rows.
"""
import csv
import io
from collections import Counter
from dataclasses import dataclass

from ..pack.hashing import finding_id, text_sha256
from ..schema import REASONS

COLUMNS = ["gap_id", "stage", "subject_id", "source_ref", "text_sha256", "reason_code", "detail"]


@dataclass(frozen=True)
class Gap:
    gap_id: str
    stage: str
    subject_id: str
    source_ref: str
    text_sha256: str
    reason_code: str
    detail: str

    def row(self):
        return [getattr(self, c) for c in COLUMNS]


def _one_line(s):
    return " ".join(str(s).replace("\t", " ").replace("\r", " ").replace("\n", " ").split())


def make_gap(reason_code, subject_id, source_ref="", text="", detail=""):
    """Build a gap. The stage comes from the reason code, so a code cannot be filed under the wrong stage."""
    reason = REASONS[reason_code]
    if reason.stage not in ("raw", "quote"):
        raise ValueError(f"{reason_code} is a {reason.stage}-stage code, not a gap code")
    sha = text_sha256(text)
    gid, _ = finding_id("gap", subject_id, sha, "", reason_code)
    return Gap(gid, reason.stage, subject_id, source_ref, sha, reason_code, _one_line(detail))


def sorted_gaps(gaps):
    return sorted(gaps, key=lambda g: (g.stage, g.reason_code, g.subject_id, g.gap_id))


def write_gaps(path, gaps):
    """Write `gaps` sorted. Refuses two rows with the same id (same reason, subject and text)."""
    gaps = sorted_gaps(gaps)
    ids = Counter(g.gap_id for g in gaps)
    dup = [i for i, n in ids.items() if n > 1]
    if dup:
        raise ValueError(f"duplicate gap ids, for example {dup[0]}")
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar="\\", lineterminator="\n")
    w.writerow(COLUMNS)
    for g in gaps:
        w.writerow(g.row())
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(buf.getvalue())
    return len(gaps)


def read_gaps(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar="\\")
        header = next(reader)
        if header != COLUMNS:
            raise ValueError(f"{path}: header must be {COLUMNS}")
        return [Gap(*row) for row in reader]


def counts_by_reason(gaps):
    c = Counter(g.reason_code for g in gaps)
    return dict(sorted(c.items()))


def check_gaps(gaps):
    """Problems (list of strings) in a gap table: unknown reason, stage that does not match the reason, bad hash."""
    out = []
    for g in gaps:
        r = REASONS.get(g.reason_code)
        if r is None:
            out.append(f"{g.gap_id}: unknown reason_code {g.reason_code!r}")
        elif r.stage != g.stage:
            out.append(f"{g.gap_id}: reason {g.reason_code} belongs to stage {r.stage}, row says {g.stage}")
        if len(g.text_sha256) != 64:
            out.append(f"{g.gap_id}: text_sha256 is not 64 hex digits")
    return out
