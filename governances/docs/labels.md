# Label schema and reason codes

Every row that says something about truth or about an error carries one label block. The block answers four questions: how is this known (`basis`), where does it stand (`status`, `verdict`), who looked (`label_state`, `label_by`, `reviewers`, `agree`), and why was it filed (`reason_code`). The vocabularies are closed: a value outside them is a validation error.

The machine-readable form is [`packages/python/hrlwm/schema/labels.json`](../../packages/python/hrlwm/schema/labels.json) (enums) and [`packages/python/hrlwm/schema/reasons.tsv`](../../packages/python/hrlwm/schema/reasons.tsv) (reason codes). The Lean mirror is [`packages/formal/core/Hrlwm/Basis.lean`](../../packages/formal/core/Hrlwm/Basis.lean) and [`Evidence.lean`](../../packages/formal/core/Hrlwm/Evidence.lean). A unit test (`benchmarks/tests/test_labels.py`) fails when the Lean constructors and the Python files differ, so there is one vocabulary, not three.

## Where the block lives

* In JSON rows (benchmark cases) it is an object under `label`.
* In TSV rows it is flat columns with the same names.
* `kind` says what the row is: `record`, `name`, `claim`, `param`, `finding`, `gap`, `verdict`, `case` or `provision`. `layer` says where it lives: `raw`, `pack`, `book` or `bench`.

## Fields

| Field | Values | Meaning |
|---|---|---|
| `basis` | `proved`, `executed`, `mechanical`, `model`, `human`, `curated` | How the claim is known. Derived from the evidence form for findings; never typed to make a row look stronger. |
| `status` | `candidate`, `confirmed`, `rejected`, `withdrawn`, `superseded`, `unverified`, `unbound` | Where the row stands. `unbound` is for gap rows only. |
| `verdict` | `real`, `misread`, `intended`, `source_conflict`, `undecidable`, `none` | What a reviewer concluded. `misread` means the extractor or check was wrong; `source_conflict` means sources disagree and both are kept. |
| `reason_code` | a code in `reasons.tsv` | Why a finding or gap exists, or why a row was rejected. Required for `finding`, `gap` and `status=rejected`. |
| `severity` | `high`, `medium`, `low`, empty | |
| `label_state` | `unreviewed`, `single`, `double_blind`, `adjudicated`, `gold` | The review ladder, in this order. `single` is one reader. |
| `label_by` | free text | Labeller id: `agent-<name>`, `human-<initials>`, `rule-<id>`, `kit-author`. |
| `agree` | `k/n` | How many of `n` samples or readers agree. `1/1` for a single reading. Never a probability. |
| `reviewers` | list of `{by, role, blind, ...}` | `role` is `first`, `second`, `third` or `arbiter`. |
| `quote_match` | `exact`, `normalised`, `variant_folded`, `not_found`, `none_given` | Outcome of the quote ladder. |
| `evidence_form`, `lean_decl` | | For `basis=proved`: the evidence constructor and the Lean declaration that proves it. |

### Basis

| Value | Meaning | Example |
|---|---|---|
| `proved` | The Lean kernel evaluates it (`decide +kernel`) and the declaration is named. | an event year outside a life span |
| `executed` | A deterministic compiled check ran: `native_decide`, a Lean, Rust or Python program. Trusted, not kernel-checked. | a sha1 compared with the file on disk |
| `mechanical` | A deterministic script or regex over text, no model. | a gap row written by the record builder |
| `model` | A model's reading. | a typed answer from a model |
| `human` | A person. | a reviewed gold case |
| `curated` | A hand-entered table row with its source cited. | a row of `names.tsv` |

Many of the repository's Lean checks end in `native_decide`, which the kernel does not verify, so they are `executed`. `proved` is for statements the kernel evaluates (`decide +kernel`) and that are listed by `hrlwm audit` with no extra axiom: the integer evidence forms, the generated citation and reference theorems.

## Rules

A validator (`hrlwm.schema.validate_row`) checks these. A row that breaks one is invalid.

1. `basis=proved` needs an evidence form that proves (`outsideLife`, `yearRangeInverted`) and a `lean_decl`; when the set of built declarations is supplied, the name must be in it.
2. A `model` row is not `confirmed` before `label_state` reaches `double_blind`.
3. A `confirmed` row of a quote-bearing kind (`claim`, `finding`, `name`) needs `quote_match` of `exact`, `normalised` or `variant_folded`.
4. `status=unbound` is for `kind=gap` and a gap row always has `status=unbound` and a `reason_code`.
5. `label_state=gold` needs a human reviewer entry; `double_blind` and `adjudicated` need at least two reviewer entries.
6. A source conflict is recorded, never proved.

`strength` (`strong`, `medium`, `weak`) is derived by a published function (`hrlwm.schema.strength`): a row that is not `confirmed` is `weak`; `proved`, `executed` and `mechanical` rows are `strong`; `human` and `curated` rows are `strong` once adjudicated, else `medium`; a `model` row is `medium` only after a double-blind reading in which every sample agrees, or after adjudication, else `weak`. Do not store a model's own confidence.

## Evidence forms

`Hrlwm.Evidence` (Lean) lists one constructor per kind of finding, carrying exactly what its check needs. `check` says whether the defect is present, `basis` says how that is known, `reason` names the reason code.

| Form | Basis | Reason code |
|---|---|---|
| `outsideLife born died when` | `proved` | `life_outside_span` |
| `yearRangeInverted lo hi` | `proved` | `year_range_inverted` |
| `sourceHashMismatch stored actual` | `executed` | `source_hash_mismatch` |
| `quoteMissing text quote` | `executed` | `quote_missing_in_text` |
| `sourceConflict a b` | `curated` (recorded only) | `source_conflict` |
| `modelReading quote why` | `model` (recorded only) | `model_reading` |

This is a skeleton: the forms cover rules that exist today. A new rule adds its form.

## Reason codes

`reasons.tsv` has one row per code: `code`, `family`, `stage`, `definition`, `example`. The family is a function of the code. Stages: `raw` (record builder), `quote` (quote ladder), `check` (findings), `mutation` (kill reasons), `world` (reference checks, [world model](world-model.md)) and `read` (reading layer, [reading layer](reading-layer.md)). `hrlwm reasons list [--stage S]` prints the table. Add a code by adding a row, the Lean constructor in `Basis.lean` (same order) and, if it has a family not yet used, the family in both places; the test fails until all agree.

## Migrated benchmark cases

The cases in `benchmarks/evals/historical/pack-world/eval/bench` used `label_by` and `trang_thai_nhan` at the top level. They now carry the label block under `label`. The mapping is one to one and `hrlwm.bench.cases.unmigrate_case` restores the old fields exactly.

| Old | New |
|---|---|
| `label_by: agent-*` | `label.basis: model`, `label.label_by` unchanged, one reviewer entry with role `first` |
| `label_by: kit-author` | `label.basis: curated` |
| `trang_thai_nhan: chua_doi_chieu_doc_lap` | `label.label_state: single`, `label.status: unverified` |

No case has had an independent second reading, so none is above `single`. `expected.verdict` (the case's ground truth) and `provenance` are unchanged.

## Content-anchored ids (`fid`)

An id says "is this the same thing as in the last run?" without asking where it sits. A `fid` is the first 12 hex digits of the sha256 of `fid1/<norm>|<kind>|<subject>|<anchor>|<target>|<reason>`, where `anchor` is the sha256 of the normalised text the thing rests on (NFC, then dropping spaces, punctuation, symbols and control characters), `subject` is the source id, and `norm` (`n1`) names the normalisation. Changing a word changes the id; moving a line, renaming a file or re-flowing markup does not. Copies of identical text in one source are numbered (`#2`, `#3`); two different canonical strings with the same 12 digits stop the build (`Collision`). Code: `packages/python/hrlwm/ids.py`; conformance: `benchmarks/conformance/fid.tsv`.

Migration from the line-based ids:

* The location id of a record (`toan-thu:本紀.txt:428`, column `ma` of `records.tsv`) and the human ids of curated rows (`lc.*`, `vh-*`) are **unchanged**; they stay the join key. The `fid` of each record is in `build/<pack>/fids-records.tsv`, of each claim in `fids-claims.tsv`.
* `gap_id` was a hash of the subject (which holds the line number), so it changed whenever a line moved. It is now the gap's `fid`. Every existing `gap_id` therefore changes once; a verdict keyed on an old `gap_id` does not carry over. The gap table gains an eighth column `anchor_sha256`.
* `records.tsv` and `pack.lock.json` are byte-identical to before; the pack was not re-released.
* New reason codes and one family and two stages: stage `world` (family `reference`: `ref_dangling`, `ref_wrong_kind`, `ref_not_yet_valid`, `ref_no_longer_valid`, `ref_not_yet_known`) and stage `read` (`uncited_fact`, `jev_low_agreement`, `jev_low_probability`, `jev_request_failed`, `provision_contradicted`, `span_not_in_sentence`). The Lean `ReasonCode`, `Family` and `Stage` mirror them and the test keeps them equal.

## Not yet built

`reviewers` entries are written only by `hrlwm review`; `screen_flags` is named in the schema and nothing writes it. Parquet export, ingesting check findings into triage, and a human-labelled gold set are not built (the gold file is empty).

## Quote ladder

`quote_match` records which rung of the ladder found a quote in the line it is cited from. Rungs are tried in order: `exact` (verbatim substring), `normalised` (equal after Unicode NFC and dropping spaces, punctuation, symbols and control characters), `variant_folded` (equal after also folding the character variants in [`variant-fold.tsv`](../../packages/python/hrlwm/bind/variant-fold.tsv), for example 爲 and 為), `not_found`. A row with no quote is `none_given`, which is not a miss. A `not_found` quote becomes a `quote_not_found` gap row; a locator that names no existing line becomes `locator_missing`.

The ladder checks that words occur in a line, not that they support a claim, and it never looks at a translation or gloss. Run it with `python3 -I packages/tools/historical/quote-ladder.py`; see [pipeline](pipeline.md).
