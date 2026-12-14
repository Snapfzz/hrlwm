# Changelog

## Unreleased

* Purpose statement in the README and `docs/architecture.md`: HRLWM is a kit for training a world model efficiently with LLMs and decision models as the reading layer, Lean and cited data deciding truth, and an independent benchmark measuring it. No accuracy is claimed.
* New skill `hrlwm-train` (training a world model with an LLM and a decision model): world first, division of labour, questioning a decision model (local options, span contract, 3 readings with a 2-of-3 vote, cache and replay), labels and gaps, anti-overfitting rules and the numbers behind them. Cross-linked from `hrlwm`, `hrlwm-eval` and `hrlwm-lean`.
* Label schema. `docs/labels.md` defines one label block (`basis`, `status`, `verdict`, `reason_code`, `label_state`, `label_by`, `agree`, `reviewers`) with closed vocabularies in `python/hrlwm/schema/labels.json` and a closed reason-code table `reasons.tsv`. `hrlwm.schema.validate_row` enforces the cross-field rules; `hrlwm labels validate` and `hrlwm reasons list` expose it. The core gains `Hrlwm.Basis` (vocabularies and `ReasonCode` with a total `family`) and `Hrlwm.Evidence` (evidence forms with `check`, derived `basis` and `reason`; integer forms use `decide +kernel`, text forms `native_decide`). A test fails when the Lean constructors and the Python files differ.
* The 209 benchmark cases of `pack-world` carry the label block under `label` instead of the top-level `label_by` and `trang_thai_nhan` (`agent-*` becomes basis `model`, `kit-author` becomes `curated`, `chua_doi_chieu_doc_lap` becomes `label_state: single`, `status: unverified`). The mapping is one to one and reversible (`hrlwm.bench.cases.unmigrate_case`). Case payloads and `expected` are unchanged. The labeller id of the existing cases is now the neutral `agent-A` (it replaces the earlier id that named a model; one id, one labeller, so the mapping is one to one), and a test requires neutral ids.
* Gaps as rows. `tools/historical/build-records.py` writes every line it drops or cannot bind to `build/<pack>/gaps-raw.tsv` with a reason code (blank lines, skipped files, records with no year, impossible or unplaceable stem-branch headings, era/stem-branch mismatches, records repeated by sha1 within a tier, catalogue names found nowhere), and the counts plus the ledger identity (lines = records + blank lines + table headers) to `raw-summary.json`; the build fails if the identity breaks. On pack 0.1.1: 63,177 rows, of which `dup_by_sha1` is 3,451 (the loiViet and khuVuc ledger lines print 2,664 and 787) and `year_not_found` plus `source_undated` is 21,955 (the records with an empty year). `records/` is byte-identical to before. The gap files are build output outside the pack, so `pack.lock.json` is unchanged; promoting them into the pack needs a pack release. New `hrlwm gaps summary`, `--out` and `--build-dir` options on the builder.
* Quote ladder. `tools/historical/quote-ladder.py` runs `hrlwm.bind.quotes` (exact, normalised, variant_folded, not_found; a fold table `variant-fold.tsv`) over every quote the pack keeps beside a `<file>:<line>` locator: the 115 chronicle claims and `culture-catalog`, `goods`, `routes`, `tax-corvee`, `proposal-v9`. On pack 0.1.1: 399 exact, 11 normalised, 0 variant_folded, 0 not_found, 11 rows with no quote. Misses become `quote_not_found` or `locator_missing` gap rows and exit 1. Quotes in `travel-days.tsv` and `Evidence.lean` (prose locators) are not covered.
* Manifest and reproduce. `hrlwm manifest write|verify` records the sha256 of every input (source tree, hand tables, tool script, SDK modules) and output of the raw layer and quote ladder in `build/<pack>/manifest.json` (no timestamps, no absolute paths); `hrlwm reproduce` rebuilds each stage in a scratch directory and compares output hashes, refusing when an input changed. `build-model.sh` now has seven steps and runs the quote ladder, the manifest and reproduce (the steps are in English now). CI runs them, and `lake exe conformance`.
* Conformance vectors. `conformance/sha1.tsv` and `nfc.tsv` are run by Lean (`lake exe conformance` in `formal/core`) and Python (`quality/tests/test_conformance.py`). One documented divergence: `Hrlwm.nfc` does not reorder combining marks into canonical order.
* Mutation testing. Every result has a reason code; kills are classed right-reason (`rejected_by_theorem`, `rejected_by_check`, `output_changed`) or wrong-reason (`compile_error`, `check_crashed`), and the report gives the right-reason kill rate beside the old any-kill rate. New class `N`: 12 neutral edits (`"expect": "pass"`, a comment or blank line) that must leave build and check green, zero tolerated; the plan now has 274 entries. The runner also accepts a world with no book (`pack-world`).
* Docs: `docs/labels.md`, `docs/pipeline.md`, `conformance/README.md`; the three agent skills describe the labels, stages and commands.
* The `hrlwm` Python package imports its pipeline modules without the native extension (`World`, `Drift` and the other world SDK names load on first use). New console script `hrlwm`, also `python -m hrlwm`.
* Pack dai-viet-1516-1631 0.1.1 (release `pack-dai-viet-1516-1631-v0.1.1`, archive sha256 `22a9018d…5181`):
  * `names.tsv`: verified names for Lê Duy Tân (維新), Vũ Chân (武眞) and Trần Thủ Độ (陳守度).
  * Rename `vuTrinh` → `vuChan`. The character 眞 reads Chân; "Vũ Trinh" was a misreading (武楨 is a different, later person). The `Person` constructor is renamed, so books must update matches.
  * `culture-catalog.tsv` vh-022 (chili) and vh-023 (tobacco): `do_tin` is `hoc_thuat` instead of `nguon_goc`, because the corpus has no quotation. They still raise an error before 1601 (author decision qd-v01-18). `check-citations.py` now passes.
  * READMEs in the pack point at `tools/historical/`.
  * Persons: Trần Thủ Độ added. Life spans for Lê Trang Tông and Lê Duy Tân. Death anchors for three people. Claims 112 → 115; ledger total 324,774.
* The pack check runs the life-span rules (`luatKhoangSong`, `luatCoKhoangSong`, `luatMatCoMoc`) as the group "khoảng sống".

* Pack data is no longer committed. `packs/dai-viet-1516-1631/` keeps `PACK.md` and `pack.lock.json`; the data (427 files, 39.4 MB) ships as the reproducible archive `dai-viet-1516-1631-0.1.0.tar.xz` (8.1 MB) on the release `pack-dai-viet-1516-1631-v0.1.0`. `tools/historical/pack.py` builds, fetches and verifies it; CI, the bench and the mutation runner check the data against the lock. Earlier commits, including `v0.2.0`, still contain the data in history.

## 0.2.0 — 2026-12-13

A milestone release. It ships the formal layer and the first historical pack as they stand; it does not claim that the pack's evaluation gates pass. The last complete measurements are in `quality/evals/historical/records`: on the bench families measured in full, no family reaches sensitivity 0.95 with zero false positives, and the full mutation run, the held-out set and the red team have not been repeated on this layout.

* Added a Lean 4 formal layer. `formal/core` holds the domain-neutral rules (package `hrlwm`). `formal/packs/dai-viet-1516-1631` is the first historical pack (package `dai-viet`) with a real-person type, evidence rules, chronicle claims, geography, units, leap months, an executable `check` and counterexample tests. The checks are executable tests; `native_decide` does not prove properties of the world.
* Added the Đại Việt 1516–1631 data pack, `packs/dai-viet-1516-1631`, with `PACK.md` (pack version 0.1.0, scope, provenance and rights status per source, counting formula, current counts). The pack is versioned independently of the engine. It does not meet the one-million-value floor in `plans/historical.md`.
* Added historical tools: source fetchers and the raw-layer builder in `tools/historical`, and the bench and mutation runners in `quality/evals/historical`. The runners take a book world with `--world`. Old evaluation reports are kept in `quality/evals/historical/records`.
* Added the [book integration guide](docs/book-integration.md), three agent skills under `.claude/skills` and a CI job that builds the Lean packages and runs the pack check.
* Corrected the repository URL to `github.com/Snapfzz/hrlwm` in `Cargo.toml` and the README.

* Separated world rules, journal persistence and scalar forecasting into independent crates behind the Rust API. The CLI now depends only on forecasting.
* Split SDK validation, metrics and checkpoint handling. Added World.step for a single atomic tick with an optional expected head.
* Grouped evaluation, benchmarks and integration tests under quality. Use make check or python -m quality.evals.run with PYTHONPATH=python. Existing public imports and persisted formats are unchanged.

## 0.1.0 — 2026-12-13

* Defined benchmark, evaluation and independent research gates before the engine.
* Added the Rust CPU engine, Python SDK, local journal, time-aware queries, forks, atomic steps and scalar Drift SafeTensors interchange.
* Included repeatable synthetic examples, raw benchmark samples and a proposed storage architecture.

## Release policy

Follow [Semantic Versioning](https://semver.org/). Cargo.toml supplies the version to the CLI package, compiled Python extension and wheel. The public contract covers documented Rust methods, CLI inputs and outputs, Python exports, event semantics and persisted formats. During 0.x, increment the minor version for incompatible changes or features and the patch version for compatible fixes. From 1.0 onward use major for breaking changes, minor for compatible features and patch for fixes.

Version the journal schema, model layout and data packs independently. Provide a migration and replay fixture before accepting incompatible persisted data. Reject unsupported schemas. Keep old artifacts immutable.

For a release, update Cargo.toml, Cargo.lock and this file, run make check and make wheel from a clean checkout, smoke-test the installed wheel outside the tree and archive results against the exact commit. After review create an annotated vX.Y.Z tag on the tested commit. Never move an existing release tag. A version declaration alone does not publish a package.
