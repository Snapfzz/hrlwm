<p align="center"><a href="https://snapfzz.com/hrlwm"><img src="governances/assets/hrlwm.svg" width="112" height="112" alt="HRLWM Community Edition"></a></p>

# HRLWM

**Historical Realism & Literary World Model** · [Apache-2.0](LICENSE) · [Changelog](governances/CHANGELOG.md)

> **Status: experimental.** APIs, data formats, rules and pack contents may change without notice. The evaluation gates are not met yet. Do not use the model or its data as a verified historical reference.

## Purpose

HRLWM is a kit for training a world model as efficiently as possible. Language models and decision models (for example Jev) act as the **reading layer**: they read text and report what it says. They do not decide what is true. Lean rules and cited data decide truth, and an independent benchmark measures how well the whole thing works. Each part has one job:

* **Reading layer (LLM, decision model).** Finds who, where, when and what a sentence claims. Cheap, fast, and wrong sometimes, so every reading is cached, voted and checked against the sentence it came from.
* **Code.** Does the numbers, dates and arithmetic.
* **Lean and cited data.** Decide. A claim is accepted only if it matches a cited row of the world, and the rule that checks it is a theorem or an executed check.
* **Independent benchmark.** Written by someone who never sees the detector, reviewed before use, and run once on held-out cases. It reports misses as misses.

This is a method and a toolchain, not a claim of accuracy. The evaluation gates are not met yet, and the numbers the repository reports are listed with their denominators. The practical process is in `.claude/skills/hrlwm-train/SKILL.md`.

HRLWM is a Rust engine with a Python SDK for recording evidence, replaying world state and comparing simulations. A checkpoint fixes the information available to an experiment. Branches let you try different decisions from that checkpoint while preserving the original history.

[Architecture](governances/docs/architecture.md) · [Formal layer](packages/formal/README.md) · [Evaluation](benchmarks/evals/README.md) · [Benchmarks](benchmarks/performance/README.md) · [Contributing](governances/CONTRIBUTING.md)

## Physical plausibility for novels · planned

A book can ask whether a river could have overtopped its banks in a particular scene. HRLWM checks which places, dates and evidence apply. The proposed book adapter passes measured or explicitly assumed conditions to [PhysZ](https://github.com/Snapfzz/physz) for a separate physical assessment. A plausible mechanism cannot establish that a flood occurred. HRLWM remains usable without PhysZ. See the [integration plan](governances/plans/README.md#physical-plausibility-for-novels).

## Installation

Building from source requires Python 3.11 or later, stable Rust with Cargo and a C compiler for bundled SQLite. The following commands install the SDK in a virtual environment on Unix.

```sh
git clone https://github.com/Snapfzz/hrlwm.git
cd hrlwm
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

## First model: Vietnamese history, with its neighbours

The first world model is a model of Vietnamese history: **Đại Việt, 1516–1631**. It covers the Lê restoration, the Mạc dynasty and the early Trịnh–Nguyễn period. The model also takes in the neighbouring countries through their own sources that mention Đại Việt:

| Area | Sources |
|---|---|
| Đại Việt | Đại Việt sử ký toàn thư, Khâm định Việt sử thông giám cương mục, Đại Nam thực lục tiền biên, Đại Nam liệt truyện tiền biên and other Vietnamese chronicles |
| Ming China | Ming History (明史) and related Ming records, including frontier gazetteers of Guangxi, Guangdong and Yunnan |
| Joseon Korea | Annals of the Joseon Dynasty (朝鮮王朝實錄), 1512–1638 |
| Champa, Ryukyu | Entries in the sources above that concern Đại Việt |
| Europe | Early printed accounts, for example Cristoforo Borri (1633), and Philippine and East Asian records in English translation |

The model has three parts:

- A Lean 4 formal layer: the domain-neutral core in `packages/formal/core` and the pack in `packages/formal/packs/dai-viet-1516-1631`. It holds real people, sourced chronicle claims with their variants, calendars and era names, leap months, geography and units.
- The pack's data: verbatim sources and a raw layer of about 73,000 deduplicated records, each tied to its source line by sha1.
- Executable checks over both.

The checks test the data against rules; they are not proofs of world properties. The mechanical ledger counts about 325,000 parameters. That count is not audited, and the pack does not reach the one-million-value floor of [governances/plans/historical.md](governances/plans/historical.md).

See [formal](packages/formal/README.md), the [pack manifest](packs/dai-viet-1516-1631/PACK.md) (scope, provenance and the rights status of each source) and [book integration](governances/docs/book-integration.md).

```sh
python3 -I packages/tools/historical/pack.py fetch    # pack data: release asset, checked against pack.lock.json
bash packages/tools/historical/build-model.sh         # fetch, rebuild the raw layer, quote ladder, manifest, verify, generated-Lean sync, Rust re-derivation, build, audit and check
```

The world is written as a code of provisions: each fact has a path id, a content id, a quote, a label and a validity interval, and references between them (a person present must be alive, an object held needs custody at that scene, knowledge needs a fact known by then) are checked by the Lean kernel. A book writes a scene spec first and prose second; the spec is checked by the kernel, the prose by the reading layer ([world model](governances/docs/world-model.md), [reading layer](governances/docs/reading-layer.md); the reading layer has only been run on synthetic fixtures).

Every row that makes a claim carries one [label block](governances/docs/labels.md) with closed vocabularies and reason codes; the pack tools write what they drop as gap rows, check quotes by a ladder, and record a manifest that `hrlwm reproduce` rebuilds and compares. See [pipeline](governances/docs/pipeline.md), which also covers the generated Lean (cited lines, citations), `hrlwm audit` (axioms of every `proved` theorem), triage with carry-over, blind review and the empty gold set, the Rust re-derivation (`hrlwm rederive`) and exports (`hrlwm export`; TSV and SQLite, no parquet).

The pack's data is not committed. It ships as a release asset (`pack-dai-viet-1516-1631-v<version>`) whose sha256 is pinned in `packs/dai-viet-1516-1631/pack.lock.json`.

## Quickstart

### Explore the same past twice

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

Keep the database file to persist beyond this example. A checkpoint identifies a prefix in that database. A copied checkpoint string alone cannot reconstruct a world. The [grain demo](packages/examples/grain.py) shows how to compute actions from live balances using `simulate`.

### Fit and restore a model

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

The model stores a cutoff tick and two floating-point values in SafeTensors. The example demonstrates the interface on a short trend. Its score provides no evidence of historical accuracy. [Window selection](packages/examples/optimize.py) performs one-off optimization in Python and calls Rust for every fit and prediction.

## Rust CLI

```sh
cargo test --locked
cargo build --release --locked --bin hrlwm-engine
printf '1 5\n2 7\n' | target/release/hrlwm-engine fit drift.safetensors
printf '3\n4\n' | target/release/hrlwm-engine predict drift.safetensors
```

The last command prints 9 and 11 on separate lines. Fit writes to the supplied path, replacing an existing file. The CLI and Python SDK exchange the same model bytes. Rust applications can use `hrlwm::model::Drift` and `hrlwm::world::World` with default features and no Python runtime.

## Architecture

| Component | Responsibility |
|---|---|
| [Domain](packages/domain/src/) | Evidence visibility, inventory rules and step proposals |
| [Journal](packages/journal/src/) | SQLite transactions, event integrity, checkpoints and branches |
| [Forecast](packages/forecast/src/) | CPU training, prediction and SafeTensors codec |
| [Core](packages/core/src/) | Public Rust API and coordination between rules and storage |
| [CLI](packages/cli/src/) | Fit and predict from standard input |
| [Rederive](packages/rederive/src/) | Independent Rust re-derivation of the raw layer and the shared conformance vectors |
| [PyO3 bindings](packages/bindings/src/) | Native Python extension and batch conversion |
| [Python SDK](packages/python/hrlwm/) | Input preparation, experiment orchestration, policy callbacks and evaluation |

The [event journal](governances/docs/storage.md) stores world history in SQLite. The Drift model uses separate SafeTensors files. The [research notes](governances/docs/research/related-work.md) compare the semantics with other simulation frameworks.

## Verification

From the checkout with the virtual environment active, run the following commands.

```sh
python -m pip install 'maturin>=1.9,<2'
make check
make demo
```

`make check` builds the extension, runs Rust and Python tests, measures three independent databases and evaluates the core contract. The [reference run](benchmarks/performance/reference.json) records the environment and raw timings for 1,000 synthetic claims per database. The tests cover restart, branch isolation, delivery timing, rollback and forecast accuracy on synthetic data.

## License

[Apache-2.0](LICENSE) covers the code. External datasets retain their own licenses.
