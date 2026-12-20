import DaiViet.Gen
import DaiViet.Chronicles
/-!
# Chronicle claims and the generated citations

`DaiViet.Gen` (generated, never edited) holds every citation of the pack's quote tables as a typed place whose
position in the table of cited lines is checked by the kernel. This handwritten module ties the chronicle claims
written by hand in `DaiViet.Chronicles` to those citations: each claim has a generated citation with the same row id
and the same record id, and each generated chronicle citation belongs to a claim. A claim added without regenerating, or
a record id that is not cited, stops the build.

The comparison is over strings, so it is an executed check (`native_decide`), not a kernel proof.
-/
namespace DaiViet
open Hrlwm

def chronicleCites : List QuoteCite := Gen.allCites.filter (·.table == "chronicle-claims")

def claimsHaveCites : Bool :=
  loiChep.all fun l => chronicleCites.any fun q => q.rowId == l.ma && q.locator == l.banGhi

def citesHaveClaims : Bool :=
  chronicleCites.all fun q => loiChep.any fun l => l.ma == q.rowId

-- exec-check
theorem claimsHaveCites_true : claimsHaveCites = true := by native_decide
-- exec-check
theorem citesHaveClaims_true : citesHaveClaims = true := by native_decide

end DaiViet
