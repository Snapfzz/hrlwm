# Contributing to HRLWM

## Local development

Use stable Rust with rustfmt, a C compiler, Python 3.11 or later and Make. From the root of a checkout, create an isolated environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'maturin>=1.9,<2'
cargo fmt --all --check
make check demo wheel
PYTHONPATH=packages/python python -m packages.examples.optimize
python -m benchmarks.performance.capacity
```

Make builds a release extension into the SDK directory and sets PYTHONPATH for its commands. Run `make native` after Rust edits and export `PYTHONPATH=packages/python` when invoking the checkout directly. Unset it when testing a wheel outside the repository.

`make check` builds the extension, runs Rust and Python tests, measures three independent databases and evaluates the core contract. The [reference run](../benchmarks/performance/reference.json) records the environment and raw timings for 1,000 synthetic claims per database. The tests cover restart, branch isolation, delivery timing, rollback and forecast accuracy on synthetic data.

## Repository map

| Location | Contents |
|---|---|
| packages/core | Public Rust API and world operations |
| packages/domain | Resource and knowledge rules |
| packages/journal | SQLite persistence, transactions and integrity |
| packages/forecast | Numerical model and tensor codec |
| packages/cli | Standalone hrlwm-engine executable |
| packages/bindings | PyO3 extension packaged by maturin |
| packages/rederive | Independent re-derivation of the raw layer; conformance vectors in Rust |
| packages/python/hrlwm | Public SDK and experiment orchestration |
| packages/formal/core | Lean 4 package `hrlwm`: domain-neutral rules |
| packages/formal/packs/dai-viet-1516-1631 | Lean 4 package `dai-viet`: Đại Việt pack rules, report and counterexamples |
| packs/dai-viet-1516-1631 | Pack data and `PACK.md` (version, provenance, rights, counts) |
| packages/tools/historical | Source fetchers, raw-layer builder, quote ladder, generators for pack files |
| packages/python/hrlwm/{schema,bind,pack,bench,gen,world,jev,export} and `ids.py`, `audit.py`, `triage.py`, `review.py`, `rederive.py` | Pipeline modules: label schema and reason codes, content-anchored ids, gap rows and quote ladder, hashing and manifest, case labels and mutation classification, Lean generator, world model, reading layer, exports, audit, triage, review; `hrlwm` command line |
| benchmarks/conformance | Test vectors shared by Python, Rust and (for sha1 and NFC) Lean |
| packages/examples/book-world | Synthetic book world: provisions, three chapters with scene specs, seeded bad specs, a Lake package |
| benchmarks/gold | Gold set (empty) and a marked sample |
| benchmarks/evals/historical | Bench and mutation runners, plan, old evaluation records |
| .claude/skills | Agent skills: `hrlwm`, `hrlwm-lean`, `hrlwm-eval`, `hrlwm-train` |
| benchmarks/tests | Cross-language contracts and integration tests |
| benchmarks/performance | Workloads, capacity estimates and reference results |
| benchmarks/evals | Acceptance protocol and executable gate |
| packages/examples | Runnable synthetic experiments |
| docs | Usage: guides, commands, implemented behavior and persisted formats |
| governances/docs | Architecture |
| governances/docs/research | Literature comparisons and sizing analysis |
| [plans](plans/) | Pending work, design proposals and roadmap |

## Lean and the historical pack

Install Lean through [elan](https://github.com/leanprover/elan). The toolchain is pinned in `packages/formal/core/lean-toolchain`.

```sh
cd packages/formal/core && lake build
cd ../packs/dai-viet-1516-1631 && lake build && lake exe check
cd ../../../.. && PYTHONPATH=packages/python python3 -m hrlwm audit all && PYTHONPATH=packages/python python3 -m hrlwm gen check
```

A pack change must keep `check` at exit 0. Add a counterexample to `packages/formal/packs/dai-viet-1516-1631/counterexamples` with each new rule that reads a file. Bump the pack version in `PACK.md` when data or rules change, and record provenance and usage rights for each new source; mark rights **unverified** rather than guessing. Do not put fictional people or story events into a pack. Rebuild `packs/*/records/records.tsv` with `packages/tools/historical/build-records.py`, never by hand. A new drop or skip in a stage needs a reason code in `packages/python/hrlwm/schema/reasons.tsv` (and the Lean constructor in `packages/formal/core/Hrlwm/Basis.lean`); see [labels](../docs/labels.md) and [pipeline](../docs/pipeline.md). Generated Lean (`DaiViet/Gen*`, an example world's `Gen/`) is never edited by hand: run `hrlwm gen lean` (or `hrlwm world gen --world DIR`) and commit the result; a test fails when it is stale. New Lean code must pass `hrlwm audit all` (no `sorry`, `axiom`, `implemented_by`, `extern`; no `native_decide` in generated files; `@[proved]` theorems with no extra axiom). Code that exists in two languages gets a vector in `benchmarks/conformance/`. Tag releases as before: the pack version does not move the engine tag.

The skills in `.claude/skills` document the workflow for agents: `hrlwm` (layers and principles), `hrlwm-lean` (Lean model and checks), `hrlwm-eval` (independent evaluation, bench and mutation runs), `hrlwm-train` (training with a reading layer). A book is written from the [world model](../docs/world-model.md): scene spec first, then prose. Fiction layers outside this repository follow the [book integration](../docs/book-integration.md) guide.

## Changes and review

Read the [evaluation contract](../benchmarks/evals/README.md) before changing a model. Specify inputs, split, baseline and rejection criteria before measuring. Keep fixtures synthetic or include provenance and usage rights. Place Rust unit tests beside their modules and Python integration tests in benchmarks/tests. Include a regression case for behavior changes.

Submit a focused pull request with the affected contract, commands run and results. For performance changes include raw samples on matched hardware. Explain any compatibility impact using the [release policy](CHANGELOG.md). Keep generated binaries, local databases and credentials out of commits.
