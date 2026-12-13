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

### Options

`--hrlwm PATH` (or env `HRLWM_REPO`) measures that hrlwm checkout instead of the one the world's `.hrlwm` symlink points to; the symlink is not changed. `--no-gate` prints the gate lines but exits 0. `--loose` scores the old way.

### Gates

After the sheet is written the runner prints one line per family, `GATE <family>: PASS|FAIL (...)`, and exits 1 if any measured family fails (exit 2: refused because inputs are dirty; `--no-gate` makes a failed gate exit 0). A family passes when all hold:

- strict sensitivity (a catch counts only with code evidence) is at least its threshold: G0-G8 use the numbers already in `NGUONG` (G1 also 0.99 correct `value` cases, G7 100%), G9-G16 follow section 10 of the book's `BENCHMARK-WM.md` (100% for G9, G11, G13-G16, 0.95 for G10; G12, whose cell is an error count, and GDD, which is not listed, use the general 0.95);
- no false alarms, measured on at least 5 clean cases. With fewer the line says `FP not measurable` and the gate FAILS: an unmeasured rate is not a pass;
- no broken cases (stale anchors, not applicable, run errors).

`RT` is reported only (`NOT GATED`). A family with no cases is `SKIP`, unless named with `--family`, then it fails. The thresholds live in `NGUONG_MAY` in `bench.py`; the cells the book marks `[YK]` are proposals the author has not approved.

### `van_rieng` scoring

`check --van` prints every `[LỖI]` line of the draft, and a short draft always has some that are not about its prose: data-load errors, `câu có con số đã kiểm '...' không còn trong văn`, heading rules. Counting them made clean prose a false alarm and made a catch case without `expected.code` a catch from any rule.

Strict mode (default) therefore checks a control draft once per chapter heading: the case's own heading (everything up to its first `---` line) with no prose. A `[LỖI]` line counts only if the control run does not also print it (multiset difference, after replacing the draft path). On that remainder, a clean case is a false alarm only if it is not empty; a catch case is a catch only if it is not empty, and `expected.code`, when given, must be found in it. `--loose` keeps the old rule (any `[LỖI]` counts), to compare.

Limits: attribution is by presence, not by meaning. The output does not say which sentence an error is about (most lines cite a rule and a quoted word, not a position), so an error the prose causes but the heading also causes is hidden, and an unrelated rule that fires only because of the prose (for example a banned word in clean prose of another family) still counts as a false alarm for the family under test. `check` prints at most 50 lines of the prose findings; the control is far below that. Cases without a `---` line use their first three lines as the heading. `inject_text` cases are not changed: they run on a real chapter whose baseline is checked to be clean.

## Mutation

```sh
python3 -I quality/evals/historical/mutation.py --world DIR --xuong WORK --ra OUT \
    --plan quality/evals/historical/plans/dai-viet-1516-1631.json --plan DIR/eval/mutation/plan.json --kiem-kho
```

`--kiem-kho` is a dry run: it applies each mutation in memory and lists those that do not apply. Without it the runner copies both repositories and the world to `WORK`, builds, and runs each mutation. `--lop T,W` limits classes; `--nhanh N` sets parallel copies (at most 3).

The runner does not generate mutations. It runs plans. The pack ships a plan for core and pack files; the book ships a plan for its own files. Entry ids are unique across both. A surviving mutant is not a proof of a defect. A suspected equivalent is a heuristic.
