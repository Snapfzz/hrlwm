---
name: hrlwm-lean
description: The Lean 4 model that guards the logic of a historical world and a story built on it: core `formal/core`, pack `formal/packs/dai-viet-1516-1631`, and the book's own world package. Use BEFORE changing people, years, events, chapters, objects or secrets (who knows what), and AFTER writing or editing a chapter to check the prose. Step 0 of any writing workflow.
---

# HRLWM · Lean first

Work goes through Lean first. Lean does not judge style. It keeps the world from contradicting itself.

## Run

```sh
# once per machine, if ~/.elan is missing
curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
export PATH=$HOME/.elan/bin:$PATH
python3 -I tools/historical/pack.py fetch   # pack data (not committed; release asset pinned by pack.lock.json)
cd formal/packs/dai-viet-1516-1631   # the pack; requires ../../core (package `hrlwm`)
lake build                            # theorems and examples (native_decide: runs a Boolean function)
lake exe check                        # prints the report; exit 1 if any rule reports an error
```

A book's world is its own Lake package (see `docs/book-integration.md`). There, `lake build`, `lake exe check` (reports on the book and the pack together) and `lake exe export` (model as JSON, input to the bench) run in the world directory. Options: `check --ban-ghi <file>` swaps the raw layer for a copy (to test faults); `check --van <file> --hoi N` checks one chapter draft without placing it in the book.

Read the **exit code**, not the summary line. The "N errors" line counts only some groups; other failures still exit 1.

Rebuild the raw layer (deterministic): `python3 tools/historical/build-records.py`. It writes `packs/dai-viet-1516-1631/records/records.tsv` and exits 1 on a bad anchor, a year outside [-300, 1950] or a non-monotone source. Never edit `records.tsv` by hand. After any data change, publish a new pack version: `python3 -I tools/historical/pack.py build --version X.Y.Z` writes `dist/packs/<pack>-X.Y.Z.tar.xz` and a new `pack.lock.json`; commit the lock, attach the archive to the release `pack-<pack>-vX.Y.Z`.

## Where things live

| Path | Contents |
|---|---|
| `formal/core/Hrlwm/` | Domain-neutral: `Calendar`, `EraNames`, `CanChi`, `Citation`, `Source`, `RawLayer`, `Sha1`, `Ledger`, `Life`, `Rules`, `Gate`, `Report`, `TimeGaps`, `Text`, `Unicode`, `Version` |
| `formal/packs/dai-viet-1516-1631/DaiViet/Person.lean` | `Person` (24 real people), life data, `persons` |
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

## Known limits

- `native_decide` is an executable test, not a proof about history. Lean shows the model is consistent with itself, not that it is true.
- Not covered: places and routes in general, two places at once, causality, false beliefs, ordering within a year, appearance. Do not say Lean "guarantees" these.
- A cell is covered only if an injected fault is caught. See the `hrlwm-eval` skill for the bench and mutation runners.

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
