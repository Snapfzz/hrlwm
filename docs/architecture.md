# Architecture and research notes

## A question the engine should answer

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

Python imports and normalizes source material, prepares arrays, proposes hyperparameters, schedules experiments, aggregates metrics and reviews exceptions. The example selects a lookback window using rolling validation and holds the final two points aside. Rust implements fitting, prediction, tensor validation, journal replay, transition checks and commits. A future differentiable backend must keep forward, backward, gradient clipping and optimizer updates in Rust. Python may choose the learning rate. Repeated tensor operations should stay on the selected device. The current JSON journal bridge and byte-based Drift interface suit small fixtures. Use native model handles and typed batches before scaling.

A proposed historical pack should distinguish documented observations, attributed testimony, disputed reconstructions, model estimates and simulated consequences. Give assertions stable identities, normalized units, dated geographic boundaries, alternative names, provenance locators, uncertainty intervals and dependence groups. Keep trade, transport, environmental shocks, institutions, households and individual knowledge as separately testable modules. Record missing data explicitly. For each proposed mechanism specify inputs, state variables, time resolution, allowed effects, invariant, null model and held-out test. Never train on a branch as documentary evidence.

Lean is a candidate for proving restricted properties such as transfer conservation, prefix immutability and visibility rules. A proof requires an explicit correspondence between the executable transition and its formal definition. It cannot authenticate archival material. No Lean proof or historical pack is included here.

## Related work and design choices

| System or research | What to borrow | HRLWM decision |
|---|---|---|
| [MiroFish FAQ, Q19](https://github.com/666ghj/MiroFish/issues/726) | Distinguish retained project, graph and report data from reliable per-round resume. The FAQ describes limits on the latter. | Test cold reopen in a new process and arbitrary committed-prefix forks separately from report generation. |
| [AgentSociety 2](https://agentsociety2.readthedocs.io/en/latest/env_modules/persistence.html) | Environment modules restore dynamic state when resuming a workspace. | Each future module needs a versioned restore contract and a replay equivalence test. |
| [Paracosm](https://github.com/framerslab/paracosm) | Fork an earlier turn from captured artifacts and track ancestry. | Use durable event prefixes so the experiment can start from any retained cut. |
| [Inject, Fork, Compare](https://arxiv.org/abs/2509.13712) | Interventions, branching and comparisons form a useful experimental vocabulary. | Keep cut, horizon and policy inputs fixed except for the intervention. Report per-variable differences. |
| [XTDB time](https://docs.xtdb.com/about/time-in-xtdb.html) | Separate valid time from system history. | A sequence cut approximates system order within a branch. Actor delivery adds an independent visibility rule. This prototype has no general interval algebra. |
| [World Historical Gazetteer](https://github.com/WorldHistoricalGazetteer/documentation/blob/main/content/v4/user-guide/getting-started/concepts.md) | Preserve source-specific geographic assertions through reconciliation. | Retain competing claims and require explicit identity mappings before aggregation. |
| [Artificial Anasazi study](https://www.jasss.org/12/4/13.html) | Question which mechanisms account for apparent historical fit. | Ablate mechanisms and compare against simple forecasts before attributing explanatory power. |

These are source-based comparisons, with no head-to-head performance tests or claim of novelty. The target combination is durable branch history, source-aware revisions, restricted actor views and independently scored transition models. See [the storage decision](storage.md) for replication, recovery and scale.
