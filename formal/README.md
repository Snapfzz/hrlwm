# Formal layer (Lean 4)

| Package | Path | Library | Contents |
|---|---|---|---|
| `hrlwm` | `formal/core` | `Hrlwm` | Domain-neutral rules: calendar and era names, can chi, citations, evidence sources, raw layer, ledger, gate, life spans, report |
| `dai-viet` | `formal/packs/dai-viet-1516-1631` | `DaiViet` | Historical pack for Đại Việt 1516–1631: real people, evidence rules, Ming history observations, geography, units, chronicle claims, leap months, report sections; executable `check` |

The pack depends on the core by relative path. The pack's data lives in `packs/dai-viet-1516-1631/` (see its `PACK.md`). It is not committed: `python3 -I tools/historical/pack.py fetch` downloads the release asset named in `pack.lock.json`, checks its sha256 and extracts it there.

## Build and check

Lean 4.36.0 through [elan](https://github.com/leanprover/elan) (the toolchain is pinned in `lean-toolchain`).

```sh
python3 -I tools/historical/pack.py fetch    # pack data: release asset, checked against pack.lock.json
cd formal/core && lake build
cd ../packs/dai-viet-1516-1631 && lake build && lake exe check
```

`check` exits non-zero if any rule reports an error. Read the exit code, not the summary line.

## What `native_decide` means here

Most theorems and `example`s end in `native_decide`. That runs a Boolean function and trusts the compiled result. It is an executable test of the data against the rule, not a proof of a property of the world. The counterexample directory holds inputs that the rules must reject.
