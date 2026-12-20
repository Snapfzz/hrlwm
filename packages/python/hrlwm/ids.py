"""Content-anchored ids (`fid`) for records, claims, findings and gaps.

An id answers "is this the same thing as in the last run?" without asking where it sits. It is the first 12 hex digits
of a sha256 over the canonical string

    fid1/<norm>|<kind>|<subject>|<anchor>|<target>|<reason>

where

    kind     what is identified: record, claim, finding, gap, name, case
    subject  a stable owner of the thing, normally the source id (`toan-thu`), never a file path or a line number
    anchor   sha256 (hex) of the normalised text the thing rests on: the line for a record, the quote for a claim
    target   what the thing points at, when that is part of its identity (another fid, a table name); may be empty
    reason   the reason code for a finding or a gap; empty otherwise
    norm     the version of the text normalisation (`NORM`), so an id made under an older normalisation can still be
             told apart from one made under the current one

Text is normalised by `hrlwm.bind.quotes.normalise` (NFC, then dropping separators, punctuation, symbols and control
characters), so re-flowing whitespace or markup around the same words keeps the id, while changing a word changes it.
A different line number, file name or parser version does not change it. Model output order never enters an id.

Two things can share one canonical string (the same line twice in one source). The allocator numbers the second and later
ones, `target + "#2"`, `"#3"`, in the order they are added; that order is the only position-dependent part and it only
orders copies of identical text. Two different canonical strings that share 12 hex digits are a `Collision` and stop
the build.

The canonical string, the anchor and the full hash are fixed by `benchmarks/conformance/fid.tsv`, which the Python, Rust and tests
run.
"""
from .bind.quotes import normalise
from .pack.hashing import sha256_bytes

SCHEME = "fid1"
NORM = "n1"
SEP = "|"
KINDS = ("record", "claim", "finding", "gap", "name", "case", "provision")


class Collision(ValueError):
    """Two different canonical strings gave the same 12-digit id."""


def anchor(text):
    """sha256 (hex) of the normalised text."""
    return sha256_bytes(normalise(text).encode("utf-8"))


def canonical(kind, subject, anchor_sha, target="", reason="", norm=NORM):
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    parts = (kind, subject, anchor_sha, target, reason)
    for p in parts:
        if SEP in p:
            raise ValueError(f"id field contains {SEP!r}: {p!r}")
    return f"{SCHEME}/{norm}{SEP}" + SEP.join(parts)


def fid(kind, subject, text, target="", reason="", norm=NORM):
    """(12 hex, 64 hex, canonical string) for a thing that rests on `text`."""
    c = canonical(kind, subject, anchor(text), target, reason, norm)
    full = sha256_bytes(c.encode("utf-8"))
    return full[:12], full, c


def source_of(subject_id):
    """The source part of a location id such as `toan-thu:本紀.txt:428` or of a stage subject such as `goods:g1`."""
    return subject_id.split(":", 1)[0]


class Allocator:
    """Hands out ids for a whole table: numbers copies of identical text and refuses a 12-digit collision."""

    def __init__(self, norm=NORM):
        self.norm = norm
        self._seen = {}      # canonical -> number of copies so far
        self._by_id = {}     # 12 hex -> canonical

    def add(self, kind, subject, text, target="", reason=""):
        return self.add_anchored(kind, subject, anchor(text), target, reason)

    def add_anchored(self, kind, subject, anchor_sha, target="", reason=""):
        """Like `add` for a thing whose anchor hash is already known."""
        base = canonical(kind, subject, anchor_sha, target, reason, self.norm)
        n = self._seen.get(base, 0) + 1
        self._seen[base] = n
        c = base if n == 1 else canonical(kind, subject, anchor_sha, f"{target}#{n}", reason, self.norm)
        full = sha256_bytes(c.encode("utf-8"))
        short = full[:12]
        other = self._by_id.setdefault(short, c)
        if other != c:
            raise Collision(f"{short}: {other!r} and {c!r}")
        return short, full

    def __len__(self):
        return len(self._by_id)
