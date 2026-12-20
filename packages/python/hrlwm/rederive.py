"""Diff the Rust re-derivation of the raw layer against the Python one, record by record, with named buckets.

`hrlwm rederive` runs `hrlwm-rederive derive` (packages/rederive) over the pack's `sources/`, then compares its records
with the pack's `records/records.tsv` (made by packages/tools/historical/build-records.py) and the line ledger with
`build/<pack>/raw-summary.json`. Every record falls in exactly one bucket, chosen by the first rule that applies:

    match                    all thirteen columns equal
    missing_in_rust          the record id is only in the Python table
    missing_in_python        the record id is only in the Rust table
    text_differs             `van` differs (the line text after control characters are removed)
    sha1_differs             the sha1 of the line differs
    year_differs             both have a year and the years differ
    rust_year_missing        Python has a year, Rust has none
    python_year_missing      Rust has a year, Python has none
    kind_differs             kieu_muc differs
    year_source_differs      nam_nguon differs
    tier_differs             tang differs
    dinh_viet_differs        the Dai Viet score differs
    type_differs             loai differs
    other_differs            any other column (ids, file, line number) differs

Exit status 0 only when every record is `match` and the ledgers agree. The two derivations share the era table
(packages/tools/historical/eras.tsv) and nothing else; a difference is therefore a finding about one of the two programs, to be
settled by reading the source line in the diff file, not by changing the table to fit.
"""
import csv
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

HEADER = ["ma", "nguon", "tep", "dong", "nam_tu", "nam_den", "kieu_muc", "tang", "van", "sha1", "dinh_viet", "nam_nguon", "loai"]
BUCKETS = ("match", "missing_in_rust", "missing_in_python", "text_differs", "sha1_differs", "year_differs", "rust_year_missing",
           "python_year_missing", "kind_differs", "year_source_differs", "tier_differs", "dinh_viet_differs", "type_differs",
           "other_differs")


def read_table(path):
    out = {}
    order = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        head = next(reader)
        if head != HEADER:
            raise ValueError(f"{path}: unexpected header {head}")
        for row in reader:
            if row[0] in out:
                raise ValueError(f"{path}: duplicate record id {row[0]}")
            out[row[0]] = row
            order.append(row[0])
    return out, order


def bucket(py, rs):
    c = {name: i for i, name in enumerate(HEADER)}
    if py == rs:
        return "match"
    if py[c["van"]] != rs[c["van"]]:
        return "text_differs"
    if py[c["sha1"]] != rs[c["sha1"]]:
        return "sha1_differs"
    py_y, rs_y = py[c["nam_tu"]], rs[c["nam_tu"]]
    if py_y != rs_y:
        if py_y and not rs_y:
            return "rust_year_missing"
        if rs_y and not py_y:
            return "python_year_missing"
        return "year_differs"
    for col, name in (("kieu_muc", "kind_differs"), ("nam_nguon", "year_source_differs"), ("tang", "tier_differs"),
                      ("dinh_viet", "dinh_viet_differs"), ("loai", "type_differs")):
        if py[c[col]] != rs[c[col]]:
            return name
    return "other_differs"


def compare(py_rows, py_order, rs_rows, rs_order):
    """-> (Counter of buckets, list of (bucket, id, python row or None, rust row or None) for every non-match)."""
    counts, diffs = Counter(), []
    for ma in py_order:
        if ma not in rs_rows:
            counts["missing_in_rust"] += 1
            diffs.append(("missing_in_rust", ma, py_rows[ma], None))
            continue
        b = bucket(py_rows[ma], rs_rows[ma])
        counts[b] += 1
        if b != "match":
            diffs.append((b, ma, py_rows[ma], rs_rows[ma]))
    for ma in rs_order:
        if ma not in py_rows:
            counts["missing_in_python"] += 1
            diffs.append(("missing_in_python", ma, None, rs_rows[ma]))
    return counts, diffs


def find_binary(root):
    env = os.environ.get("HRLWM_REDERIVE")
    if env:
        return env
    exe = Path(root) / "target" / "release" / "hrlwm-rederive"
    subprocess.run(["cargo", "build", "--release", "-q", "-p", "hrlwm-rederive"], cwd=root, check=True)
    return str(exe)


def run(root, pack, binary=None, out_dir=None):
    root = Path(root)
    pack_dir = root / "packs" / pack
    build = Path(out_dir) if out_dir else root / "build" / pack / "rederive"
    build.mkdir(parents=True, exist_ok=True)
    rs_tsv, ledger = build / "records.tsv", build / "ledger.json"
    subprocess.run([binary or find_binary(root), "derive", "--sources", str(pack_dir / "sources"), "--eras",
                    str(root / "packages/tools" / "historical" / "eras.tsv"), "--out", str(rs_tsv), "--ledger", str(ledger)],
                   check=True, stdout=subprocess.DEVNULL)
    py_rows, py_order = read_table(pack_dir / "records" / "records.tsv")
    rs_rows, rs_order = read_table(rs_tsv)
    counts, diffs = compare(py_rows, py_order, rs_rows, rs_order)
    with open(build / "diff.tsv", "w", encoding="utf-8", newline="\n") as f:
        f.write("bucket\tma\tpython_year\trust_year\tpython_kind\trust_kind\tline\n")
        for b, ma, p, r in diffs:
            f.write("\t".join([b, ma, (p or [""] * 13)[4], (r or [""] * 13)[4], (p or [""] * 13)[6], (r or [""] * 13)[6],
                               ((p or r)[8][:80])]) + "\n")
    rust_ledger = json.loads(ledger.read_text())
    summary_path = root / "build" / pack / "raw-summary.json"
    ledger_ok = None
    if summary_path.is_file():
        py_ledger = json.loads(summary_path.read_text())["ledger"]
        want = {"lines_total": py_ledger["lines_total"], "records": py_ledger["records"], "blank_line": py_ledger["blank_line"],
                "table_headers": py_ledger["table_headers"]}
        got = {k: rust_ledger[k] for k in want}
        ledger_ok = want == got
    summary = {"python_records": len(py_order), "rust_records": len(rs_order),
               "buckets": {b: counts.get(b, 0) for b in BUCKETS}, "ledger_equal": ledger_ok, "rust_ledger": rust_ledger}
    (build / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    summary["ok"] = counts.get("match", 0) == len(py_order) == len(rs_order) and ledger_ok is not False
    return summary
