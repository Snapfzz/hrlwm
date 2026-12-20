import Hrlwm.Proved
/-!
# HRLWM · Typed citations and a chained index of source lines

A citation points at a line of a source file. It is a typed place, `Cite`: the file (an index into the shard's file
table, which in turn names the source), the line, and the position of the line in the flat table of cited lines.
The generator computes the position; the kernel only checks it. `Cite.valid` says the table holds that line at that
position, and `Cite.valid_sound` turns the Boolean into a statement about the table. A generated shard states
`(cites.all (·.valid table)) = true` and proves it with `decide +kernel`, so a citation to a line that is not in the
table, or to a source that is not in the file table, stops the build.

The table is kept as a chain of ascending parts (`Chained`). Because every part is ascending and each part ends before
the next begins, "this line is not cited anywhere" can be shown by looking at the bounds of each part and scanning
only the part whose bounds contain the line (`Index.lacks`), instead of scanning every row. `Index.lacks_sound` states
that this cheap check implies the line is in no row of any part.

Everything here is over `Nat`, `List` and `Bool`, so the kernel evaluates it directly. Strings (the sha1 of a line)
ride along; the kernel never compares them here. Whether a sha1 is the sha1 of the bytes on disk stays an executable
check (`Hrlwm.RawLayer`).
-/
namespace Hrlwm

/-- One cited line: file index, line number (from 1) and the sha1 of the line as stored in the raw layer. -/
structure SrcRow where
  file : Nat
  line : Nat
  sha1 : String
  deriving Repr, DecidableEq

/-- Key order: by file index, then line. -/
def keyLt (a b : SrcRow) : Bool := a.file < b.file || (a.file == b.file && a.line < b.line)

/-- Strictly ascending by key: sorted and free of repeats. -/
def ascending : List SrcRow → Bool
  | a :: b :: rest => keyLt a b && ascending (b :: rest)
  | _ => true

/-- A file table entry: which source the file belongs to (index into the source table) and its path under `sources/`. -/
structure SrcFile where
  src : Nat
  path : String
  deriving Repr, DecidableEq

/-- A citation: file, line, and the position the generator says the line has in the flat table. -/
structure Cite where
  file : Nat
  line : Nat
  idx : Nat
  deriving Repr, DecidableEq

/-- A quote-bearing row of a pack table with its citation: which table and row, its content-anchored id, the record id
the quote was cited from, the hash of the normalised quote, the ladder bucket (`exact`, `normalised`, ...) and the
typed place. -/
structure QuoteCite where
  table : String
  rowId : String
  fid : String
  locator : String
  quoteSha256 : String
  quoteMatch : String
  cite : Cite
  deriving Repr



/-- The table holds this line at this position, and the file is in the file table. -/
def Cite.valid (nfiles : Nat) (rows : List SrcRow) (c : Cite) : Bool :=
  c.file < nfiles &&
  match rows[c.idx]? with
  | some r => r.file == c.file && r.line == c.line
  | none => false

@[proved] theorem Cite.valid_sound {nfiles : Nat} {rows : List SrcRow} {c : Cite} (h : c.valid nfiles rows = true) :
    c.file < nfiles ∧ ∃ r, rows[c.idx]? = some r ∧ r.file = c.file ∧ r.line = c.line := by
  unfold Cite.valid at h
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨hf, h2⟩ := h
  refine ⟨hf, ?_⟩
  cases hr : rows[c.idx]? with
  | none => simp [hr] at h2
  | some r =>
    simp only [hr, Bool.and_eq_true, beq_iff_eq] at h2
    exact ⟨r, rfl, h2.1, h2.2⟩

/-- A source line is in some row of the table. -/
def Index.has (rows : List SrcRow) (file line : Nat) : Bool :=
  rows.any fun r => r.file == file && r.line == line

/-- A chain of parts: each part ascending, and the last key of a part is below the first key of the next. -/
def Chained : List (List SrcRow) → Bool
  | p :: q :: rest =>
    ascending p && ascending q &&
    (match p.getLast?, q.head? with
     | some a, some b => keyLt a b
     | _, _ => true) &&
    Chained (q :: rest)
  | [p] => ascending p
  | [] => true

/-- The line is outside the bounds of a part, or inside them and not in the part. Looking at the bounds first means
only one part is scanned for a chained index. -/
def Index.lacksIn (p : List SrcRow) (file line : Nat) : Bool :=
  match p.head?, p.getLast? with
  | some a, some z =>
    (file < a.file || (file == a.file && line < a.line)) ||
    (z.file < file || (z.file == file && z.line < line)) ||
    !(Index.has p file line)
  | _, _ => true

/-- The line is cited nowhere. -/
def Index.lacks (parts : List (List SrcRow)) (file line : Nat) : Bool :=
  parts.all fun p => Index.lacksIn p file line

@[proved] theorem keyLt_trans {a b c : SrcRow} (h1 : keyLt a b = true) (h2 : keyLt b c = true) : keyLt a c = true := by
  simp only [keyLt, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at *
  omega

theorem keyLt_irrefl (a : SrcRow) : keyLt a a = false := by
  simp [keyLt]

/-- In an ascending list every later row is above the first. -/
theorem ascending_head_lt : ∀ (a : SrcRow) (l : List SrcRow), ascending (a :: l) = true →
    ∀ r ∈ l, keyLt a r = true
  | a, [], _, r, hr => by simp at hr
  | a, b :: rest, h, r, hr => by
    simp only [ascending, Bool.and_eq_true] at h
    obtain ⟨hab, hrest⟩ := h
    rcases List.mem_cons.mp hr with rfl | hmem
    · exact hab
    · exact keyLt_trans hab (ascending_head_lt b rest hrest r hmem)

/-- In an ascending list every row is at most the last one. -/
theorem ascending_le_last : ∀ (l : List SrcRow), ascending l = true → ∀ z, l.getLast? = some z →
    ∀ r ∈ l, r = z ∨ keyLt r z = true
  | [], _, z, hz, r, hr => by simp at hr
  | [a], _, z, hz, r, hr => by
    simp at hz hr
    exact Or.inl (hr.trans hz)
  | a :: b :: rest, h, z, hz, r, hr => by
    simp only [ascending, Bool.and_eq_true] at h
    obtain ⟨hab, hrest⟩ := h
    have hz' : (b :: rest).getLast? = some z := by simpa [List.getLast?_cons_cons] using hz
    rcases List.mem_cons.mp hr with rfl | hmem
    · rcases ascending_le_last (b :: rest) hrest z hz' b (List.mem_cons_self) with hb | hb
      · subst hb; exact Or.inr hab
      · exact Or.inr (keyLt_trans hab hb)
    · exact ascending_le_last (b :: rest) hrest z hz' r hmem

@[proved] theorem Index.lacksIn_sound {p : List SrcRow} (hasc : ascending p = true) {file line : Nat}
    (h : Index.lacksIn p file line = true) : Index.has p file line = false := by
  cases p with
  | nil => simp [Index.has]
  | cons a l =>
    obtain ⟨z, hz⟩ : ∃ z, (a :: l).getLast? = some z := by
      cases hh : (a :: l).getLast? with
      | none => simp [List.getLast?_eq_none_iff] at hh
      | some z => exact ⟨z, rfl⟩
    simp only [Index.lacksIn, List.head?_cons, hz, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq,
      Bool.not_eq_true'] at h
    by_cases hhas : Index.has (a :: l) file line = true
    · exfalso
      have hhas0 := hhas
      simp only [Index.has, List.any_eq_true, Bool.and_eq_true, beq_iff_eq] at hhas
      obtain ⟨r, hr, hrf, hrl⟩ := hhas
      have lo : r = a ∨ keyLt a r = true := by
        rcases List.mem_cons.mp hr with h' | h'
        · exact Or.inl h'
        · exact Or.inr (ascending_head_lt a l hasc r h')
      have hi := ascending_le_last (a :: l) hasc z hz r hr
      simp only [keyLt, Bool.or_eq_true, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at lo hi
      rcases h with (h | h) | h
      · rcases lo with rfl | lo <;> omega
      · rcases hi with rfl | hi <;> omega
      · rw [h] at hhas0; exact Bool.false_ne_true hhas0
    · simpa using hhas

@[proved] theorem Index.lacks_sound {parts : List (List SrcRow)} (hc : Chained parts = true) {file line : Nat}
    (h : Index.lacks parts file line = true) : ∀ p ∈ parts, Index.has p file line = false := by
  intro p hp
  have hall : ∀ q ∈ parts, ascending q = true := by
    clear h hp p
    induction parts with
    | nil => simp
    | cons q rest ih =>
      intro x hx
      cases rest with
      | nil => simp at hx; subst hx; simpa [Chained] using hc
      | cons q2 rest2 =>
        simp only [Chained, Bool.and_eq_true] at hc
        rcases List.mem_cons.mp hx with rfl | hx'
        · exact hc.1.1.1
        · exact ih hc.2 x hx'
  exact Index.lacksIn_sound (hall p hp) (List.all_eq_true.mp h p hp)

/-! ## Examples (all kernel-checked)

A table of four lines over two files, split into two chained parts. -/

private def exRows : List SrcRow :=
  [⟨0, 3, "aa"⟩, ⟨0, 9, "bb"⟩, ⟨1, 1, "cc"⟩, ⟨1, 7, "dd"⟩]
private def exParts : List (List SrcRow) := [[⟨0, 3, "aa"⟩, ⟨0, 9, "bb"⟩], [⟨1, 1, "cc"⟩, ⟨1, 7, "dd"⟩]]

example : exParts.flatten = exRows := by decide +kernel
example : ascending exRows = true := by decide +kernel
example : Chained exParts = true := by decide +kernel
-- a part that overlaps the next one breaks the chain
example : Chained [[⟨0, 3, ""⟩, ⟨1, 5, ""⟩], [⟨1, 2, ""⟩]] = false := by decide +kernel
-- an unsorted part is not ascending
example : ascending [⟨0, 9, ""⟩, ⟨0, 3, ""⟩] = false := by decide +kernel
-- valid citations
example : (Cite.valid 2 exRows ⟨0, 9, 1⟩) = true := by decide +kernel
example : (Cite.valid 2 exRows ⟨1, 7, 3⟩) = true := by decide +kernel
-- the line is not at that position, the position does not exist, the file is not in the file table
example : (Cite.valid 2 exRows ⟨0, 9, 0⟩) = false := by decide +kernel
example : (Cite.valid 2 exRows ⟨1, 7, 4⟩) = false := by decide +kernel
example : (Cite.valid 1 exRows ⟨1, 7, 3⟩) = false := by decide +kernel
-- absence
example : Index.lacks exParts 0 4 = true := by decide +kernel
example : Index.lacks exParts 2 1 = true := by decide +kernel
example : Index.lacks exParts 1 7 = false := by decide +kernel

end Hrlwm
