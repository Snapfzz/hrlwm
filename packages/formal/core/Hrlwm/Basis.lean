/-!
# HRLWM · Labels: basis, status, verdict, label state, reason codes

The closed vocabularies of the label block (`governances/docs/labels.md`). The Python validator reads the same lists from
`packages/python/hrlwm/schema/labels.json` and `reasons.tsv`; a test in `benchmarks/tests` fails when the constructors below and
those files differ. `Basis` says how a claim is known; it is derived from the evidence form (see `Hrlwm.Evidence`),
never typed by hand.
-/
namespace Hrlwm

/-- How a claim is known. `proved`: the Lean kernel evaluates it (`decide +kernel`). `executed`: a deterministic
compiled check ran (`native_decide`, a Lean or Rust or Python program), trusted but not kernel-checked. `mechanical`:
a deterministic script over text. `model`: a model's reading. `human`: a person. `curated`: a hand-entered table row
with its source cited. -/
inductive Basis where
  | proved | executed | mechanical | model | human | curated
  deriving Repr, DecidableEq

inductive Status where
  | candidate | confirmed | rejected | withdrawn | superseded | unverified | unbound
  deriving Repr, DecidableEq

inductive Verdict where
  | real | misread | intended | sourceConflict | undecidable | none
  deriving Repr, DecidableEq

/-- Review ladder. `single` is one reader (the old `chua_doi_chieu_doc_lap`). -/
inductive LabelState where
  | unreviewed | single | doubleBlind | adjudicated | gold
  deriving Repr, DecidableEq

def LabelState.rank : LabelState → Nat
  | .unreviewed => 0 | .single => 1 | .doubleBlind => 2 | .adjudicated => 3 | .gold => 4

inductive Family where
  | source | date | identity | entity | quote | time | reading | reference | rightReason | wrongReason | void | control
  deriving Repr, DecidableEq

inductive Stage where
  | raw | quote | check | mutation | world | read
  deriving Repr, DecidableEq

/-- The closed reason-code table. One constructor per row of `reasons.tsv`, in the same order, with the code in
lowerCamelCase. -/
inductive ReasonCode where
  | fileSkipped
  | blankLine
  | sourceUndated
  | yearNotFound
  | ganzhiInvalid
  | ganzhiOutsideAnchors
  | eraGanzhiMismatch
  | dupBySha1
  | nameNotInSources
  | locatorMissing
  | quoteNotFound
  | lifeOutsideSpan
  | yearRangeInverted
  | sourceHashMismatch
  | quoteMissingInText
  | sourceConflict
  | modelReading
  | rejectedByTheorem
  | rejectedByCheck
  | outputChanged
  | compileError
  | checkCrashed
  | mutantTimeout
  | mutantSurvived
  | neutralEditRejected
  | neutralEditPassed
  | refDangling
  | refWrongKind
  | refNotYetValid
  | refNoLongerValid
  | refNotYetKnown
  | uncitedFact
  | spanNotInSentence
  | jevLowAgreement
  | jevLowProbability
  | jevRequestFailed
  | provisionContradicted
  deriving Repr, DecidableEq

namespace ReasonCode

/-- Family is a total function of the code. -/
def family : ReasonCode → Family
  | .fileSkipped | .blankLine | .locatorMissing | .sourceHashMismatch | .sourceConflict => .source
  | .sourceUndated | .yearNotFound | .ganzhiInvalid | .ganzhiOutsideAnchors | .eraGanzhiMismatch => .date
  | .dupBySha1 => .identity
  | .nameNotInSources => .entity
  | .quoteNotFound | .quoteMissingInText | .spanNotInSentence => .quote
  | .lifeOutsideSpan | .yearRangeInverted => .time
  | .modelReading | .uncitedFact | .jevLowAgreement | .jevLowProbability | .jevRequestFailed
  | .provisionContradicted => .reading
  | .refDangling | .refWrongKind | .refNotYetValid | .refNoLongerValid | .refNotYetKnown => .reference
  | .rejectedByTheorem | .rejectedByCheck | .outputChanged => .rightReason
  | .compileError | .checkCrashed => .wrongReason
  | .mutantTimeout | .mutantSurvived => .void
  | .neutralEditRejected | .neutralEditPassed => .control

def stage : ReasonCode → Stage
  | .fileSkipped | .blankLine | .sourceUndated | .yearNotFound | .ganzhiInvalid | .ganzhiOutsideAnchors
  | .eraGanzhiMismatch | .dupBySha1 | .nameNotInSources => .raw
  | .locatorMissing | .quoteNotFound => .quote
  | .lifeOutsideSpan | .yearRangeInverted | .sourceHashMismatch | .quoteMissingInText | .sourceConflict
  | .modelReading => .check
  | .rejectedByTheorem | .rejectedByCheck | .outputChanged | .compileError | .checkCrashed | .mutantTimeout
  | .mutantSurvived | .neutralEditRejected | .neutralEditPassed => .mutation
  | .refDangling | .refWrongKind | .refNotYetValid | .refNoLongerValid | .refNotYetKnown => .world
  | .uncitedFact | .spanNotInSentence | .jevLowAgreement | .jevLowProbability | .jevRequestFailed
  | .provisionContradicted => .read

end ReasonCode
end Hrlwm
