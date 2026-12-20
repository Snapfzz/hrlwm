"""The quote ladder: does a quote occur in the line it is cited from, and by which rung?

Rungs, tried in order; the first that matches names the bucket (`quote_match` in governances/docs/labels.md):

    exact           the quote is a verbatim substring of the line
    normalised      equal after Unicode NFC and dropping spaces, punctuation, symbols and control characters
                    (so the braces and bars of wiki markup go, but letters, digits, ideographs and the words
                    inside markup stay)
    variant_folded  equal after also folding the character variants listed in `variant-fold.tsv`
                    (for example traditional and simplified forms of one character)
    not_found       none of the above

A quote with no text is `none_given`; it is not a miss. The ladder checks that words occur; it does not check
that they support a claim, and it never touches a translation or gloss.
"""
import csv
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

RUNGS = ("exact", "normalised", "variant_folded", "not_found")
NORM_IDS = {"exact": "", "normalised": "nfc+strip", "variant_folded": "nfc+strip+variant-fold", "not_found": "",
            "none_given": ""}
FOLD_PATH = Path(__file__).with_name("variant-fold.tsv")


def load_fold(path=FOLD_PATH):
    """`variant-fold.tsv`: columns `variant`, `canonical`, `note`. One character to one character."""
    table = {}
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if reader.fieldnames != ["variant", "canonical", "note"]:
            raise ValueError(f"{path}: header must be variant, canonical, note")
        for row in reader:
            v, c = row["variant"], row["canonical"]
            if len(v) != 1 or len(c) != 1 or v == c:
                raise ValueError(f"{path}: bad pair {v!r} -> {c!r}")
            if v in table and table[v] != c:
                raise ValueError(f"{path}: {v!r} folds to two characters")
            table[v] = c
    for v, c in table.items():
        if c in table:
            raise ValueError(f"{path}: {c!r} is both a canonical form and a variant (chains are not allowed)")
    return table


FOLD = load_fold()


def normalise(text):
    """NFC, then drop every character that is a separator, punctuation, symbol or control (categories Z*, P*, S*, C*)."""
    text = unicodedata.normalize("NFC", text)
    return "".join(ch for ch in text if unicodedata.category(ch)[0] not in "ZPSC")


def fold(text, table=None):
    table = FOLD if table is None else table
    return "".join(table.get(ch, ch) for ch in text)


@dataclass(frozen=True)
class Match:
    kind: str
    start: int = -1   # offsets in the NFC form of the line; set for `exact` only
    end: int = -1

    @property
    def norm_id(self):
        return NORM_IDS[self.kind]


def find(quote, line, table=None):
    """Run the ladder for one quote against one line."""
    if not quote.strip():
        return Match("none_given")
    q, u = unicodedata.normalize("NFC", quote), unicodedata.normalize("NFC", line)
    i = u.find(q)
    if i >= 0:
        return Match("exact", i, i + len(q))
    nq, nu = normalise(q), normalise(u)
    if nq and nq in nu:
        return Match("normalised")
    fq, fu = fold(nq, table), fold(nu, table)
    if fq and fq in fu:
        return Match("variant_folded")
    return Match("not_found")


def distribution(kinds):
    """Counts per bucket, including empty ones, in ladder order."""
    c = Counter(kinds)
    out = {k: c.get(k, 0) for k in RUNGS + ("none_given",)}
    unknown = set(c) - set(out)
    if unknown:
        raise ValueError(f"unknown quote_match values: {sorted(unknown)}")
    return out
