import DaiViet
import Hrlwm.Version
import PackWorld.Version
/-!
# `lake exe export` of the pack world

Prints the pack's real-person table (`DaiViet.persons`) and the data fingerprint as JSON, for the bench cases
that read a value (`query_xuat`). It applies no rule.
-/
open Hrlwm
open DaiViet

def esc (s : String) : String :=
  s.foldl (fun a c => a ++ match c with
    | '"' => "\\\"" | '\\' => "\\\\" | '\n' => "\\n" | c => c.toString) ""
def q (s : String) : String := "\"" ++ esc s ++ "\""
def on : Option Nat → String | some x => toString x | none => "null"

def main : IO Unit := do
  let d := "../../../../packs/dai-viet-1516-1631/"
  let vt ← vanTay (d ++ "records/records.tsv") (d ++ "sources/")
  let nv := persons.map fun v =>
    "{\"ten\":" ++ q v.ai.ten ++ ",\"sinh\":" ++ on v.sinh ++ ",\"mat\":" ++ on v.mat ++ "}"
  IO.println <| "{\"phienBan\":" ++ q PackWorld.phienBan ++
    ",\"vanTay\":{\"banGhiSha1\":" ++ q vt.banGhi ++ ",\"manifestSha1\":" ++ q vt.manifest ++
    ",\"soManifest\":" ++ toString vt.soManifest ++ "},\"nhanVat\":[" ++ ",".intercalate nv ++ "]}"
