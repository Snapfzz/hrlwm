# Contributing to HRLWM

## Local development

Use stable Rust with rustfmt, a C compiler, Python 3.11 or later and Make. From the root of a checkout, create an isolated environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'maturin>=1.9,<2'
cargo fmt --all --check
make check demo wheel
PYTHONPATH=python python -m examples.optimize
python -m quality.benchmarks.capacity
```

Make builds a release extension into the SDK directory and sets PYTHONPATH for its commands. Run `make native` after Rust edits and export `PYTHONPATH=python` when invoking the checkout directly. Unset it when testing a wheel outside the repository.

## Repository map

| Location | Contents |
|---|---|
| crates/core | Public Rust API and world operations |
| crates/domain | Resource and knowledge rules |
| crates/journal | SQLite persistence, transactions and integrity |
| crates/forecast | Numerical model and tensor codec |
| crates/cli | Standalone hrlwm-engine executable |
| crates/bindings | PyO3 extension packaged by maturin |
| python/hrlwm | Public SDK and experiment orchestration |
| quality/tests | Cross-language contracts and integration tests |
| quality/benchmarks | Workloads, capacity estimates and reference results |
| quality/evals | Acceptance protocol and executable gate |
| examples | Runnable synthetic experiments |
| docs | Implemented behavior and persisted formats |
| docs/research | Literature comparisons and sizing analysis |
| [plans](plans/) | Pending work, design proposals and roadmap |

## Changes and review

Read the [evaluation contract](quality/evals/README.md) before changing a model. Specify inputs, split, baseline and rejection criteria before measuring. Keep fixtures synthetic or include provenance and usage rights. Place Rust unit tests beside their modules and Python integration tests in quality/tests. Include a regression case for behavior changes.

Submit a focused pull request with the affected contract, commands run and results. For performance changes include raw samples on matched hardware. Explain any compatibility impact using the [release policy](CHANGELOG.md). Keep generated binaries, local databases and credentials out of commits.
