import DaiViet
/-!
# `lake exe check` of the pack world

Runs exactly the checks of the Dai Viet 1516-1631 pack (`DaiViet.chayKiemGoi`, the same function the pack's own
`check` calls) on the pack's data. There is no book: no chapters, no story rules. Options: `--data DIR`,
`--ban-ghi FILE` (see `DaiViet/Run.lean`). Paths are relative to this directory, which sits four levels
below the repository root.
-/
open DaiViet

def main (args : List String) : IO UInt32 :=
  chayKiemGoi args { data := "../../../../packs/dai-viet-1516-1631/",
                     pv := "../../../../packages/formal/packs/dai-viet-1516-1631/counterexamples/" }
