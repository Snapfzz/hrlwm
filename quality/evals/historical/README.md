# Historical evals

Runners that measure a Lean world model built on `formal/core` and a historical pack. They are independent of the engine gates in [../README.md](../README.md). Both need Lean 4.36.0 (elan) and Python 3.11+, and run with `python3 -I`.

| File | Purpose |
|---|---|
| `world.py` | Finds the world directory, the two repositories and the file layout; maps old case paths to current files |
| `bench.py` | HRLWM Bench: gold cases per family (G0, G1, ...) plus red team; sensitivity and specificity with Wilson intervals |
| `mutation.py` | Runs a committed mutation plan; reports killed and surviving mutants |
| `plans/dai-viet-1516-1631.json` | Mutation plan for core, pack Lean and pack data (262 entries) |
| `records/` | Old evaluation reports EVAL-02 to EVAL-09, kept verbatim (Vietnamese) |

## World directory

A world is a Lean package with `book.json` (`{"id": "...", "book": ".."}`), a `.hrlwm` symlink to this repository, and an `eval/` directory with `bench/G<n>/dev.jsonl`, `red-team/`, `mutation/plan.json` and `path-aliases.json`. See [book integration](../../../docs/book-integration.md). Pass it with `--world DIR` or `HRLWM_WORLD`.

## Bench

```sh
python3 -I quality/evals/historical/bench.py --world DIR --family G0 --out OUT
```

The runner checks out the committed HEAD of this repository and of the book repository into temporary git worktrees, links the world's `.hrlwm` to the first, builds, applies each case, and restores. It refuses to run if tracked files under `formal/`, `packs/` or the book directory have uncommitted changes. Run G0 first: if the smoke family fails, the measurement path is broken.

Case files name files in the layout they were written for (`core/lean/Hrlwm/X.lean`, `instances/<id>/lean/MortalWorld/X.lean`, `instances/<id>/research/...`, and older `lean/Tram/...`). `world.py` maps them to the current files; when an old file was split, the runner picks the candidate that contains the anchor exactly once.

## Mutation

```sh
python3 -I quality/evals/historical/mutation.py --world DIR --xuong WORK --ra OUT \
    --plan quality/evals/historical/plans/dai-viet-1516-1631.json --plan DIR/eval/mutation/plan.json --kiem-kho
```

`--kiem-kho` is a dry run: it applies each mutation in memory and lists those that do not apply. Without it the runner copies both repositories and the world to `WORK`, builds, and runs each mutation. `--lop T,W` limits classes; `--nhanh N` sets parallel copies (at most 3).

The runner does not generate mutations. It runs plans. The pack ships a plan for core and pack files; the book ships a plan for its own files. Entry ids are unique across both. A surviving mutant is not a proof of a defect. A suspected equivalent is a heuristic.
