"""Gaps as rows. Everything a stage drops, skips or cannot bind becomes a row with a reason code, so that the
count of each reason is a query over a file and the ledger identity `kept + dropped = total` can be checked.

Columns of a gap file (`gaps-<stage>.tsv`):

    gap_id        content-anchored id (`hrlwm.ids`, kind `gap`): subject = the source id (the part of `subject_id` before
                  the first `:`), anchor = hash of the normalised text, target empty, reason = `reason_code`; a copy of
                  identical text in the same source and reason is numbered `#2`, `#3` in the order of the sorted rows
    stage         `raw`, `quote`, `read` or `world` (see reasons.tsv)
    subject_id    location id of the thing, for a source line `<source>:<file>:<line>`
    source_ref    file and line under the pack's sources, `<path>:<line>`, or a table row id
    text_sha256   sha256 of the NFC text the gap is about
    reason_code   a code of reasons.tsv whose stage is the row's stage
    detail        free text, one line
    anchor_sha256 sha256 of the normalised text (`hrlwm.ids.anchor`): the part of the content id that a verdict is bound to

Rows are sorted by (stage, reason_code, subject_id, gap_id); the file has no timestamps, so the same input gives the
same bytes. The run id lives in the build manifest, not in the rows.
"""
import csv
import io
from collections import Counter
from dataclasses import dataclass

from ..ids import Allocator, anchor, fid, source_of
from ..pack.hashing import text_sha256
from ..schema import REASONS

COLUMNS = ["gap_id", "stage", "subject_id", "source_ref", "text_sha256", "reason_code", "detail", "anchor_sha256"]


@dataclass(frozen=True)
class Gap:
    gap_id: str
    stage: str
    subject_id: str
    source_ref: str
    text_sha256: str
    reason_code: str
    detail: str
    anchor_sha256: str = ""

    def row(self):
        return [getattr(self, c) for c in COLUMNS]


def _one_line(s):
    return " ".join(str(s).replace("\t", " ").replace("\r", " ").replace("\n", " ").split())


def make_gap(reason_code, subject_id, source_ref="", text="", detail=""):
    """Build a gap. The stage comes from the reason code, so a code cannot be filed under the wrong stage."""
    reason = REASONS[reason_code]
    if reason.stage not in ("raw", "quote", "read", "world"):
        raise ValueError(f"{reason_code} is a {reason.stage}-stage code, not a gap code")
    gid, _, _ = fid("gap", source_of(subject_id), text, "", reason_code)
    return Gap(gid, reason.stage, subject_id, source_ref, text_sha256(text), reason_code, _one_line(detail),
               anchor(text))


def sorted_gaps(gaps):
    return sorted(gaps, key=lambda g: (g.stage, g.reason_code, g.subject_id, g.gap_id))


def assign_ids(gaps):
    """Sorted gaps with their final ids: copies of identical text (same source, text and reason) are numbered in
    sorted order, and a 12-digit collision between different gaps raises `ids.Collision`."""
    alloc = Allocator()
    out = []
    for g in sorted_gaps(gaps):
        short, _ = alloc.add_anchored("gap", source_of(g.subject_id), g.anchor_sha256, "", g.reason_code)
        out.append(Gap(short, g.stage, g.subject_id, g.source_ref, g.text_sha256, g.reason_code, g.detail, g.anchor_sha256))
    return out


def write_gaps(path, gaps):
    """Write `gaps` sorted, with final ids (see `assign_ids`)."""
    gaps = assign_ids(gaps)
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
