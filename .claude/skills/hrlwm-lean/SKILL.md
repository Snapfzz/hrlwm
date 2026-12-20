---
name: hrlwm-lean
description: The Lean 4 model that guards the logic of a historical world and a story built on it: core `packages/formal/core`, pack `packages/formal/packs/dai-viet-1516-1631`, and the book's own world package. Use BEFORE changing people, years, events, chapters, objects or secrets (who knows what), and AFTER writing or editing a chapter to check the prose. Step 0 of any writing workflow.
---

# HRLWM · Lean first

Work goes through Lean first. Lean does not judge style. It keeps the world from contradicting itself.

## Run

```sh
# once per machine, if ~/.elan is missing
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
export PATH=$HOME/.elan/bin:$PATH
python3 -I packages/tools/historical/pack.py fetch   # pack data (not committed; release asset pinned by pack.lock.json)
cd packages/formal/packs/dai-viet-1516-1631   # the pack; requires ../../core (package `hrlwm`)
lake build                            # theorems and examples (native_decide: runs a Boolean function)
lake exe check                        # prints the report; exit 1 if any rule reports an error
```

A book's world is its own Lake package (see `governances/docs/book-integration.md`). There, `lake build`, `lake exe check` (reports on the book and the pack together) and `lake exe export` (model as JSON, input to the bench) run in the world directory. Options: `check --ban-ghi <file>` swaps the raw layer for a copy (to test faults); `check --van <file> --hoi N` checks one chapter draft without placing it in the book.

Read the **exit code**, not the summary line. The "N errors" line counts only some groups; other failures still exit 1.

Rebuild the raw layer (deterministic): `python3 -I packages/tools/historical/build-records.py`. It writes `packs/dai-viet-1516-1631/records/records.tsv` and exits 1 on a bad anchor, a year outside [-300, 1950], a non-monotone source or a broken line ledger (lines = records + blank lines + table headers). Never edit `records.tsv` by hand.

The whole pipeline is `bash packages/tools/historical/build-model.sh` (fetch, records, quote ladder, manifest and reproduce, lock check, generated-Lean sync and world check, Rust re-derivation, core build, pack build, audit, check). Its stages and files are in `governances/docs/pipeline.md`:

- `build-records.py` also writes every dropped or unbound item to `build/<pack>/gaps-raw.tsv` with a reason code (blank line, skipped file, record without a year, repeated sha1, ...) and `raw-summary.json`. These are build output, outside the pack lock.
- `quote-ladder.py` checks every quote the pack keeps beside a `<file>:<line>` locator by rungs `exact`, `normalised`, `variant_folded`, `not_found`; misses are gap rows and exit 1.
- `python3 -m hrlwm manifest write|verify` and `python3 -m hrlwm reproduce` (with `PYTHONPATH=packages/python`) hash inputs and outputs of those stages and rebuild them in a scratch directory.
- `python3 -m hrlwm gaps summary build/<pack>/gaps-*.tsv` counts gaps by reason; `reasons list` prints the closed code table.

Shared vectors in `benchmarks/conformance/`: Lean runs sha1 and NFC (`cd packages/formal/core && lake exe conformance`); Python (`benchmarks/tests/test_conformance.py`) and Rust (`cargo test -p hrlwm-rederive`) also run sha256, normalise, span and fid. `python3 -m hrlwm rederive` diffs the independent Rust derivation of `records.tsv` against the Python one.

Generated Lean: `python3 -m hrlwm gen lean` writes `DaiViet/Gen*` (cited lines, citations, ledger, world provisions); `gen check` fails if the committed tree is stale. Never edit `Gen/` by hand. Audit: `python3 -m hrlwm audit all` (lint: no `sorry`, `axiom`, `implemented_by`, `extern`, `unsafe`, `opaque`; axioms of every `@[proved]` theorem via `lake exe audit`). A theorem that should count as `proved` gets the `@[proved]` tag and `decide +kernel`; `native_decide` goes only in handwritten modules under `-- exec-check` and is `executed`. After any data change, publish a new pack version: `python3 -I packages/tools/historical/pack.py build --version X.Y.Z` writes `dist/packs/<pack>-X.Y.Z.tar.xz` and a new `pack.lock.json`; commit the lock, attach the archive to the release `pack-<pack>-vX.Y.Z`.

## Where things live

| Path | Contents |
|---|---|
| `packages/formal/core/Hrlwm/` | Domain-neutral: `Calendar`, `EraNames`, `CanChi`, `Citation`, `Source`, `RawLayer`, `Sha1`, `Ledger`, `Life`, `Rules`, `Gate`, `Report`, `TimeGaps`, `Text`, `Unicode`, `Version`, and the label vocabulary `Basis` (basis, status, verdict, label state, `ReasonCode` with a total `family`) and `Evidence` (evidence forms with `check`, derived `basis` and `reason`) |
| `packages/formal/core/Conformance.lean` | `lake exe conformance`: runs the shared vectors in `benchmarks/conformance/` |
| `packages/python/hrlwm/schema/` | `labels.json`, `reasons.tsv` (closed reason codes), validator; a test keeps them equal to `Basis.lean` and `Evidence.lean` |
| `packages/python/hrlwm/{bind,pack,bench}/` | Gap rows and quote ladder, hashing and manifest, case labels and mutation classification |
| `packages/formal/packs/dai-viet-1516-1631/DaiViet/Person.lean` | `Person` (24 real people), life data, `persons` |
| `.../DaiViet/Gen*`, `CiteCheck.lean`, `WorldCheck.lean` | Generated cited lines, citations, ledger and world provisions (do not edit); handwritten exec-checks that tie them to `persons` and `loiChep` |
| `packages/formal/core/Hrlwm/{Cite,World,Proved}.lean`, `Audit.lean` | Typed citation and index, provisions with validity and typed references, the `@[proved]` tag, the audit executable |
| `.../Evidence.lean` | Source table, quotations, statements, real-history rules (`luatMa`, `luatMoc`, `luatRangBuoc`, ...) |
| `.../Chronicles.lean` | Chronicle claims (112), each pointing to a raw record with a quotation and year; variants kept as separate entries |
| `.../MingHistory.lean`, `Geography.lean`, `Units.lean`, `LeapMonths.lean` | Ming history observations, places, units, leap-month table rule |
| `.../Report.lean` and `Check.lean` | Report sections reused by a book's `check`; the pack's own exe |
| `.../counterexamples/` | Deliberately wrong inputs the rules must reject |
| `packs/dai-viet-1516-1631/` | Data and `PACK.md` |

A book keeps its fiction in its own package: fictional people, events, chapters, objects, secrets, plot rules, canon, prose checks.

## Rules checked

1. Anyone present, fighting, killing or acting in public must be alive.
2. Death on the death year, once per person.
3. A real person dies as the sources say, not by a fictional hand. A scene marked as history needs a source.
4. Chapter table contiguous; each scene inside its chapter's year range.
5. Objects: holders in order; a holder does not die while holding; whoever uses an object must hold it.
6. Who knows what: use a secret only after learning it; some secrets never reach some people.
7. Real people's years match a chronicle claim where one exists; claims quote their record, and the year matches.
8. Era names: parallel Lê and Mạc era names point to the same year; the twelfth month can fall in the next Gregorian year; leap months.
9. Prose (`check --van`): chapter frame, anachronisms, declared materials present, checked numbers kept, every sign-year declared.

## Labels

Every row that claims something carries one label block (`governances/docs/labels.md`): `basis` (`proved`, `executed`, `mechanical`, `model`, `human`, `curated`), `status`, `verdict`, `reason_code`, `label_state`, `label_by`, `agree`, `reviewers`. `basis` is derived from the evidence form, never typed. Integer evidence forms (`outsideLife`, `yearRangeInverted`) end in `decide +kernel` and are `proved`; checks that end in `native_decide` (text, sha1) are `executed`. A new rule that files findings adds an evidence form, a reason code in `reasons.tsv` and its constructor in `Basis.lean`; `benchmarks/tests/test_labels.py` fails until they agree. `fid` (content-anchored ids), blind second readings (`hrlwm review`) and carried verdicts (`hrlwm triage`) exist; `screen_flags` and a human-labelled gold set do not (the gold file is empty). Do not describe them as present.

## Known limits

- `native_decide` is an executable test, not a proof about history. Lean shows the model is consistent with itself, not that it is true.
- Not covered: places and routes in general, two places at once, causality, false beliefs, ordering within a year, appearance. Do not say Lean "guarantees" these.
- A cell is covered only if an injected fault is caught. See the `hrlwm-eval` skill for the bench and mutation runners.

## The world as provisions

A fact is a provision with a validity interval; references between provisions are typed and kernel-checked (`Hrlwm.World`): `present` needs a person valid at that point, `holds` a custody valid then, `uses` an object valid then, `at` a place, `knows` a fact with `known_from` not after the point. Before changing a person, date, object or secret, change the provisions table, run `hrlwm world check`, then `hrlwm world gen` and `lake build`. See `governances/docs/world-model.md`.

## Working rules

- **Change the plot:** change Lean data first, build, fix what surfaces, then update the outline.
- **A fault that is an author decision** (change an ending, an age, a year of a major event): do not decide. Record it with the options. A theorem forces the entry out once the fault is resolved.
- **New rule:** write a `luat…` function, wire it into the aggregate error list, add a counterexample that it catches.
- No `sorry`. Never switch off a theorem to get a build through.

## World model architecture

**Three layers.** The raw layer: records cut from the source store, each checked by sha1 against its source line; never edited. The claim layer: each claim has a source, a raw record, a statement, a fuzzy year (era and uncertainty) and a side; variants are separate claims, never merged. The refined layer: established milestones point at claims; hypotheses are separate entries with an argument and never stand as milestones. A milestone needs a primary source.

**Public and private.** Public statements are what a chronicler could write. Private statements are meetings, knowledge, letters, motives. The backbone is public only.

**Four kinds of reality.** `canon` (truth in the model); private-only additions (no new or negated public statement); a declared turning point (every deviation is at or after it and listed); several narrators' accounts.

**Four kinds of gap.** Silence, loss, taboo, conflict. A gap is a first-class object with kind, years, scope and evidence.

**Knowing** = (who, statement, from which year, channel). Channel: witnessed, told by someone, read, inherited text. A 16th-century person does not know what only a 19th-century text records.

**Ledger.** Report each layer on its own; do not add across layers; do not round up. Dedupe by sha1. An item with no source is not counted as established. Record a new count next to the old one.

**Version and fingerprint.** The model prints its version and the sha256 of the data. Data changed with no version or fingerprint change is a failure.

**Traps.** A proof is not truth. Contradictory axioms make everything pass. The Foucault pendulum: a large record store always yields "connections"; a secret history explains a few things, not all. Flattening variants loses the multiple accounts. Calendar: parallel era names, leap months, the twelfth month. Hindsight knowledge. Never use an LLM as judge: it proposes, a machine or a person decides. Over-formalising.

The reading layer that feeds these rules, and how to question it, is in `hrlwm-train`.
