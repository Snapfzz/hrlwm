# Benchmark and evaluation contract · v1

Freeze this contract before implementing or changing a model. It applies to the core, domain packs and learned components. Mark unimplemented capabilities **unassessed**. A fast run never cancels a correctness failure.

## First executable gates

From the repository root, use Python 3.11+ and a clean checkout. Install maturin and Rust as described in README.md. Run `make native` and `cargo test --locked` before the Python gates.

1. Run `python -m unittest discover -s tests -v`. Any failing test blocks publication.
2. Run `python -m benchmarks.run --size 1000 --repeat 3`. Retain the JSON along with commit, environment, record count, seed and raw samples. The fixture is synthetic. Never add it to the historical ledger.
3. Run `python -m evaluation.run`. A nonzero exit blocks the core. A missing runner counts as unassessed.

| ID | Experiment | Acceptance |
|---|---|---|
| P1 | Close storage, open a new process, reconstruct current state from committed events | Exact same values and digest |
| P2 | Fork an earlier checkpoint, change each branch separately | No shared writes or future parent events in child |
| T1 | Correct an observation about the past after a checkpoint | Earlier knowledge cut unchanged, new cut sees correction |
| T2 | Deliver information to one actor after an event | No visibility before delivery or to unrelated actors |
| V1 | Try invalid or insufficient transfers, duplicate IDs and failed writes | Rejection leaves balances and journal unchanged |
| V2 | Repeat a deterministic scenario, compare digests and event order | Exact equality |
| L1 | Fit a small transition model only on older observations, restore parameters, score later observations | No split overlap, finite scores, compare with persistence |
| B1 | Populate fresh databases, measure write, checkpoint, fork and replay, verify state | Positive samples and matching replay digest every run |

Measure wall-clock seconds using a monotonic timer. Include committed writes in ingestion. Keep storage size separate from memory. Record whether model calls, network, compression and disk flushes are included. For a proposed optimization, compare medians on identical hardware and workload against the last accepted version. Investigate regressions over 20% before accepting. First release establishes a reference with no speed claim. Run larger profiles separately. Never project a microbenchmark directly to a whole society.

## Independent evaluation loop

1. **Freeze.** Pin the code SHA, data hashes, accepted baseline, model versions, environment, seeds, simulation horizon, evidence cutoff, holdout and metrics. Write the hypothesis and failure conditions before seeing scores. Do not tune against the sealed test.
2. **Research.** Give each reviewer a fresh isolated context and independent public internet access. No private inputs in public queries. Evidence historian, regional specialist, model engineer and statistician submit separately. Do not share other reports, scores or desired conclusions. Disclose missing roles and simulated reviews.
3. **Check evidence.** Log claim ID, source URL, work, edition, date accessed, exact locator, short original passage, translation, time span, uncertainty, contrary evidence and source dependence. Open the underlying text. Snippets and generated summaries are leads only. Missing sources stay unverified. A single account supports attribution. Preserve dissent. Distinguish event time, time learned by the system and delivery to an actor.
4. **Attack.** After first reports, an independent red team attempts future leakage, missing and duplicated anchors, stale exceptions, invalid actions, state corruption, disconnected provenance, identity collisions and circular evidence. Record every mutant, killed/total, surviving cases and reasons for exclusions. Historical release target ≥95% of non-equivalent mutants with zero critical survivors.
5. **Evaluate.** Run the frozen commands. For probabilistic predictions record Brier or log loss, calibration, uncertainty and simple baselines over rolling time splits. For continuous outcomes report MAE and sample counts. A fork demonstrates model sensitivity. It cannot validate an unobserved historical outcome. Use negative controls, ablations and competing mechanisms.
6. **Repair and replicate.** Fix root causes, update tests, increment version as needed. A new reviewer reruns the changed scope on a new SHA and independently reopens material sources. Two consecutive passing reviews of the same frozen candidate are required for historical acceptance. Changing inputs resets affected gates.
7. **Publish.** Archive raw results, hashes, reviewer limitations, unresolved issues and the decision. Do not silently overwrite prior snapshots or promote generated evidence. No promise of background work substitutes for a recorded run.

## Historical pack only

The initial study covers 1516–1631 inclusive, East and Southeast Asia and connected trade networks. Keep screenplay, manuscript and publishing work separate. Each expansion round must add **at least 1,000 net meaningful atomic values** measured against the latest accepted pack. Recheck after upstream changes. Count only deduplicated, sourced values consumed by queries or checks. Exclude padding, unknowns, generated defaults, synthetic data, derived fields, test fixtures, opaque IDs, repeated editions and training weights. Report the formula and corrections. Growth below target remains incomplete. The historical floor is one million values with a two million target. These are independent of software releases.
