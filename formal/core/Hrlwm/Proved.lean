import Lean
/-!
# HRLWM · The `proved` tag

`@[proved] theorem name : ... := by decide +kernel` marks a theorem that a label `basis = proved` may point at.
The tag changes nothing about the theorem. `lake exe audit` (see `Audit.lean`) lists every tagged theorem of the
imported modules and prints the axioms each one depends on; a proved theorem may depend on `propext`,
`Classical.choice` and `Quot.sound` and nothing else. In particular the axiom that `native_decide`
introduces is refused: a `native_decide` check is an executed check, not a proof.
-/
open Lean

initialize provedAttr : TagAttribute ←
  registerTagAttribute `proved "theorem that a basis=proved label may cite; audited for axioms by `lake exe audit`"
    (validate := fun declName => do
      match (← getEnv).find? declName with
      | some (.thmInfo _) => pure ()
      | _ => throwError "@[proved] is for theorems, and {declName} is not one")
