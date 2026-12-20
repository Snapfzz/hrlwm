# Counterexamples

Deliberately wrong inputs for the pack's file-reading rules. `lake exe check` (section "Tự kiểm") feeds each file to the matching rule and fails if the rule does not catch it. They run against the pack data in `packs/dai-viet-1516-1631/`.

| Directory | Rule it exercises |
|---|---|
| `raw-layer/` | raw-layer record checks (structure, years, order, sha1) |
| `era-names/` | era-name checks against the corpus |
| `leap-month/` | leap-month table checks |
| `citation/` | quotation matching |

A counterexample is a test, not a proof. Add one with every new rule that reads a file.
