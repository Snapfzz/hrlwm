"""Export tables, their columns and types, and the writers.

One definition per table drives the TSV files, the SQLite database, `schema.json` and `SCHEMA.md`, so the documents cannot
drift from the data. Output is deterministic: rows sorted by the table's key, text in NFC, `\\n` line endings, tabs and
newlines inside a cell replaced by a space, integers without padding, no floats anywhere, no timestamps. The SQLite file
is written in one transaction, in key order, with the journal off, and is byte-identical across runs (a test checks it).

Not exported: parquet. It needs `pyarrow` (a binary dependency of tens of megabytes) and the project's SDK has no
dependencies; TSV and SQLite open in every analysis tool, and `schema.json` carries the types for anyone who wants to
convert. Add a writer here if a dependency is accepted.
"""
import csv
import json
import sqlite3
import unicodedata
from pathlib import Path

SCHEMA_VERSION = 1
TYPES = ("text", "int", "hex")

# source column -> exported column for the raw layer (the Vietnamese names are the pack's; both are documented)
RECORD_COLUMNS = [("ma", "id", "text", "location id `<source>:<file>:<line>`"),
                  ("fid", "fid", "hex", "content-anchored id (governances/docs/labels.md), 12 hex digits"),
                  ("nguon", "src_id", "text", "source group"),
                  ("tep", "src_file", "text", "path under `sources/`"),
                  ("dong", "src_line", "int", "line number, from 1"),
                  ("nam_tu", "year_from", "int", "first year, empty if none"),
                  ("nam_den", "year_to", "int", "last year, empty if none"),
                  ("kieu_muc", "year_kind", "text", "how the year was found"),
                  ("tang", "tier", "text", "`loiViet` or `khuVuc`"),
                  ("van", "text", "text", "the line"),
                  ("sha1", "sha1", "hex", "sha1 of the line's bytes, 40 hex digits"),
                  ("dinh_viet", "dai_viet_score", "int", "0, 1 or 2: weak or strong Đại Việt keywords"),
                  ("nam_nguon", "year_basis", "text", "`tu_co`, `thua_ke` or `rong`"),
                  ("loai", "line_class", "text", "`markup`, `ngan` or `noi_dung`")]
GAP_COLUMNS = [("gap_id", "gap_id", "hex", "content-anchored id of the gap"),
               ("stage", "stage", "text", "`raw`, `quote`, `read` or `world`"),
               ("subject_id", "subject_id", "text", "location id of the subject"),
               ("source_ref", "source_ref", "text", "file and line, or table row"),
               ("text_sha256", "text_sha256", "hex", "sha256 of the NFC text"),
               ("reason_code", "reason_code", "text", "a code of `packages/python/hrlwm/schema/reasons.tsv`"),
               ("detail", "detail", "text", "free text, one line"),
               ("anchor_sha256", "anchor_sha256", "hex", "sha256 of the normalised text")]
QUOTE_COLUMNS = [("table", "table", "text", "the pack table the quote comes from"),
                 ("row_id", "row_id", "text", "row id in that table"),
                 ("fid", "fid", "hex", "content-anchored id of the claim, empty without a quote"),
                 ("src_file", "src_file", "text", "path under `sources/`"),
                 ("src_line", "src_line", "int", "line number"),
                 ("quote_sha256", "quote_sha256", "hex", "sha256 of the NFC quote"),
                 ("quote_match", "quote_match", "text", "`exact`, `normalised`, `variant_folded`, `not_found`, `none_given`"),
                 ("norm_id", "norm_id", "text", "which normalisation matched")]
PROVISION_COLUMNS = [("path", "path", "text", "/world/<namespace>/<type>/<id>[/<attribute>]"),
                     ("fid", "fid", "hex", "content-anchored id"),
                     ("kind", "kind", "text", "person, place, object, custody, fact or claim"),
                     ("valid_from", "valid_from", "int", "first point of time at which it holds"),
                     ("valid_to", "valid_to", "int", "last point; empty = still holds"),
                     ("known_from", "known_from", "int", "point from which it can be known"),
                     ("value", "value", "text", "what it says"),
                     ("source", "source", "text", "source locator or canon reference"),
                     ("quote", "quote", "text", "exact words, may be empty"),
                     ("basis", "basis", "text", "label basis"),
                     ("status", "status", "text", "label status"),
                     ("label_state", "label_state", "text", "label state")]

TABLES = {
    "records": {"columns": RECORD_COLUMNS, "key": ["id"], "about": "the raw layer: one row per non-blank source line"},
    "gaps": {"columns": GAP_COLUMNS, "key": ["gap_id"], "about": "everything a stage dropped or could not bind, with its reason"},
    "quotes": {"columns": QUOTE_COLUMNS, "key": ["table", "row_id"], "about": "the quote ladder result for every quote the pack keeps"},
    "provisions": {"columns": PROVISION_COLUMNS, "key": ["path"], "about": "the pack's people and chronicle claims as provisions with validity"},
}


def _cell(v):
    return unicodedata.normalize("NFC", str(v)).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def load(repo, pack):
    """The rows of every table, from the pack data and the build outputs."""
    repo = Path(repo)
    build = repo / "build" / pack
    fids = {r["ma"]: r["fid"] for r in read_tsv(build / "fids-records.tsv")}
    records = []
    for r in read_tsv(repo / "packs" / pack / "records" / "records.tsv"):
        r["fid"] = fids[r["ma"]]
        records.append(r)
    gaps = [r for name in ("gaps-raw.tsv", "gaps-quotes.tsv") for r in read_tsv(build / name)]
    qf = {(r["table"], r["row_id"]): r["fid"] for r in read_tsv(build / "fids-claims.tsv")}
    quotes = []
    for r in read_tsv(build / "quote-ladder.tsv"):
        r["fid"] = qf.get((r["table"], r["row_id"]), "")
        quotes.append(r)
    from ..world import run as wrun
    provs, _ = wrun.check_pack(repo, pack)
    provisions = [{"path": p.path, "fid": p.fid, "kind": p.kind, "valid_from": p.valid_from,
                   "valid_to": "" if p.valid_to is None else p.valid_to, "known_from": p.known_from, "value": p.value,
                   "source": p.source, "quote": p.quote, "basis": p.basis, "status": p.status,
                   "label_state": p.label_state} for p in provs]
    return {"records": records, "gaps": gaps, "quotes": quotes, "provisions": provisions}


def _sorted(name, rows):
    """Rows sorted by the table's key (compared as text, so the order does not depend on a locale or on number parsing)."""
    spec = TABLES[name]
    by_dst = {dst: src for src, dst, _, _ in spec["columns"]}
    keys = [by_dst[k] for k in spec["key"]]
    return sorted(rows, key=lambda r: tuple(str(r[k]) for k in keys))


def write_tsv(path, name, rows):
    rows = _sorted(name, rows)
    cols = TABLES[name]["columns"]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(dst for _, dst, _, _ in cols) + "\n")
        for r in rows:
            f.write("\t".join(_cell(r[src]) for src, _, _, _ in cols) + "\n")
    return len(rows)


def write_sqlite(path, data):
    p = Path(path)
    if p.exists():
        p.unlink()
    con = sqlite3.connect(str(p))
    try:
        con.execute("PRAGMA journal_mode=OFF")
        con.execute("PRAGMA synchronous=OFF")
        con.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
        con.execute("BEGIN")
        for name, spec in TABLES.items():
            cols = spec["columns"]
            decl = ", ".join(f'"{dst}" {"INTEGER" if t == "int" else "TEXT"}' for _, dst, t, _ in cols)
            pk = ", ".join(f'"{k}"' for k in spec["key"])
            con.execute(f'CREATE TABLE "{name}" ({decl}, PRIMARY KEY ({pk}))')
            rows = _sorted(name, data[name])
            ins = f'INSERT INTO "{name}" VALUES ({", ".join("?" * len(cols))})'
            con.executemany(ins, [[(None if (t == "int" and str(r[src]) == "") else (int(r[src]) if t == "int" else _cell(r[src])))
                                   for src, _, t, _ in cols] for r in rows])
        con.commit()
    finally:
        con.close()


def schema_json():
    return {"schema_version": SCHEMA_VERSION,
            "format": {"tsv": "UTF-8, NFC, LF, header row, no quoting, tabs and newlines in cells replaced by a space, rows sorted by key",
                       "sqlite": "one table per TSV, same columns, primary key = key; integers are INTEGER, empty integers are NULL"},
            "tables": {name: {"about": spec["about"], "key": spec["key"],
                              "columns": [{"name": dst, "type": t, "source_column": src if src != dst else None, "about": about}
                                          for src, dst, t, about in spec["columns"]]}
                       for name, spec in TABLES.items()}}


def schema_md():
    s = schema_json()
    out = ["# Export schema", "",
           "Generated by `hrlwm export schema`; do not edit. Regenerated with every release (a test fails when it is stale).", "",
           f"Schema version {s['schema_version']}.", "",
           f"* TSV: {s['format']['tsv']}.", f"* SQLite: {s['format']['sqlite']}.", ""]
    for name, t in s["tables"].items():
        out += [f"## {name}", "", f"{t['about']}. Key: {', '.join(t['key'])}.", "",
                "| Column | Type | Pack column | Meaning |", "|---|---|---|---|"]
        for c in t["columns"]:
            out.append(f"| `{c['name']}` | {c['type']} | {('`%s`' % c['source_column']) if c['source_column'] else ''} | {c['about']} |")
        out.append("")
    return "\n".join(out)


def schema_files():
    return {"export-schema.json": json.dumps(schema_json(), indent=1, ensure_ascii=False, sort_keys=True) + "\n",
            "export-schema.md": schema_md() + "\n"}
