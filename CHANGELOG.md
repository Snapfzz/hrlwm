# Changelog

## Unreleased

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
