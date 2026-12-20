"""Provisions: the facts of a world, each with a path id, a content-anchored id and a validity interval.

A provisions table is a TSV with the columns

    path         /world/<namespace>/<type>/<id>[/<attribute>[/<sub>]]   e.g. /world/dai-viet-1516-1631/person/macDangDung
    kind         person | place | object | custody | fact | claim      what relations may point at it
    valid_from   first point of time at which it holds (integer; years for a pack, story dates for a book)
    valid_to     last point at which it holds; empty = still holds
    known_from   the point from which it can be known; empty = valid_from (used by `knows`)
    value        what it says, one line
    forms        surface forms that mention it in prose, `;`-separated (used by the reading layer)
    source       where it comes from: a source locator `<path under sources/>:<line>`, `canon:<ref>`, or
                 `chapter:<file>#<scene>`
    quote        the exact words it rests on (may be empty for a curated table row)
    basis, status, label_state, label_by    the label block (governances/docs/labels.md)

The table is sorted by path; a provision's position in that order is the `pid` the Lean references carry. The content id
(`fid`, kind `provision`) is computed from the namespace, the normalised quote and value, and `type/attribute`; the path
is the readable id, the fid is what survives renaming a path.
"""
import csv
import hashlib
import re
from dataclasses import dataclass, field

from ..ids import fid
from ..schema import validate_row

COLUMNS = ["path", "kind", "valid_from", "valid_to", "known_from", "value", "forms", "source", "quote", "basis",
           "status", "label_state", "label_by"]
KINDS = ("person", "place", "object", "custody", "fact", "claim")
PATH_RE = re.compile(r"^/world/([a-z0-9][a-z0-9._-]*)/([a-z]+)/([A-Za-z0-9._-]+)(?:/([a-z]+)(?:/([A-Za-z0-9._-]+))?)?$")


@dataclass
class Provision:
    path: str
    kind: str
    valid_from: int
    valid_to: object  # int or None
    known_from: int
    value: str = ""
    forms: tuple = ()
    source: str = ""
    quote: str = ""
    basis: str = "curated"
    status: str = "confirmed"
    label_state: str = "single"
    label_by: str = "rule-curated"
    fid: str = field(default="")

    @property
    def namespace(self):
        return PATH_RE.match(self.path).group(1)

    def type_attr(self):
        m = PATH_RE.match(self.path)
        return "/".join(x for x in (m.group(2), m.group(4)) if x)

    def valid_at(self, t):
        return self.valid_from <= t and (self.valid_to is None or t <= self.valid_to)

    def compute_fid(self):
        span = f"{self.valid_from}..{'' if self.valid_to is None else self.valid_to}"
        self.fid = fid("provision", self.namespace, f"{self.quote}\n{self.value}\n{span}", self.type_attr())[0]
        return self.fid


def _int(s, what, path):
    try:
        return int(s)
    except ValueError:
        raise ValueError(f"{path}: {what} {s!r} is not an integer") from None


def problems_of(provs):
    """Structural problems of a provisions list (strings): path grammar, uniqueness, kind, interval, label block."""
    out, seen = [], set()
    for p in provs:
        if not PATH_RE.match(p.path):
            out.append(f"{p.path}: not a path of the form /world/<namespace>/<type>/<id>[/<attribute>]")
        if p.path in seen:
            out.append(f"{p.path}: duplicate path")
        seen.add(p.path)
        if p.kind not in KINDS:
            out.append(f"{p.path}: kind {p.kind!r} is not one of {KINDS}")
        if p.valid_to is not None and p.valid_to < p.valid_from:
            out.append(f"{p.path}: valid_to {p.valid_to} is before valid_from {p.valid_from}")
        row = {"kind": "claim", "layer": "pack" if "/" in p.source and not p.source.startswith(("canon:", "chapter:"))
               else "book", "basis": p.basis, "status": p.status, "label_state": p.label_state,
               "label_by": p.label_by}
        if p.basis == "model" and p.status == "confirmed" and p.label_state in ("unreviewed", "single"):
            pass  # validate_row reports it
        for pr in validate_row(row):
            if pr.field in ("kind", "layer", "basis", "status", "label_state", "label_by", "verdict"):
                out.append(f"{p.path}: {pr}")
        if p.kind == "claim" and not p.source:
            out.append(f"{p.path}: a claim needs a source")
    return out


def load_provisions(*paths):
    """Read one or more provisions tables, check them, sort by path and compute the fids."""
    provs = []
    for path in paths:
        with open(path, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
            if reader.fieldnames != COLUMNS:
                raise ValueError(f"{path}: header must be {COLUMNS}")
            for r in reader:
                vf = _int(r["valid_from"], "valid_from", r["path"])
                provs.append(Provision(
                    r["path"], r["kind"], vf, _int(r["valid_to"], "valid_to", r["path"]) if r["valid_to"] else None,
                    _int(r["known_from"], "known_from", r["path"]) if r["known_from"] else vf, r["value"],
                    tuple(x for x in r["forms"].split(";") if x), r["source"], r["quote"], r["basis"], r["status"],
                    r["label_state"], r["label_by"]))
    probs = problems_of(provs)
    if probs:
        raise ValueError("provisions table: " + "; ".join(probs[:10]))
    provs.sort(key=lambda p: p.path)
    for p in provs:
        p.compute_fid()
    return provs


def write_provisions(path, provs):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, escapechar="\\", lineterminator="\n")
        w.writerow(COLUMNS)
        for p in sorted(provs, key=lambda p: p.path):
            w.writerow([p.path, p.kind, p.valid_from, "" if p.valid_to is None else p.valid_to,
                        "" if p.known_from == p.valid_from else p.known_from, p.value, ";".join(p.forms), p.source,
                        p.quote, p.basis, p.status, p.label_state, p.label_by])


def provisions_digest(provs):
    h = hashlib.sha256()
    for p in provs:
        h.update(f"{p.path}\t{p.fid}\t{p.valid_from}\t{p.valid_to}\t{p.known_from}\n".encode("utf-8"))
    return h.hexdigest()
