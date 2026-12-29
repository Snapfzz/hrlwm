# Engine architecture

## Purpose

HRLWM is a kit for training a world model as efficiently as possible. Language models and decision models (for example Jev) are the reading layer: they turn sentences into structured claims (who, where, mode, custody change, knowledge). They never decide truth. Numbers, dates and arithmetic are done in code. Lean rules and cited data decide whether a claim fits the world. An independent benchmark, written without sight of the detector, measures the result. The engine, the formal layer and the pipelines below are the parts of that kit. The results reported in this repository are experimental and are given with their denominators; nothing here is a claim of general accuracy.


## Dependency boundaries

Arrows show direct workspace dependencies. The domain, journal and forecast libraries each build independently.

```mermaid
flowchart TD
    SDK[Python SDK] --> Bindings[PyO3 bindings]
    Bindings --> Core[Rust API]
    Core --> Domain[Domain]
    Core --> Journal[Journal]
    Core --> Forecast[Forecast]
    CLI[CLI] --> Forecast
```

For a transfer, the core opens a journal transaction and supplies a decision function. The journal checks the expected head when supplied and exposes a read of the locked prefix. Domain rules validate the transfer against the projected inventory. The journal commits the returned events together. A claim needs only field validation and can skip loading the prefix. A rejected decision or failed insert rolls back the transaction.

The forecast crate owns the numerical model and isolates tensor encoding in its codec. The CLI uses this crate directly. The public Rust library re-exports it as `hrlwm::model`. In the SDK, `data` validates observations, `learning` calls the native model, `metrics` scores holdouts, `checkpoint` handles checkpoint JSON, `core` wraps world commands and `runtime` coordinates policy callbacks through `World.step`.

The [boundary tests](../../benchmarks/tests/test_boundaries.py) check the Cargo dependency graph and stale-write rejection.

## Formal layer and historical packs

The formal layer is separate from the engine. It is Lean 4 code that checks data against rules. Nothing in the Rust engine or the Python SDK depends on it.

```mermaid
flowchart TD
    Book[Book world: fiction, chapters, plot rules] --> Pack
    Book --> CoreL
    Pack[Pack Lean: DaiViet] --> CoreL[Core Lean: Hrlwm]
    Pack --> Data[(packs/dai-viet-1516-1631)]
    Tools[packages/tools/historical, benchmarks/evals/historical] --> Data
    Tools --> Book
```

* `packages/formal/core` holds domain-neutral rules. It knows no region, period or person.
* `packages/formal/packs/<pack>` binds the core to one body of real-history data: a real-person type, sourced life data, evidence rules and report sections. A pack contains no fiction.
* `packs/<pack>/` holds the data the pack reads: sources, raw records, tables. It carries its own version and provenance record in `PACK.md`.
* `packages/python/hrlwm/{schema,bind,pack,bench,gen,world,jev,export}` and `ids.py`, `audit.py`, `triage.py`, `review.py`, `rederive.py` are pure-Python pipeline modules used by the pack tools (labels and reason codes, content-anchored ids, gap rows, quote ladder, hashing and manifest, mutation classification, the Lean generator, the world model, the reading layer, exports, audit, triage, review). They do not need the native extension and nothing in the engine depends on them; the link to Lean is the files on disk and the shared [conformance vectors](../../benchmarks/conformance/README.md). See [labels](../../docs/labels.md) and [pipeline](../../docs/pipeline.md).
* `packages/rederive` is the one Rust crate outside the engine: an independent re-derivation of the raw layer and the shared conformance vectors. It is in the workspace but depends on nothing else in it.
* The world is a code of provisions with validity intervals and typed references that the kernel checks ([world model](../../docs/world-model.md)); generated Lean (cited lines, citations, provisions) is separate from handwritten Lean ([pipeline](../../docs/pipeline.md#generated-lean)).
* A book or other fiction layer sits outside this repository (a synthetic example is in `packages/examples/book-world`). It depends on the core and the pack, defines its own people and events, and may add rules over both. See [book integration](../../docs/book-integration.md).

The boundary is by data: a rule that reads only real-history data belongs to the pack, and a rule that reads fiction belongs to the book. The pack never imports a book. The checks are executable tests. `native_decide` evaluates a Boolean function; it does not prove a property of the world.

## Experimental questions

At a fixed date, what could a particular actor have learned from the evidence available in a specific edition of the world? Starting with that same state, how would two resource policies change inventories? How well does a learned transition predict observations that arrived later?

These are three evaluations. Visibility depends on deliveries. Simulation depends on rules. Forecast quality depends on unseen observations. A convincing generated account is insufficient evidence for any of the three.

## Executable semantics

Let E(b,s) be the first s committed events of branch b. A checkpoint contains b, s, digest and schema. Starting from the SHA-256 of the UTF-8 string `hrlwm/event-stream/1`, hash the previous lowercase hexadecimal digest concatenated with the stored UTF-8 payload for each event. Preserve the exact bytes. The engine checks sequence continuity, event identity and hashes on open and prefix reads. An externally retained checkpoint detects a shortened or rewritten prefix when that checkpoint is checked. Back up the database separately.

* Knowledge at tick t and cut s includes each claim whose tick is at most t and whose record belongs to E(b,s). A named actor additionally requires a delivery within the same prefix at or before t. The delivery must reference an existing claim and cannot predate it. No inference about belief or truth follows from delivery. A missing delivery means unknown to that actor under this data model.
* A later claim may describe an earlier date. Contradictory source values coexist. Preserve both IDs. Updating an inventory in the past would change subsequent spending, so the runtime rejects it. Fork before the disputed action to test a different history.
* Resource balances fold issue and transfer events in sequence order. Issuance creates stock. A positive integer transfer between distinct accounts conserves stock and must be affordable. Steps advance beyond the latest resource tick. The transaction includes the step marker and all ordered actions. If one action fails, the whole tick rolls back. Earlier ticks in the plan remain committed.
* A dynamic Python policy reads a fixed checkpoint and submits actions against that checkpoint. Rust refuses a stale head. Keep callbacks pure because external side effects cannot be rolled back. A precomputed plan crosses the binding once. Each tick still commits separately. Use a separate connection per thread.
* Drift fits the arithmetic mean of consecutive slopes. For observations (tᵢ,yᵢ), rate = mean((yᵢ − yᵢ₋₁)/(tᵢ − tᵢ₋₁)). Predict yₙ + rate × (t − tₙ) for t > tₙ. Intervals get equal weight. This can amplify short noisy intervals. Compare with predicting yₙ unchanged. The caller must choose an authorized training view. The scalar fit cannot infer source availability from ticks alone.

## Research and runtime boundary

Python imports and normalizes source material, prepares arrays, proposes hyperparameters, schedules experiments, aggregates metrics and reviews exceptions. The example selects a lookback window using rolling validation and holds the final two points aside. Rust implements fitting, prediction, tensor validation, journal replay, transition checks and commits.

The journal bridge uses JSON. Drift exchanges SafeTensors bytes and loads the model once per prediction batch. See [storage formats](../../docs/storage.md).
