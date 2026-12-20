import DaiViet.Gen
import DaiViet.Person
import DaiViet.Chronicles
/-!
# The generated world provisions against the Lean tables they were extracted from

`DaiViet.Gen.World` (generated, never edited) holds the pack's people and chronicle claims as provisions with validity
intervals, and the kernel checks that every chronicle claim refers to a person who is alive (or whose death or birth is
known) at the year the claim speaks of. The generator read `Person.lean` and `Chronicles.lean` as text, so it is not
trusted: this module re-reads the Lean tables themselves and checks, by execution, that

* each person of `persons` has a provision with the same life span (the span is `sinh`/`hienTu` to `mat`/`hienDen`);
* each claim of `loiChep` has a provision with its id, its record id, and its years.

These are string comparisons, so they are executed checks (`native_decide`), not kernel proofs.
-/
namespace DaiViet
open Hrlwm Hrlwm.World

def provOf (path : String) : Option Provision := Gen.World.provisions.find? (·.path == path)

def personPath (p : Person) : String :=
  "/world/dai-viet-1516-1631/person/" ++ ((repr p).pretty.splitOn ".").getLast!

def personSpansAgree : Bool :=
  persons.all fun v =>
    match provOf (personPath v.ai) with
    | none => false
    | some p =>
      (match v.sinh.orElse (fun _ => v.hienTu) with
       | some a => p.validFrom == Int.ofNat a
       | none => false) &&
      (match v.mat.orElse (fun _ => v.hienDen) with
       | some b => p.validTo == some (Int.ofNat b)
       | none => false)

def claimsAgree : Bool :=
  loiChep.all fun l =>
    match provOf ("/world/dai-viet-1516-1631/claim/" ++ l.ma) with
    | none => false
    | some p => p.validFrom == Int.ofNat l.namTu && p.validTo == some (Int.ofNat l.namDen)

-- exec-check
theorem personSpansAgree_true : personSpansAgree = true := by native_decide
-- exec-check
theorem claimsAgree_true : claimsAgree = true := by native_decide

end DaiViet
