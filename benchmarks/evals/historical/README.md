# Historical evals

Runners that measure a Lean world model built on `packages/formal/core` and a historical pack. They are independent of the engine gates in [../README.md](../README.md). Both need Lean 4.36.0 (elan) and Python 3.11+, and run with `python3 -I`.

| File | Purpose |
|---|---|
| `world.py` | Finds the world directory, the two repositories and the file layout; maps old case paths to current files |
| `bench.py` | HRLWM Bench: gold cases per family (G0, G1, ...) plus red team; sensitivity and specificity with Wilson intervals |
| `seal.py` | Seals held-out files (one sha256 file per family) and checks them, and checks that dev and held-out share no case id or payload |
| `pack-world/` | A world with no book: a Lake package that builds the pack's own `check`, plus the bench cases for the core and pack rules (G0, G1, G2, G7) |
| `mutation.py` | Runs a committed mutation plan; reports killed and surviving mutants |
| `plans/dai-viet-1516-1631.json` | Mutation plan for core, pack Lean and pack data (274 entries: 262 mutants and 12 neutral edits) |
| `records/` | Old evaluation reports EVAL-02 to EVAL-09, kept verbatim (Vietnamese) |

## World directory

A world is a Lean package with `book.json` (`{"id": "...", "book": ".."}`), a `.hrlwm` symlink to this repository, and an `eval/` directory with `bench/G<n>/dev.jsonl`, `red-team/`, `mutation/plan.json` and `path-aliases.json`. See [book integration](../../../governances/docs/book-integration.md). Pass it with `--world DIR` or `HRLWM_WORLD`.

### Pack world (no book)

`pack-world/` is the smallest world: `book.json` has `"book": null`, its `lakefile.toml` requires `packages/formal/core` and the pack by relative path, and its `check` is `DaiViet.chayKiemGoi`, the function the pack's own `check` calls. It has no chapters and no story rules, so it measures only the core and pack rules. Cases name current hrlwm paths relative to the repository root (`packages/formal/packs/...`, `packages/formal/core/...`, `packs/...`); `world.py` takes any case path that starts with `packages/formal/` or `packs/` as such. The runner makes one worktree, of this repository (the world lives inside it, so `--hrlwm` is not needed), and builds the world from it.

```sh
cd benchmarks/evals/historical/pack-world && lake build && lake exe check       # TỔNG: 0
python3 -I benchmarks/evals/historical/bench.py --world benchmarks/evals/historical/pack-world --out OUT
```

`check` takes `--data DIR` and `--ban-ghi FILE` (a copy of the raw layer). `lake exe export` prints the real-person table for the `query_xuat` cases. Every case carries `provenance`: `moved` (copied from the book's case of that id in `eval/bench/<family>/dev.jsonl`, paths rewritten, the book's copy untouched) or `kit-authored` (a clean case written by the kit, label `kit-author`, not reviewed by a second person). Cases that the book catches with a book rule and the pack alone does not catch are in `pending.jsonl` (never loaded) with the reason.

## Bench

```sh
python3 -I benchmarks/evals/historical/bench.py --world DIR --family G0 --out OUT
```

The runner checks out the committed HEAD of this repository and of the book repository into temporary git worktrees, links the world's `.hrlwm` to the first, builds, applies each case, and restores. It refuses to run if tracked files under `packages/formal/`, `packs/` or the book directory have uncommitted changes. Run G0 first: if the smoke family fails, the measurement path is broken.

Case files name files in the layout they were written for (`core/lean/Hrlwm/X.lean`, `instances/<id>/lean/MortalWorld/X.lean`, `instances/<id>/research/...`, and older `lean/Tram/...`). `world.py` maps them to the current files; when an old file was split, the runner picks the candidate that contains the anchor exactly once.

### Options

`--split held-out` needs `--held-out-dir DIR` (outside the repository). Before it runs a family the runner checks the file against its sealed hash (`eval/bench/<family>/held-out.sha256`, written by `seal.py`; the older single `eval/bench/held-out.sha256` is still read) and that it shares no case id or payload with dev. Only families with a sealed hash are run.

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
python3 -I benchmarks/evals/historical/mutation.py --world DIR --xuong WORK --ra OUT \
    --plan benchmarks/evals/historical/plans/dai-viet-1516-1631.json --plan DIR/eval/mutation/plan.json --kiem-kho
```

`--kiem-kho` is a dry run: it applies each mutation in memory and lists those that do not apply. Without it the runner copies both repositories and the world to `WORK`, builds, and runs each mutation. `--lop T,W` limits classes; `--nhanh N` sets parallel copies (at most 3).

### Kill reasons and the neutral-edit control

Each result gets a reason code (stage `mutation` in [reasons.tsv](../../../packages/python/hrlwm/schema/reasons.tsv)) and is classed by `hrlwm.bench.mutation.classify`:

| Class | Reason codes | Counts toward the kill rate |
|---|---|---|
| right reason | `rejected_by_theorem` (a theorem or `native_decide` example that states the property is false), `rejected_by_check` (the check exits non-zero with its report lines), `output_changed` (class G: the check exits 0 but its output differs from the baseline) | yes |
| wrong reason | `compile_error` (syntax, type or unknown-name error: the mutant is merely malformed), `check_crashed` (non-zero exit with no report) | no |
| void or survivor | `mutant_timeout`, `mutant_survived` | no (survivors are gaps; timeouts leave the denominator) |

A build failure is right-reason only when Lean says a statement is false (`proved that the proposition ... is false`, `evaluated that the proposition ... is false`, or a theorem left at `⊢ False`) and no error says the file is malformed. An unrecognised message counts as `compile_error`, so a new error text can lower the kill rate but never raise it. The report prints the right-reason rate with its Wilson interval and, beside it, the old rate that counted every kill; the gate in the evaluation protocol reads the right-reason rate.

Class `N` holds neutral edits: plan entries with `"expect": "pass"` that add a comment or a blank line and must leave the build and the check green. They are not mutants and do not enter the denominator. The report lists how many passed, and the runner exits 1 if any fails (zero tolerated): a neutral edit that breaks something means the harness or a rule is reading something it should not. The plan holds 12 such edits over core and pack files.

A world with no book (`pack-world`) is supported: the runner copies it to its place inside the private repository copy, so its `check` finds the pack data. The runner does not generate mutations. It runs plans. The pack ships a plan for core and pack files; the book ships a plan for its own files. Entry ids are unique across both. A surviving mutant is not a proof of a defect. A suspected equivalent is a heuristic.
