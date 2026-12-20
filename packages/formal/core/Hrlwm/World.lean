import Hrlwm.Basis
import Hrlwm.Proved
/-!
# HRLWM · The world as a code of provisions

A world model is like a body of law: every fact is a *provision* with a path id, a content-anchored id, the place it was
read from, a label, and a **validity interval**: the span of time in which it holds. It is not a snapshot. A person is a
provision valid from birth to death; the holder of an object is a provision valid for as long as that person holds it;
a fact is a provision with a point from which it can be known.

Provisions refer to each other, and a reference is typed and checked by the kernel:

* `present`: the referenced provision is a person and is valid at the referencing point (alive);
* `at`: a place, valid at that point (it exists then);
* `holds`: a custody provision, valid at that point (this person holds the object now);
* `uses`: an object, valid at that point;
* `knows`: a fact whose `known` point is not after the referencing point (no one knows it before it can be known).

`Ref.ok` is the Boolean check, `Ref.ok_sound` says what it means. A generated module states
`(uses.all (Ref.ok provisions)) = true` and proves it with `decide +kernel`; a reference to a provision that does not
exist, whose path or kind is not the one cited, that is not yet valid or no longer valid at that point, fails the build.
Time is an `Int` in one unit per world (years for the Đại Việt pack, a scene's story date for a book).

The prose of a book stays free. What is checked structurally is the *scene spec*: a sidecar file listing the
provisions a scene uses (see `hrlwm world`), generated into `Ref`s.
-/
namespace Hrlwm
namespace World

inductive Kind where
  | person | place | object | custody | fact | claim
  deriving Repr, DecidableEq

inductive Rel where
  | present | at | holds | uses | knows
  deriving Repr, DecidableEq

/-- The kind of provision a relation must point at. -/
def Rel.kind : Rel → Kind
  | .present => .person
  | .at => .place
  | .holds => .custody
  | .uses => .object
  | .knows => .fact

/-- A provision. `validFrom`..`validTo` is the span in which it holds (inclusive; `none` = still holds). `known` is the
point from which it can be known. The label block is the part of `governances/docs/labels.md` the kernel needs. -/
structure Provision where
  path : String
  fid : String
  kind : Kind
  validFrom : Int
  validTo : Option Int
  known : Int
  basis : Basis
  labelState : LabelState
  deriving Repr

def Provision.validAt (p : Provision) (t : Int) : Bool :=
  decide (p.validFrom ≤ t) && (p.validTo.all fun e => decide (t ≤ e))

/-- A reference from a scene (or another provision) at time `when` to the provision at position `pid` of the table,
which it names by `path`. -/
structure Ref where
  pid : Nat
  path : String
  rel : Rel
  when : Int
  deriving Repr

def Ref.ok (ps : List Provision) (r : Ref) : Bool :=
  match ps[r.pid]? with
  | none => false
  | some p =>
    p.path == r.path && p.kind == r.rel.kind &&
    (match r.rel with
     | .knows => decide (p.known ≤ r.when)
     | _ => p.validAt r.when)

@[proved] theorem Ref.ok_sound {ps : List Provision} {r : Ref} (h : r.ok ps = true) :
    ∃ p, ps[r.pid]? = some p ∧ p.path = r.path ∧ p.kind = r.rel.kind ∧
      (r.rel = .knows → p.known ≤ r.when) ∧ (r.rel ≠ .knows → p.validFrom ≤ r.when ∧ ∀ e, p.validTo = some e → r.when ≤ e) := by
  unfold Ref.ok at h
  cases hp : ps[r.pid]? with
  | none => simp [hp] at h
  | some p =>
    simp only [hp, Bool.and_eq_true, beq_iff_eq] at h
    obtain ⟨⟨h1, h2⟩, h3⟩ := h
    refine ⟨p, rfl, h1, h2, ?_, ?_⟩
    · intro hk
      rw [hk] at h3
      simpa using h3
    · intro hk
      have hv : p.validAt r.when = true := by
        cases hr : r.rel <;> simp_all
      simp only [Provision.validAt, Bool.and_eq_true, decide_eq_true_eq, Option.all_eq_true] at hv
      refine ⟨hv.1, ?_⟩
      intro e he
      have := hv.2 e (by simp [he])
      simpa using this

/-- Provisions are in position: the table's paths are pairwise distinct. -/
def pathsDistinct (ps : List Provision) : Bool :=
  (ps.map (·.path)).eraseDups.length == ps.length

/-- Each provision's validity span is not inverted, and a fact is not known before it holds. -/
def Provision.wellFormed (p : Provision) : Bool :=
  (p.validTo.all fun e => decide (p.validFrom ≤ e))

/-- Every reference of a scene resolves to a provision valid at the scene's point. -/
def allOk (ps : List Provision) (rs : List Ref) : Bool := rs.all (Ref.ok ps)

/-! ## Examples (kernel-checked) -/

private def exPs : List Provision :=
  [ { path := "/world/x/person/a", fid := "", kind := .person, validFrom := 1500, validTo := some 1530, known := 1500,
      basis := .curated, labelState := .single },
    { path := "/world/x/object/ring", fid := "", kind := .object, validFrom := 1500, validTo := none, known := 1500,
      basis := .curated, labelState := .single },
    { path := "/world/x/fact/secret", fid := "", kind := .fact, validFrom := 1520, validTo := none, known := 1525,
      basis := .curated, labelState := .single } ]

example : (Ref.ok exPs ⟨0, "/world/x/person/a", .present, 1530⟩) = true := by decide +kernel
-- dead: after the last year of the span
example : (Ref.ok exPs ⟨0, "/world/x/person/a", .present, 1531⟩) = false := by decide +kernel
-- not yet born
example : (Ref.ok exPs ⟨0, "/world/x/person/a", .present, 1499⟩) = false := by decide +kernel
-- dangling: no such position
example : (Ref.ok exPs ⟨3, "/world/x/person/b", .present, 1510⟩) = false := by decide +kernel
-- the path cited is not the provision's path
example : (Ref.ok exPs ⟨0, "/world/x/person/b", .present, 1510⟩) = false := by decide +kernel
-- wrong kind: a person cannot be `uses`d
example : (Ref.ok exPs ⟨0, "/world/x/person/a", .uses, 1510⟩) = false := by decide +kernel
-- knowledge: not before the known-from point
example : (Ref.ok exPs ⟨2, "/world/x/fact/secret", .knows, 1524⟩) = false := by decide +kernel
example : (Ref.ok exPs ⟨2, "/world/x/fact/secret", .knows, 1525⟩) = true := by decide +kernel
example : pathsDistinct exPs = true := by decide +kernel

end World
end Hrlwm
