import Hrlwm.Basis
import Hrlwm.Proved
/-!
# HRLWM · Evidence forms

A finding carries one evidence form: exactly the data its check needs. `Evidence.check` says whether the defect is
present; `Evidence.basis` says how that is known, derived from the form and never typed by hand.

* Forms over integers (`outsideLife`, `yearRangeInverted`) are evaluated by the kernel: `decide +kernel`, basis
  `proved`.
* Forms over strings (`sourceHashMismatch`, `quoteMissing`) are executable checks: `native_decide`, basis `executed`.
  Kernel evaluation of long strings is slow; keep text scans executable.
* `sourceConflict` and `modelReading` are recorded only: two sources disagreeing is not a defect to prove, and a
  model's reading is never proved. `check` is `false` for them and they carry `curated` and `model`.

This is a skeleton: it covers the rules that already exist in the core and pack. New forms are added with the rule
that needs them. `packages/python/hrlwm/schema/labels.json` lists the same forms and bases, and a test compares the two.
-/
namespace Hrlwm

inductive Evidence where
  /-- An event dated `when` for someone alive from `born` to `died` (inclusive). -/
  | outsideLife (born died when : Int)
  /-- A year range `lo`–`hi` that starts after it ends. -/
  | yearRangeInverted (lo hi : Int)
  /-- The sha1 stored for a source line and the sha1 of the line on disk. -/
  | sourceHashMismatch (stored actual : String)
  /-- A quote that must occur in `text`. -/
  | quoteMissing (text quote : String)
  /-- Two sources that give different values for one fact; both are kept. -/
  | sourceConflict (a b : String)
  /-- A model's reading and the words it rests on. -/
  | modelReading (quote why : String)
  deriving Repr, DecidableEq

namespace Evidence

/-- True when the defect the form describes is present. Recorded-only forms are never "present" here. -/
def check : Evidence → Bool
  | .outsideLife born died when => decide (when < born) || decide (died < when)
  | .yearRangeInverted lo hi => decide (hi < lo)
  | .sourceHashMismatch stored actual => stored != actual
  | .quoteMissing text quote => (text.splitOn quote).length ≤ 1
  | .sourceConflict .. => false
  | .modelReading .. => false

/-- How the form is known. A function of the constructor only. -/
def basis : Evidence → Basis
  | .outsideLife .. => .proved
  | .yearRangeInverted .. => .proved
  | .sourceHashMismatch .. => .executed
  | .quoteMissing .. => .executed
  | .sourceConflict .. => .curated
  | .modelReading .. => .model

/-- The reason code a present defect is filed under. -/
def reason : Evidence → ReasonCode
  | .outsideLife .. => .lifeOutsideSpan
  | .yearRangeInverted .. => .yearRangeInverted
  | .sourceHashMismatch .. => .sourceHashMismatch
  | .quoteMissing .. => .quoteMissingInText
  | .sourceConflict .. => .sourceConflict
  | .modelReading .. => .modelReading

/-- Forms the kernel can prove. -/
def proves (e : Evidence) : Bool := e.basis == .proved

end Evidence

/-! ## Examples

Kernel-checked (`decide +kernel`) for integer forms; executable (`native_decide`, tagged `exec-check`) for text. -/

@[proved] theorem outsideLife_present : (Evidence.outsideLife 1500 1541 1545).check = true := by decide +kernel
@[proved] theorem outsideLife_absent : (Evidence.outsideLife 1500 1541 1541).check = false := by decide +kernel
@[proved] theorem yearRangeInverted_present : (Evidence.yearRangeInverted 1541 1540).check = true := by decide +kernel
@[proved] theorem yearRangeInverted_absent : (Evidence.yearRangeInverted 1540 1541).check = false := by decide +kernel
@[proved] theorem outsideLife_is_proved : (Evidence.outsideLife 1 2 3).proves = true := by decide +kernel
example : (Evidence.quoteMissing "a" "b").proves = false := by decide +kernel
-- exec-check
example : (Evidence.sourceHashMismatch "ab" "ab").check = false := by native_decide
-- exec-check
example : (Evidence.quoteMissing "封弟益稷為昭國王" "益稷").check = false := by native_decide
-- exec-check
example : (Evidence.quoteMissing "封弟益稷為昭國王" "陳益稷").check = true := by native_decide
example : (Evidence.sourceConflict "1541" "1543").check = false := by decide +kernel
example : (Evidence.modelReading "q" "w").basis = .model := by decide +kernel
example : (Evidence.outsideLife 1 2 3).reason.family = .time := by decide +kernel

end Hrlwm
