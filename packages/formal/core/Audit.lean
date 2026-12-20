import Lean
import Hrlwm.Proved
/-!
# `lake exe audit`: axioms of every theorem tagged `@[proved]`

    lake exe audit MODULE...        import the modules, list each `@[proved]` theorem with its axioms

Output, one line per theorem and sorted: `<name>\t<ok|BAD>\t<axioms, comma separated>`. Then a summary line
`audit: N proved theorems, B bad`. Exit code 1 when a theorem uses an axiom outside the allowed three, or when no
theorem is tagged in the modules asked for (an audit over nothing is not a pass).
-/
open Lean

def allowedAxioms : List Name := [`propext, `Classical.choice, `Quot.sound]

def provedNames (env : Environment) : Array Name :=
  (env.constants.map₁.fold (fun acc n _ => if provedAttr.hasTag env n then acc.push n else acc) #[]).qsort
    (fun a b => a.toString < b.toString)

/-- `unsafe` because `enableInitializersExecution` is: the tool must run the `initialize` of `Hrlwm.Proved` to see the
tag. This file holds no theorems; the lint (`hrlwm audit lint`) lists it as the one allowed use of `unsafe`. -/
unsafe def main (args : List String) : IO UInt32 := do
  if args.isEmpty then
    IO.eprintln "usage: audit MODULE..."
    return 2
  enableInitializersExecution
  initSearchPath (← findSysroot)
  let sp ← searchPathRef.get
  searchPathRef.set (sp ++ (← (do
    let some lp ← IO.getEnv "LEAN_PATH" | pure ([] : List System.FilePath)
    pure (System.SearchPath.parse lp))))
  let env ← importModules (args.map fun m => { module := m.toName : Import }).toArray {} 0 (loadExts := true)
  let names := provedNames env
  let mut bad := 0
  for n in names do
    let ctx : Core.Context := { fileName := "<audit>", fileMap := default }
    let st : Core.State := { env }
    let (axs, _) ← (collectAxioms n : CoreM (Array Name)).toIO ctx st
    let okAll := axs.all allowedAxioms.contains
    if !okAll then bad := bad + 1
    IO.println s!"{n}\t{if okAll then "ok" else "BAD"}\t{", ".intercalate (axs.toList.map toString)}"
  IO.println s!"audit: {names.size} proved theorems, {bad} bad"
  return if bad == 0 && names.size > 0 then 0 else 1
