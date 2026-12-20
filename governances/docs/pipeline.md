# Pack pipeline: stages, files and commands

The pack tools run as stages. Each stage reads files, writes files and prints counts by reason. Pack data is not committed (see [packages/formal/README.md](../../packages/formal/README.md)); stage output goes to `build/<pack>/`, which is git-ignored, and is not part of the pack lock.

| Stage | Command | Reads | Writes (in `build/<pack>/` unless noted) |
|---|---|---|---|
| fetch | `python3 -I packages/tools/historical/pack.py fetch` | `pack.lock.json`, the release archive | `packs/<pack>/` |
| records | `python3 -I packages/tools/historical/build-records.py` | `packs/<pack>/sources/`, `records/name-catalog.tsv` | `packs/<pack>/records/{records,name-occurrences,warnings}.tsv`; `gaps-raw.tsv`, `raw-summary.json` |
| quotes | `python3 -I packages/tools/historical/quote-ladder.py` | records, the pack's quote tables, `DaiViet/Chronicles.lean` | `quote-ladder.tsv`, `gaps-quotes.tsv`, `quote-summary.json` |
| fids | written by the two stages above | records, quote tables | `fids-records.tsv`, `fids-claims.tsv` (content-anchored ids, [labels](labels.md#content-anchored-ids-fid)) |
| generate | `hrlwm gen lean` | quote-ladder.tsv, fids-claims.tsv, raw-summary.json, `Person.lean`, `Chronicles.lean` | `packages/formal/packs/<pack>/DaiViet/Gen*` (committed, see below) |
| check | `lake exe check` in `packages/formal/packs/<pack>` | pack data | exit code and report |
| rederive | `hrlwm rederive` | `sources/`, `packages/tools/historical/eras.tsv`, records | `rederive/{records.tsv,ledger.json,diff.tsv,summary.json}` |
| export | `hrlwm export` | records, gap tables, quote ladder, world provisions | `export/` (TSV, SQLite, schema) |

`packages/tools/historical/build-model.sh` runs the stages in order and the Lean build.

## Gaps as rows

Everything a stage drops or cannot bind is a row in `gaps-<stage>.tsv`, with a reason code from [`reasons.tsv`](../../packages/python/hrlwm/schema/reasons.tsv) ([label schema](labels.md)). Columns: `gap_id`, `stage`, `subject_id`, `source_ref`, `text_sha256`, `reason_code`, `detail`. Files are sorted and carry no timestamps; the same input gives the same bytes.

`hrlwm gaps summary build/<pack>/gaps-*.tsv` validates the tables and prints the count of each reason.

The gap tables have eight columns: `gap_id`, `stage`, `subject_id`, `source_ref`, `text_sha256`, `reason_code`, `detail`, `anchor_sha256`. `gap_id` is the gap's `fid` (the content-anchored id above; copies of identical text are numbered `#2`, `#3`), not a hash that moves with the line; `anchor_sha256` is the hash of the normalised text it rests on.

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

Result on pack 0.1.1 (421 rows, 410 with a quote):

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

## Generated Lean

The Lean kernel checks what the pipeline cites: for every cited source line, that the line has the sha1 stored in the records and sits in the index; for every claim, that its citation is valid. Those tables are generated, not handwritten.

* Generator: `packages/python/hrlwm/gen/lean.py` (`hrlwm gen lean`; sharding in `packages/python/hrlwm/gen/shards.json`). Output: `packages/formal/packs/<pack>/DaiViet/Gen.lean` and `DaiViet/Gen/{Files,Index,Ledger}.lean`, `Gen/Rows/R*.lean` (cited lines, sharded in order), `Gen/Cites/C*.lean` (typed citations), `Gen/World*.lean` (world provisions, [world model](world-model.md)). Handwritten Lean lives in other modules (`CiteCheck.lean`, `WorldCheck.lean`, `Evidence.lean`, the core), so nothing generated is edited by hand. The generated modules and `CiteCheck` / `WorldCheck` (executed cross-checks of the generated tables against the handwritten ones) are the separate Lake target `DaiVietGen` (`lake build DaiVietGen`), not part of `DaiViet`, so that the bench and the mutation runner, which build `DaiViet` and judge with `lake exe check`, see the same behaviour as before and a faulted copy is not turned into a build error.
* Every generated file starts with a header: the generator, its own digest and the sha256 of every input. The output is a pure function of the inputs: no timestamps, sorted keys, same bytes on every run.
* The generated tree is **committed**, with a test that fails if it differs from a fresh generation (`hrlwm gen check`, `benchmarks/tests/test_audit_gen.py`). The alternative, generating in CI, was rejected because only the *cited* lines are generated (a few hundred lines, in 22 small files), so committing them is cheap, a clean clone builds the pack with no data fetched, and the diff of a regeneration is reviewable. The pack's data is not committed; the generated file contains the cited lines, which are already quoted in `Chronicles.lean`.
* Citations are typed: `Hrlwm.Cite` (`packages/formal/core/Hrlwm/Cite.lean`) holds the file table, the cited-lines index (chained, sorted, with proved soundness) and `Cite.valid`; validity is proved with `decide +kernel` (label `proved`). `native_decide` appears only in handwritten `-- exec-check` modules and is labelled `executed`.

## Audit

`hrlwm audit all` (CI runs it, and `build-model.sh` runs `audit all`):

* `lint`: no `sorry`, `axiom`, `implemented_by`, `extern`, `unsafe` or `opaque` in the Lean sources (one allowance: `unsafe` in `packages/formal/core/Audit.lean`, which needs it to load the environment); `set_option maxRecDepth` and `maxHeartbeats` need a `-- budget:` comment; `native_decide` is banned in `Gen/` and a file with `@[proved]` declarations may use it only under `-- exec-check`.
* `axioms`: `lake exe audit` (`packages/formal/core/Audit.lean`) lists the axioms of every theorem tagged `@[proved]` (`packages/formal/core/Hrlwm/Proved.lean`) and fails on any beyond `propext`, `Classical.choice` and `Quot.sound`. A `native_decide` proof is reported (its axiom is its own). Result: 10 proved theorems in the core and 26 in the pack, none with an extra axiom.

## Triage

`hrlwm triage candidates|carry|record` (`packages/python/hrlwm/triage.py`) gives each gap or finding a pattern key and carries an earlier verdict over when the evidence is unchanged: an instance verdict is bound to the anchor of the text, a pattern verdict to the hash of the reason code's definition. Carried rows are re-sampled by a deterministic 5 % hash. Candidates come from gap tables only; ingesting `lake exe check` findings is not built.

## Review and gold

`hrlwm review packet|merge|promote|stats|score` (`packages/python/hrlwm/review.py`) is a blind second labelling: a packet hides the current label and anyone else's answer, merge gives a label state (`single`, `double_blind`, `adjudicated`), promote writes gold only for items with a human reviewer, stats prints agreement and Cohen's kappa. `benchmarks/gold/gold.jsonl` is **empty** (no human has labelled anything); `sample.jsonl` is marked as a sample and refused as gold. See `benchmarks/gold/README.md`.

## Rederive

`packages/rederive` (`hrlwm-rederive`) derives `records.tsv` again from `sources/`, in Rust, from the documented rules and with its own code (sha1, matchers over characters instead of regular expressions); only the era table `packages/tools/historical/eras.tsv` is shared (a test keeps it equal to the builder's table). `hrlwm rederive` runs it and puts every record in one bucket (`match`, `missing_in_rust`, `missing_in_python`, `text_differs`, `sha1_differs`, `year_differs`, `rust_year_missing`, `python_year_missing`, `kind_differs`, `year_source_differs`, `tier_differs`, `dinh_viet_differs`, `type_differs`, `other_differs`), compares the line ledger and exits 1 unless every record matches. On pack 0.1.1: 76,445 of 76,445 records match and the ledgers are equal. Only this stage and the vectors below are in Rust: the rest of the pipeline stays Python because it has no second consumer and no speed need (the Rust run takes about 1.3 s and the Python builder about 3.5 s).

## Export

`hrlwm export` writes `records`, `gaps`, `quotes` and `provisions` as deterministic TSV and as one SQLite file (stdlib `sqlite3`, byte-identical across runs) under `build/<pack>/export/`, and `governances/docs/export-schema.{json,md}` from the table definitions ([export schema](export-schema.md)); a test fails when the committed schema is stale. Parquet is **not built**: it needs `pyarrow`, and the SDK has no dependencies. TSV is the stable format; add parquet only if a consumer needs it and a dependency is accepted.

## Reading layer

`hrlwm jev` and `hrlwm world uncited`: see [reading layer](reading-layer.md) and [world model](world-model.md).

## Conformance vectors

Code that exists in two languages is tested with shared vectors in [`benchmarks/conformance/`](../../benchmarks/conformance/README.md): sha1, sha256, Unicode NFC, text normalisation, quote-ladder spans and content-anchored ids, in Python and Rust (`cargo test -p hrlwm-rederive`); Lean runs sha1 and NFC only (`lake exe conformance` in `packages/formal/core`). The table in the README says which language runs which file. `benchmarks/tests/test_conformance.py` is the Python side.
