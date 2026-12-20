import Hrlwm.Sha1
import Hrlwm.Unicode
/-!
# Conformance vectors

Runs the shared vectors in `benchmarks/conformance/` (repository root) against the Lean implementations that are duplicated in
Python: `Hrlwm.Sha1.sha1` and `Hrlwm.nfc`. The Python side runs the same files in `benchmarks/tests/test_conformance.py`.
A vector is `expect = same` (the implementation must agree with the vector) or `expect = differs` (a known,
documented divergence: the implementation must NOT agree; if it starts to agree, the vector is stale).

    lake exe conformance [DIR]        DIR defaults to ../../../benchmarks/conformance
-/
open Hrlwm

def hexVal (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat)
  else if 'a' ≤ c && c ≤ 'f' then some (c.toNat - 'a'.toNat + 10)
  else if 'A' ≤ c && c ≤ 'F' then some (c.toNat - 'A'.toNat + 10)
  else none

def hexBytes (s : String) : ByteArray := Id.run do
  let cs := s.toList.toArray
  let mut out := ByteArray.empty
  let mut i := 0
  while i + 1 < cs.size do
    match hexVal cs[i]!, hexVal cs[i + 1]! with
    | some a, some b => out := out.push (UInt8.ofNat (16 * a + b))
    | _, _ => pure ()
    i := i + 2
  return out

def cpString (s : String) : String :=
  String.ofList ((s.splitOn " ").filter (· ≠ "") |>.map fun h =>
    Char.ofNat ((h.toList.foldl (fun a c => 16 * a + (hexVal c).getD 0) 0)))

def rows (text : String) : List (List String) :=
  ((text.splitOn "\n").drop 1).filter (· ≠ "") |>.map (·.splitOn "\t")

def main (args : List String) : IO UInt32 := do
  let dir := args.headD "../../../benchmarks/conformance"
  let mut bad := 0
  let mut n := 0
  for r in rows (← IO.FS.readFile s!"{dir}/sha1.tsv") do
    match r with
    | [name, input, expected, expect] =>
      n := n + 1
      let ok := (Sha1.sha1 (hexBytes input) == expected) == (expect == "same")
      if !ok then
        IO.println s!"sha1 vector '{name}': implementation {if expect == "same" then "differs from" else "now agrees with"} the vector"
        bad := bad + 1
    | _ => IO.println s!"sha1.tsv: bad row {r}"; bad := bad + 1
  for r in rows (← IO.FS.readFile s!"{dir}/nfc.tsv") do
    match r with
    | [name, input, expected, expect] =>
      n := n + 1
      let ok := (nfc (cpString input) == cpString expected) == (expect == "same")
      if !ok then
        IO.println s!"nfc vector '{name}': implementation {if expect == "same" then "differs from" else "now agrees with"} the vector"
        bad := bad + 1
    | _ => IO.println s!"nfc.tsv: bad row {r}"; bad := bad + 1
  IO.println s!"conformance: {n} vectors, {bad} failures"
  return if bad == 0 then 0 else 1
