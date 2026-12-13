# Development plans

## Storage and compute

[Storage design](storage.md) covers snapshot and tail replay, distributed checkpoints, concurrent writers, cache isolation and hardware evaluation. Compare each backend against the local journal before migration. Require held-out gains over simple baselines and measure CPU and GPU costs on identical inputs before adopting dense training.

A future differentiable backend must keep forward, backward, gradient clipping and optimizer updates in Rust. Python may choose the learning rate. Repeated tensor operations should stay on the selected device. The current JSON journal bridge and byte-based Drift interface suit small fixtures. Use native model handles and typed batches before scaling.

## Historical research

[Historical pack](historical.md) defines scope, growth criteria and formal verification work. Each additional module needs a versioned restore contract and replay equivalence test. Resolve identity mappings before aggregation. Ablate competing mechanisms before attributing explanatory power.
