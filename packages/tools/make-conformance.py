#!/usr/bin/env python3
"""Write conformance/{sha256,norm,span,fid}.tsv from the Python reference implementations.

Inputs are listed here as code points (and ASCII), so the vectors never depend on an editor's normalisation. Run it, read
the diff, commit. The expected columns come from Python; the Rust crate (`cargo test -p hrlwm-rederive`) and the Python
tests re-check every row, so a change in either side shows up as a failing vector, not as a silent drift.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "packages/python"))
from hrlwm import ids  # noqa: E402
from hrlwm.bind import quotes  # noqa: E402

OUT = ROOT / "benchmarks/conformance"


def cp(s):
    return " ".join("%04X" % ord(c) for c in s)


def write(name, header, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(header) + "\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")


SHA_INPUTS = [("empty", b""), ("abc", b"abc"), ("one block edge 55", b"a" * 55), ("padding spills 56", b"a" * 56),
              ("exactly one block 64", b"a" * 64), ("two blocks 120", b"a" * 120), ("million-ish 1000", b"a" * 1000),
              ("utf-8 vietnamese", "Ngô Quyền".encode()), ("utf-8 han", "安南".encode()),
              ("nul bytes", b"\x00\x00\x00"), ("all byte values", bytes(range(256))),
              ("newline", b"line one\nline two\n")]

NORM_INPUTS = [
    ("ascii words", "Hello, world!"), ("braces and bars", "{{annotate|甲子}}"), ("nfd to nfc", "ế"),
    ("precomposed stays", "ế"), ("fullwidth punctuation", "一，二。三"), ("ideographic space", "a　b"),
    ("symbols dropped", "a+b=c<d>"), ("currency and math", "$5 × 3"), ("control chars", "a\x00b\x1fc\x7fd"),
    ("tab and newline", "a\tb\nc"), ("digits kept", "1285 乙酉"), ("empty", ""), ("only punctuation", "…，。"),
    ("markup heading", "=={{YL|嘉靖二十年}}=="), ("combining dot below", "ộ"),
    ("zero width space", "a​b"), ("quotes", "“quoted” ‘x’"), ("hangul", "한글, 문장"),
]

SPAN_CASES = [
    ("exact ascii", "red fox", "the red fox ran"), ("exact han", "乙酉", "乙酉，益稷"), ("empty quote", "", "any line"),
    ("blank quote", "   ", "any line"), ("normalised markup", "癸卯", "{{annotate|癸卯}}，帝"),
    ("normalised punctuation", "one two", "one, two."), ("normalised across markup", "癸卯帝", "{{annotate|癸卯}}，帝"), ("nfd quote nfc line", "ê", "ê"),
    ("variant fold", "淸", "大清"), ("variant fold two", "国", "大國"), ("not found", "xyz", "abc"),
    ("quote only punctuation", "...", "a line"), ("exact at end", "end", "the end"), ("exact at start", "the", "the end"),
    ("exact repeated", "ab", "ab ab"), ("nfc offsets", "b", "éb"), ("han exact offset", "年", "甲子年"),
]

FID_CASES = [
    ("record plain", "record", "toan-thu", "Ngô Quyền xưng vương", "", ""),
    ("record markup same words", "record", "toan-thu", "{{annotate|Ngô Quyền}} xưng vương", "", ""),
    ("claim with target", "claim", "loi-chep", "安南", "fid:abc", ""),
    ("gap with reason", "gap", "raw", "", "", "blank_line"),
    ("provision", "provision", "demo", "Bao drowned at the harbour", "", ""),
    ("finding", "finding", "check", "year range inverted", "claim-1", "year_range_inverted"),
    ("empty text", "record", "x", "", "", ""),
    ("han text", "name", "catalog", "黎利", "", ""),
]


def main():
    write("sha256.tsv", ["name", "input_hex", "sha256", "expect"],
          [(n, b.hex(), hashlib.sha256(b).hexdigest(), "same") for n, b in SHA_INPUTS])
    write("norm.tsv", ["name", "input_cp", "expected_cp", "expect"],
          [(n, cp(s), cp(quotes.normalise(s)), "same") for n, s in NORM_INPUTS])
    rows = []
    for n, q, line in SPAN_CASES:
        m = quotes.find(q, line)
        rows.append((n, cp(q), cp(line), m.kind, m.start if m.start >= 0 else "", m.end if m.end >= 0 else "", "same"))
    write("span.tsv", ["name", "quote_cp", "line_cp", "kind", "start", "end", "expect"], rows)
    rows = []
    for n, kind, subject, text, target, reason in FID_CASES:
        f12, full, canon = ids.fid(kind, subject, text, target, reason)
        rows.append((n, kind, subject, cp(text), target, reason, ids.anchor(text), f12, full, "same"))
    write("fid.tsv", ["name", "kind", "subject", "text_cp", "target", "reason", "anchor_sha256", "fid", "sha256", "expect"], rows)


if __name__ == "__main__":
    main()
