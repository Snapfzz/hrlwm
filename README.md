# HRLWM

**Historical Realism & Literary World Model** · 0.1.0 · [MIT](LICENSE)

[Evaluation contract](EVALUATION.md) · [Raw measurements](benchmarks/reference.json) · [Architecture and prior work](docs/architecture.md) · [State and database research](docs/storage.md) · [Version policy](CHANGELOG.md)

HRLWM is an experimental framework for reconstructing a world from attributed evidence, preserving its history and testing alternative transitions. A run can stop, reopen the same world, inspect what an actor could have learned at a given time and fork the past without changing the parent. A separate learning interface can fit numerical transitions and compare predictions against later observations.

The reference implementation runs on CPU. It contains a resource ledger, claims and delivery events, a branching journal and one small scalar forecasting model. It ships without historical data, prose generation, neural training, GPU kernels or a distributed database.

## Start with evaluation

The [first commit](https://github.com/0xtrou/hrlwm/commit/38f39c5589f1d6e64c2d44c18fad4bef5f1bb716) freezes the evaluation design. The [next commit](https://github.com/0xtrou/hrlwm/commit/8e1a6539f49b80999f5c41fbc5816cbf17edb147) introduces executable checks. Every proposed model should specify its baseline, split and rejection conditions before fitting.

Use a recent stable Rust toolchain, a C compiler for bundled SQLite, Python 3.11+ and Make. On a Unix-like machine with these installed, run the following from a fresh terminal.

```sh
git clone https://github.com/0xtrou/hrlwm.git
cd hrlwm
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'maturin>=1.9,<2'
make check
make demo
python -m examples.optimize
python -m benchmarks.capacity
```

The first build fetches dependencies. `make check` builds the native extension into the source package, runs Cargo and Python tests, benchmarks three fresh databases and runs the core gate. Use `make native` after Rust edits. To install in another environment run `make wheel` and install the resulting wheel from `dist/` with pip. Test that installation outside the checkout to avoid importing the local directory.

A passing core gate covers restart, branch isolation, knowledge cuts, delivery timing, invalid transfers, deterministic replay, model round trips and holdout scoring. Historical validation and independent reviews have separate statuses. See [EVALUATION.md](EVALUATION.md) for research roles, source checks, mutation tests and acceptance criteria.

### First measurement

The [three raw samples](benchmarks/reference.json) use 1,000 sequential synthetic claim writes per fresh local database on a Linux x86-64 worker reporting Intel Xeon Platinum 8573C, Rust 1.100.1 and maturin 1.16.0. Median timings include Python binding costs.

| Operation | Median |
|---|---:|
| Write 1,000 individual transactions | 55.89 ms |
| Read the head checkpoint | 0.032 ms |
| Fork by copying the prefix | 4.96 ms |
| Reopen child and verify events | 7.19 ms |

SQLite uses synchronous FULL. The worker's physical flush behavior was not measured. Final file size was 487,424 bytes after the fork. Replay includes opening the database, checking the chain and fetching events. The workload excludes network, model calls and compression. It measures neither peak memory nor billion-parameter performance.

## Explore the same past twice

The following example uses arbitrary integer ticks and synthetic units. An actor receives one survey. A later edition disagrees about an earlier date. The original cut retains the first survey.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from hrlwm import World, Checkpoint, compare

with TemporaryDirectory() as directory:
    path = Path(directory) / "world.db"
    with World(path) as world:
        world.issue("stock", 1, "store", 20)
        world.claim("c1", 1, "harvest", "low", "synthetic A")
        world.deliver("notice", 2, "c1", "Mai")
        saved = world.checkpoint().dumps()

    with World(path) as world:
        cut = Checkpoint.loads(saved)
        world.claim("c2", 1, "harvest", "normal", "synthetic B")
        assert len(world.claims("harvest", 2, cut)) == 1
        assert len(world.claims("harvest", 2)) == 2
        assert world.claims("harvest", 1, actor="Mai") == []
        assert len(world.claims("harvest", 2, actor="Mai")) == 1
        world.fork("base", cut)
        world.fork("trial", cut)

    with World(path, "base") as base, World(path, "trial") as trial:
        base.run_plan([(3, [("store", "village", 2)])])
        trial.run_plan([(3, [("store", "village", 5)])])
        assert compare(base, trial) == {"store": -3, "village": 3}
```

Keep the database file to persist beyond this example. A checkpoint identifies a prefix in that database. A copied checkpoint string alone cannot reconstruct a world. The [grain demo](examples/grain.py) shows how to compute actions from live balances using `simulate`.

## Fit and restore a model

```python
from hrlwm import Drift, evaluate

model = Drift.fit([(1, 10), (2, 12), (3, 14)])
payload = model.dumps()
restored = Drift.loads(payload)
assert restored.predict_many([4, 5]) == [16, 18]
assert evaluate(restored, [(4, 16), (5, 17)]) == {
    "n": 2, "mae": 0.5, "persistence_mae": 2.5
}
```

The model stores a cutoff tick and two floating-point values in SafeTensors. The example demonstrates the interface on a short trend. Its score provides no evidence of historical accuracy. [Window selection](examples/optimize.py) performs one-off optimization in Python and calls Rust for every fit and prediction.

### Use Rust independently

```sh
cargo test --locked
cargo build --release --locked --bin hrlwm-engine
printf '1 5\n2 7\n' | target/release/hrlwm-engine fit drift.safetensors
printf '3\n4\n' | target/release/hrlwm-engine predict drift.safetensors
```

The last command prints 9 and 11 on separate lines. Fit writes to the supplied path, replacing an existing file. The CLI and Python SDK exchange the same model bytes. Rust applications can use `hrlwm::model::Drift` and `hrlwm::world::World` with default features and no Python runtime.

## Where work happens

| Component | Responsibility |
|---|---|
| [Python SDK](hrlwm/) | Data preparation, training orchestration, configuration search, metric aggregation and policy callbacks |
| [Rust model](rust/model.rs) | CPU fitting, batched inference, SafeTensors encoding and validation |
| [Rust world](rust/world.rs) | Ordered events, validation, transactional steps, forks and visibility projections |
| [PyO3 adapter](rust/bindings.rs) | Python entry points, batch conversion and error translation |
| [Benchmarks](benchmarks/) and [evaluation](evaluation/) | Timings, integrity checks and explicit acceptance status |

The design separates learned weights, resumable training state, disposable inference caches and durable world history. SQLite holds the local event journal. Tensor artifacts live separately. The [storage study](docs/storage.md) derives memory requirements for one billion weights, reviews KV caching and describes a future PostgreSQL, Parquet and object storage design. The [architecture notes](docs/architecture.md) specify transition semantics, current complexity, prior work and limitations.

## Scope and next gates

The intended first research pack covers 1516–1631 in East and Southeast Asia and connected trade networks. Its expansion rule counts at least 1,000 net sourced values per accepted round. These values represent knowledge. Trainable weight counts are tracked separately. The pack, independent review rounds and narrative work are outside this core release.

Before scaling, test snapshot plus tail replay against the reference, crash recovery, concurrent writers and branch isolation. Before adopting dense training, require a held-out improvement over simple baselines and record CPU/GPU cost on the same workload. Before accepting historical claims, apply the evidence and review gates independently of software tests.

See [CHANGELOG.md](CHANGELOG.md) for Semantic Versioning and artifact compatibility. Code is distributed under the [MIT license](LICENSE). Source collections require their own rights and provenance records.
