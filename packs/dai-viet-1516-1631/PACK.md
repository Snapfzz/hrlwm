# Historical pack: Đại Việt, 1516–1631

| Field | Value |
|---|---|
| Pack ID | `dai-viet-1516-1631` |
| Pack version | `0.1.1` |
| Versioning | Independent of the engine and of the Lean core. Bump the pack version when data or rules change. |
| Scope | Đại Việt (Lê, Mạc and the Trịnh–Nguyễn period), 1516–1631 inclusive, with the neighbouring Ming, Champa, Joseon, Ryukyu and European sources that mention it. Real history only. |
| Lean | `packages/formal/packs/dai-viet-1516-1631` (package `dai-viet`, library `DaiViet`, depends on `packages/formal/core`) |
| Data | this directory, not committed. Release asset `dai-viet-1516-1631-<version>.tar.xz` on the GitHub release `pack-dai-viet-1516-1631-v<version>`; name, URL and sha256 in `pack.lock.json`. Get it with `python3 -I packages/tools/historical/pack.py fetch`. |
| Check | `python3 -I packages/tools/historical/pack.py fetch && cd packages/formal/packs/dai-viet-1516-1631 && lake build && lake exe check` (exit 0, last line `TỔNG: 0 lỗi (...)`) |

## What the pack contains

| Directory | Contents | Used by |
|---|---|---|
| `sources/` | Verbatim source texts (Wikisource, Kanripo, EEBO-TCP, Gutenberg and archive.org extracts, Sillok). Each group has a `MANIFEST.tsv` or `catalog.tsv`. | raw layer |
| `records/` | `records.tsv` (one row per non-empty source line, with sha1), `name-occurrences.tsv`, `name-catalog.tsv`, `warnings.tsv`. Built by `packages/tools/historical/build-records.py`; never edited by hand. | raw layer, `DaiViet.Report` |
| `calendar/leap-months.tsv` | Leap-month table 1525–1601 with source lines. | `DaiViet.LeapMonths` |
| `chronicles/` | `proposal-v9.tsv`, a proposed chronicle table. | research input |
| `culture/` | Culture catalog with sources and dates, plus notes. `check-citations.py` checks citations against `sources/`. | book-side Lean (through the world) |
| `economy/`, `geography/`, `names/`, `language/`, `world/` | Goods, routes, taxes; places, aliases, travel days; name variants; vocabulary, banned words, proverbs; beliefs and factions. | pack data; consumed by book-side Lean today |

The Lean side adds, in `DaiViet.*`: `Person` (24 real people), real life data (`persons`), the source table and evidence rules (`Evidence`), Ming history observations (`MingHistory`, `ming-history.tsv`), `Geography`, `Units`, the chronicle claims (`Chronicles`), the leap-month rule (`LeapMonths`) and the report sections (`Report`).

## Provenance and usage rights

Rights are recorded only where a file header, a manifest column or a source README states them. Everything else is marked **rights unverified**. This table states what the repository records; it is not legal advice.

| Group (`sources/`) | Origin | Recorded basis | Status |
|---|---|---|---|
| `toan-thu`, `dntl-tien-bien`, `dnlt-tien-bien`, `cuong-muc`, `lam-son-thuc-luc`, `nam-ong-mong-luc`, `linh-nam-chich-quai`, `dai-nam-nhat-thong-chi`, `viet-su-luoc`, `minh-su-*`, `thu-vuc-chu-tu-luc`, `dong-tay-duong-khao`, `chan-lap-phong-tho-ky`, `tay-duong-trieu-cong`, `doanh-nhai-thang-lam`, `tinh-sa-thang-lam`, `chi-phong-loai-thuyet`, `tuc-ngu-huynh-tinh-cua` | Wikisource (zh, vi), fetched by `fetch-sources.py` | `catalog.tsv` column `ban_quyen`: public-domain text, transcription under CC BY-SA (31 works), one work with author d. 1907 plus CC BY-SA transcription | Recorded in `catalog.tsv`. Attribution and share-alike apply to the transcriptions. Page revisions are in each `MANIFEST.tsv`. |
| `toan-thu-ban-ky-tuc-bien-{16,17,18}.txt` | Wikisource (zh), first pack sources (README in `sources/`) | Same as above | Recorded in `sources/README.md` |
| `kanripo/` | Kanseki Repository, GitHub organisation `kanripo` | `sources/README.md` records CC BY-SA 4.0 "as stated on the GitHub organisation" | Recorded by the repository's own README; not checked per text |
| `eebo/` | EEBO-TCP texts from `github.com/textcreationpartnership` | `sources/README.md` records CC0 1.0 (Text Creation Partnership) | Recorded by the repository's own README |
| `van-ban/` | Project Gutenberg and archive.org OCR extracts | `danh-muc.tsv` column `ban_quyen`, per row (public domain by publication year, or OCR item with no stated licence) | Per row; OCR items with no licence statement are **rights unverified** |
| `sillok/` | Sillok (Joseon Wangjo Sillok), classical Chinese original from sillok.history.go.kr | README: pre-modern original; modern Korean translations not taken | Fetched by hand; site terms **rights unverified** |
| `ung-vien/`, `browser-required.md` | Candidate sources and notes | none recorded | **rights unverified**; do not redistribute beyond this repository |
| `language/texts/` | Dictionaries (Génibrel 1898, Trương Vĩnh Ký 1874) and a Chinh phụ ngâm excerpt | `MANIFEST.tsv` column `license_basis` | Per row; one dictionary is link-only |
| `records/`, `calendar/`, `chronicles/`, `culture/`, `economy/`, `geography/`, `names/`, `language/*.tsv`, `world/` | Derived or compiled by the project from the sources above | none recorded for the compilation | **rights unverified** for the compilation as a whole; each row cites its source |

Open items: confirm the licence of each `van-ban/` and `language/texts/` row against its record, and decide a licence for the compiled tables before any release of the pack.

## Language and notes inherited from the source project

Some data files and directory READMEs (`culture/README.md`, `economy/README.md`, `geography/README.md`, `language/README.md`, `names/README.md`, `records/README.md`, `chronicles/README.md`, `sources/README.md`) are in Vietnamese and keep their original wording. They name the novel the research served, and a few notes refer to book-side file names (for example `NhanVat`). The records stay verbatim. Hán–Việt quotes, rule messages and error codes are unchanged.

`DaiViet.Person` keeps one story-placement note: the life entry for Nguyễn Uông carries `1550`, a year placed by the novel, not a sourced year. Do not count it as a sourced value.

`world/beliefs.tsv` and `world/factions.tsv` are real-history tables (each row has a source locator). Their Lean consumers are still in the book-side world, so they are checked only there.

## Counting formula

`governances/plans/historical.md` sets the rule: count only deduplicated, sourced values that a query or check consumes. Exclude padding, unknowns, generated defaults, synthetic data, derived fields, test fixtures, opaque IDs, repeated editions and training weights. The floor is 1,000,000 values with a 2,000,000 target; each expansion round must add at least 1,000 net values.

What the Lean ledger computes today (`Hrlwm.Ledger`, printed by `check`) is a mechanical count, not that audited count:

    parameters = 3 per raw record + 2 per raw record that has a year
    records are deduplicated by sha1 first

Chronicle claims count 4 values each (record, statement, year, side).

## Current counts

From `lake exe check` at this commit (pack version `0.1.1`):

| Layer | Records after sha1 dedup | Ledger parameters |
|---|---|---|
| Raw layer, `loiViet` (Vietnamese-side history) | 24,298 (2,664 duplicates removed) | 107,414 (17,260 records with a year) |
| Raw layer, `khuVuc` (regional sources) | 48,696 (787 duplicates removed) | 216,900 (35,406 with a year; 8,272 mention Đại Việt) |
| Chronicle claims | 115 | 460 |
| Total ledger parameters | | 324,774 |

Other checks: 76,445 of 76,445 raw records match their source line by sha1; 49 of 50 quotations match the source text; 32 of 33 era names are confirmed in the corpus; the leap-month table covers 77 years (1525–1601) with 5 sourced and 72 unknown; 115 claims checked against 9 anchors, with 5 variant groups kept apart.

These figures do not meet the floor. The ledger counts raw lines the checks read; it has not been audited against the exclusion rules above, so it is an upper bound for some layers and says nothing about the quality of each value. The pack does not claim the 1,000,000 floor.
