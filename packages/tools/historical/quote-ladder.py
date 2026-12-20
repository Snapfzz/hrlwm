#!/usr/bin/env python3
"""Run the quote ladder over the quotes of a pack and report the distribution.

    python3 -I packages/tools/historical/quote-ladder.py [--pack ID] [--build-dir DIR] [--list-misses]

A quote is a source line cited by a locator plus the words said to occur in it. This tool reads every quote the pack
keeps next to a locator of the form `<path under sources/>:<line>`:

    chronicle claims   packages/formal/packs/<pack>/DaiViet/Chronicles.lean   `lc "<id>" "<source>" "<record id>" "<quote>"`;
                       the record id is resolved to a source line through records/records.tsv
    culture-catalog    culture/culture-catalog.tsv     columns nguon, trich
    goods, routes, tax-corvee   economy/*.tsv          columns nguon, trich
    chronicle proposal chronicles/proposal-v9.tsv      columns ban_ghi_ma (record id), trich

and runs `hrlwm.bind.quotes.find` on the cited line (exact, normalised, variant_folded, not_found). Quotes in
geography/travel-days.tsv and in the evidence statements of Evidence.lean have a prose locator and are not covered.
A row with a locator and no quote is `none_given`. A quote whose file or line does not exist is a `locator_missing` gap;
a quote that no rung finds is a `quote_not_found` gap.

Output, in <build-dir> (default build/<pack>/; build output, not pack data):
    quote-ladder.tsv     one row per quote: table, row_id, src_file, src_line, quote_sha256, quote_match, norm_id
    gaps-quotes.tsv      gap rows for locator_missing and quote_not_found
    quote-summary.json   distribution overall and per table
Exit 1 when a quote is `not_found` or its locator is missing (the numbers are printed either way).
"""
import argparse
import csv
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "packages/python"))
from hrlwm.bind.gaps import counts_by_reason, make_gap, write_gaps  # noqa: E402
from hrlwm.bind.quotes import RUNGS, distribution, find  # noqa: E402
from hrlwm import ids  # noqa: E402
from hrlwm.pack.hashing import text_sha256  # noqa: E402

LC_RE = re.compile(r'\blc\s+"([^"]+)"\s+"([^"]+)"\s+"([^"]+)"\s+"([^"]*)"')
LOC_RE = re.compile(r"^(.+):(\d+)$")
TABLES = [("culture-catalog", "culture/culture-catalog.tsv", "ma", "nguon", "trich"),
          ("goods", "economy/goods.tsv", "id", "nguon", "trich"),
          ("routes", "economy/routes.tsv", "id", "nguon", "trich"),
          ("tax-corvee", "economy/tax-corvee.tsv", "id", "nguon", "trich"),
          ("chronicle-proposal", "chronicles/proposal-v9.tsv", "id", "ban_ghi_ma", "trich")]


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def collect(pack_dir, lean_file, records):
    """Yield (table, row_id, locator, quote). `records` maps a record id to its `tep` and `dong`."""
    with open(lean_file, encoding="utf-8") as f:
        text = f.read()
    # Only the data list: `def loiChep : List LoiChep := [` up to its closing `]` at the start of a line. Examples
    # further down also call `lc` with made-up ids.
    start = text.index("def loiChep : List LoiChep := [")
    block = text[start:text.index("\n]", start)]
    if True:
        for rid, _src, rec, quote in LC_RE.findall(block):
            yield "chronicle-claims", rid, rec, quote
    for table, rel, id_col, loc_col, q_col in TABLES:
        for row in read_tsv(os.path.join(pack_dir, rel)):
            yield table, row[id_col], row[loc_col], row[q_col]


def resolve(locator, records):
    """(path under sources/, line) from `<path>:<line>` or from a record id; None if neither form fits."""
    if locator in records:
        return records[locator]
    m = LOC_RE.match(locator)
    return (m.group(1), int(m.group(2))) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", default="dai-viet-1516-1631")
    ap.add_argument("--build-dir")
    ap.add_argument("--list-misses", action="store_true", help="print each quote that is not found")
    a = ap.parse_args()
    pack_dir = os.path.join(REPO, "packs", a.pack)
    build_dir = os.path.abspath(a.build_dir or os.path.join(REPO, "build", a.pack))
    lean_file = os.path.join(REPO, "packages/formal", "packs", a.pack, "DaiViet", "Chronicles.lean")
    records = {r["ma"]: (r["tep"], int(r["dong"])) for r in read_tsv(os.path.join(pack_dir, "records", "records.tsv"))}

    cache = {}

    def lines_of(path):
        if path not in cache:
            p = os.path.join(pack_dir, "sources", path)
            cache[path] = open(p, "rb").read().decode("utf-8").split("\n") if os.path.isfile(p) else None
        return cache[path]

    rows, gaps = [], []
    quotes_by_row = {}
    for table, rid, locator, quote in collect(pack_dir, lean_file, records):
        quotes_by_row[(table, rid)] = quote
        subject = "%s:%s" % (table, rid)
        if not quote.strip():
            rows.append((table, rid, "", "", "", "none_given", ""))
            continue
        where = resolve(locator, records)
        lines = lines_of(where[0]) if where else None
        if where is None or lines is None or not (1 <= where[1] <= len(lines)):
            gaps.append(make_gap("locator_missing", subject, locator, quote, "locator does not name an existing source line"))
            rows.append((table, rid, where[0] if where else "", where[1] if where else "", text_sha256(quote), "not_found", ""))
            continue
        m = find(quote, lines[where[1] - 1])
        rows.append((table, rid, where[0], where[1], text_sha256(quote), m.kind, m.norm_id))
        if m.kind == "not_found":
            gaps.append(make_gap("quote_not_found", subject, "%s:%d" % where, quote, "no rung of the ladder matches"))
            if a.list_misses:
                print("MISS %s %s:%d  %r" % (subject, where[0], where[1], quote))

    os.makedirs(build_dir, exist_ok=True)
    with open(os.path.join(build_dir, "quote-ladder.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(["table", "row_id", "src_file", "src_line", "quote_sha256", "quote_match", "norm_id"]) + "\n")
        for r in sorted(rows, key=lambda r: (r[0], r[1])):
            f.write("\t".join(str(x) for x in r) + "\n")
    # Content-anchored ids of the claims that carry a quote (rows without a quote have nothing to anchor on).
    # subject = the table, anchor = the quote, target = the source group the cited file sits in.
    alloc = ids.Allocator()
    with open(os.path.join(build_dir, "fids-claims.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("table\trow_id\tfid\n")
        for r in sorted(rows, key=lambda r: (r[0], r[1])):
            if r[5] != "none_given":
                f.write("%s\t%s\t%s\n" % (r[0], r[1], alloc.add("claim", r[0], quotes_by_row[(r[0], r[1])],
                                                              (r[2].split("/")[0] if r[2] else ""))[0]))
    write_gaps(os.path.join(build_dir, "gaps-quotes.tsv"), gaps)
    tables = sorted({r[0] for r in rows})
    summary = {"stage": "quote", "quotes": sum(1 for r in rows if r[5] != "none_given"), "rows": len(rows),
               "distribution": distribution(r[5] for r in rows),
               "per_table": {t: distribution(r[5] for r in rows if r[0] == t) for t in tables},
               "gaps": len(gaps), "gaps_by_reason": counts_by_reason(gaps)}
    with open(os.path.join(build_dir, "quote-summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")

    print("== Quote ladder, pack %s: %d rows, %d with a quote" % (a.pack, len(rows), summary["quotes"]))
    print("%-20s" % "table" + "".join("%16s" % k for k in RUNGS + ("none_given",)))
    for t in tables + ["TOTAL"]:
        d = summary["distribution"] if t == "TOTAL" else summary["per_table"][t]
        print("%-20s" % t + "".join("%16d" % d[k] for k in RUNGS + ("none_given",)))
    print("gaps: %d (%s) -> %s" % (len(gaps), ", ".join("%s=%d" % kv for kv in counts_by_reason(gaps).items()) or "none",
                                   os.path.join(build_dir, "gaps-quotes.tsv")))
    sys.exit(1 if gaps else 0)


if __name__ == "__main__":
    main()
