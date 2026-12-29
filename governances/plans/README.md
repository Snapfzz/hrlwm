# Development plans

## Storage and compute

[Storage design](storage.md) covers snapshot and tail replay, distributed checkpoints, concurrent writers, cache isolation and hardware evaluation. Compare each backend against the local journal before migration. Require held-out gains over simple baselines and measure CPU and GPU costs on identical inputs before adopting dense training.

A future differentiable backend must keep forward, backward, gradient clipping and optimizer updates in Rust. Python may choose the learning rate. Repeated tensor operations should stay on the selected device. The current JSON journal bridge and byte-based Drift interface suit small fixtures. Use native model handles and typed batches before scaling.

## Historical research

[Historical pack](historical.md) defines scope, growth criteria and formal verification work. Each additional module needs a versioned restore contract and replay equivalence test. Resolve identity mappings before aggregation. Ablate competing mechanisms before attributing explanatory power.

## Physical plausibility for novels

Planned optional integration owned by the [book application](../../docs/book-integration.md). Keep HRLWM, historical packs and the formal checker independent of PhysZ. Start after direct assessments pass the [PhysZ scene contract](https://github.com/Snapfzz/physz/blob/4d4de38dd0a5088f9b54ca9e960d27d6bf9dcfce/governances/docs/WORLD-MODELS.md).

1. **Select evidence.** Use a synthetic scene with a validated location and time. Resolve provision IDs and validity intervals at the selected checkpoint and branch. Keep manuscript text private. Pass a span ID and a literal claim.
2. **Map physical inputs.** Attach a versioned annotation with units, time conversion, source IDs, uncertainty and origin (observed, inferred or assumed). Keep seasonal climate separate from local weather and river observations. Leave unknowns open.
3. **Compare results.** Run the same claim directly and through the adapter. Require matching verdicts, missing conditions and traceable evidence for each model version. Store the report separately from canon and Lean results.
4. **Gate adoption.** Test a river above and below the same bank elevation, a missing vertical datum and a wet season without water levels. Change one branch and add a future observation. Neither may affect the original scene. Verify unchanged replay with the adapter disabled.

Report errors by verdict (plausible, contradicted, insufficient_evidence, unsupported), abstentions and adapter overhead on independently labelled fixtures. Keep reading errors separate from physics errors.
