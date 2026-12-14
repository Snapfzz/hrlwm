# Pack pipeline: stages, files and commands

The pack tools run as stages. Each stage reads files, writes files and prints counts by reason. Pack data is not committed (see [formal/README.md](../formal/README.md)); stage output goes to `build/<pack>/`, which is git-ignored, and is not part of the pack lock.

| Stage | Command | Reads | Writes (in `build/<pack>/` unless noted) |
|---|---|---|---|
| fetch | `python3 -I tools/historical/pack.py fetch` | `pack.lock.json`, the release archive | `packs/<pack>/` |
| records | `python3 -I tools/historical/build-records.py` | `packs/<pack>/sources/`, `records/name-catalog.tsv` | `packs/<pack>/records/{records,name-occurrences,warnings}.tsv`; `gaps-raw.tsv`, `raw-summary.json` |
| quotes | `python3 -I tools/historical/quote-ladder.py` | records, the pack's quote tables, `DaiViet/Chronicles.lean` | `quote-ladder.tsv`, `gaps-quotes.tsv`, `quote-summary.json` |
| check | `lake exe check` in `formal/packs/<pack>` | pack data | exit code and report |

`tools/historical/build-model.sh` runs the stages in order and the Lean build.

## Gaps as rows

Everything a stage drops or cannot bind is a row in `gaps-<stage>.tsv`, with a reason code from [`reasons.tsv`](../python/hrlwm/schema/reasons.tsv) ([label schema](labels.md)). Columns: `gap_id`, `stage`, `subject_id`, `source_ref`, `text_sha256`, `reason_code`, `detail`. `gap_id` is the first 12 hex digits of a sha256 over the kind, subject, hash of the NFC text, and reason code, so it does not depend on the order rows were written. Files are sorted and carry no timestamps; the same input gives the same bytes.

`hrlwm gaps summary build/<pack>/gaps-*.tsv` validates the tables and prints the count of each reason.

The records stage also checks a ledger identity and fails the build when it breaks: every line read is a record, a blank line or a table header (`lines = records + blank_line + table_headers`). On pack 0.1.1 that is 114,117 = 76,445 + 37,671 + 1.

| Reason (stage `raw`) | Rows on pack 0.1.1 | What it counts |
|---|---|---|
| `blank_line` | 37,671 | blank source lines, which produce no record |
| `year_not_found` | 12,196 | records in a dated source with no resolved year |
| `source_undated` | 9,759 | records in a source with no dating scheme |
| `dup_by_sha1` | 3,451 | records repeating the sha1 of an earlier record in their tier (the Lean ledger prints 2,664 for loiViet and 787 for khuVuc) |
| `file_skipped` | 54 | files that are neither `.txt` nor a sillok table |
| `era_ganzhi_mismatch` | 42 | headings whose era year and stem-branch pair disagree |
| `ganzhi_outside_anchors` | 2 | headings whose stem-branch pair fits no anchor interval |
| `ganzhi_invalid` | 1 | a heading with a stem-branch pair that cannot exist |
| `name_not_in_sources` | 1 | a catalogue name found in no record |

The two gap files are not yet in the pack: adding a file to `packs/<pack>/` changes the pack's content digest and needs a new pack release.

## Quote ladder

`quote-ladder.py` looks up every quote the pack keeps beside a locator of the form `<path under sources/>:<line>` (the chronicle claims in `Chronicles.lean`, `culture-catalog.tsv`, `goods.tsv`, `routes.tsv`, `tax-corvee.tsv`, `proposal-v9.tsv`) and runs the ladder described in [labels.md](labels.md#quote-ladder) on the cited line. Not covered: `geography/travel-days.tsv` and the evidence statements in `Evidence.lean`, whose locators are prose.

Result on pack 0.1.1 (419 rows, 408 with a quote):

| Table | exact | normalised | variant_folded | not_found | none_given |
|---|---:|---:|---:|---:|---:|
| chronicle claims | 104 | 11 | 0 | 0 | 0 |
| chronicle proposal | 88 | 0 | 0 | 0 | 0 |
| culture catalogue | 152 | 0 | 0 | 0 | 5 |
| goods | 12 | 0 | 0 | 0 | 5 |
| routes | 12 | 0 | 0 | 0 | 0 |
| tax and corvee | 31 | 0 | 0 | 0 | 1 |
| total | 399 | 11 | 0 | 0 | 11 |

No quote is missing, which agrees with the pack check (`luatLoiChepTho` compares by ideographs). The ladder shows more than the check: 11 of the 115 claim quotes are not verbatim, and `variant_folded` is empty because the fold table has not been needed yet. The exit code is 1 when any quote is `not_found` or has a missing locator.

## Conformance vectors

Code that exists in two languages is tested with shared vectors in [`conformance/`](../conformance/README.md): sha1 and Unicode NFC in Lean and Python. `lake exe conformance` (in `formal/core`) runs the Lean side, `quality/tests/test_conformance.py` the Python side.
