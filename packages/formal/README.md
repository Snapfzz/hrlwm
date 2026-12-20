# Formal layer (Lean 4)

| Package | Path | Library | Contents |
|---|---|---|---|
| `hrlwm` | `packages/formal/core` | `Hrlwm` | Domain-neutral rules: calendar and era names, can chi, citations, evidence sources, raw layer, ledger, gate, life spans, report |
| `dai-viet` | `packages/formal/packs/dai-viet-1516-1631` | `DaiViet` | Historical pack for Đại Việt 1516–1631: real people, evidence rules, Ming history observations, geography, units, chronicle claims, leap months, report sections; executable `check` |

The pack depends on the core by relative path. The pack's data lives in `packs/dai-viet-1516-1631/` (see its `PACK.md`). It is not committed: `python3 -I packages/tools/historical/pack.py fetch` downloads the release asset named in `pack.lock.json`, checks its sha256 and extracts it there.

## Build and check

Lean 4.36.0 through [elan](https://github.com/leanprover/elan) (the toolchain is pinned in `lean-toolchain`).

```sh
python3 -I packages/tools/historical/pack.py fetch    # pack data: release asset, checked against pack.lock.json
cd packages/formal/core && lake build
cd ../packs/dai-viet-1516-1631 && lake build && lake exe check
```

`check` exits non-zero if any rule reports an error. Read the exit code, not the summary line.

## What `native_decide` means here

Part of the data checks end in `native_decide`; the generated citation and reference theorems and the integer evidence forms use `decide +kernel` instead, which the kernel checks (`hrlwm audit` lists their axioms). That runs a Boolean function and trusts the compiled result. It is an executable test of the data against the rule, not a proof of a property of the world. The counterexample directory holds inputs that the rules must reject.

## Generated and handwritten

`DaiViet/Gen*` (and the core's `Hrlwm/Cite.lean`, `Hrlwm/World.lean` types they use) are split by origin: generated modules are written by `hrlwm gen lean` from the pipeline's tables and carry a header with the sha256 of every input; handwritten modules (`CiteCheck.lean`, `WorldCheck.lean`, `Evidence.lean`) never are. The generated modules and `CiteCheck` / `WorldCheck` (executed cross-checks of the generated tables against `persons` and `loiChep`) form the separate target `DaiVietGen`, built with `lake build DaiVietGen` and not imported by `DaiViet`: a faulted copy of the pack data then still builds and is judged by `lake exe check`, which is what the bench and mutation runner measure. `build-model.sh` and CI build it. They are committed and a test checks they are in sync. See [pipeline](../../governances/docs/pipeline.md#generated-lean) and the [world model](../../governances/docs/world-model.md).

## Audit

`lake exe audit` (core) lists the axioms of every theorem tagged `@[proved]`; `hrlwm audit all` adds a lint that bans `sorry`, `axiom`, `implemented_by`, `extern`, `unsafe` and `opaque`.
