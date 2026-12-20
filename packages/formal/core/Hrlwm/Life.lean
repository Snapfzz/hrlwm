import Hrlwm.Rules
/-!
# HRLWM · Khoảng sống của một người (tham số hóa theo kiểu người)

`Life P`: năm sinh, năm mất, cờ người thật, và khoảng có mặt khai tay (`hienTu`, `hienDen`) của một người
thuộc kiểu `P`. Kiểu người do instance cung cấp, chỉ cần `DecidableEq` và `ToString` (tên in trong lỗi).
Luật khoảng sống và phép tra, `songLuc`, `tuoi` chạy trên mọi kiểu người như thế.
Instance của Mỹ vị nhân gian: `abbrev NhanVat := Life Nguoi` (`MortalWorld.People`).
-/
namespace Hrlwm

structure Life (P : Type) where
  ai : P
  sinh : Option Nat
  mat : Option Nat
  coThat : Bool
  ghi : String := ""
  /-- Khi sử không chép năm sinh: năm sớm nhất người này được có mặt trong truyện. -/
  hienTu : Option Nat := none
  /-- Khi sử không chép năm mất: năm muộn nhất người này được có mặt trong truyện. -/
  hienDen : Option Nat := none


namespace Life
variable {P : Type} [DecidableEq P] [ToString P]

/-- Tra một người trong bảng `nv`. -/
def tim (p : P) (nv : List (Life P)) : Option (Life P) := nv.find? (·.ai == p)

def laNguoiThat (p : P) (nv : List (Life P)) : Bool := (tim p nv).any (·.coThat)

/-- Người `p` còn sống trong năm `n` (năm mất vẫn tính là còn sống).
Thiếu năm sinh, năm mất thì dùng khoảng khai `hienTu`, `hienDen`. -/
def songLuc (p : P) (n : Nat) (nv : List (Life P)) : Bool :=
  match tim p nv with
  | none => false
  | some v => (v.sinh.orElse fun _ => v.hienTu).all (· ≤ n) && (v.mat.orElse fun _ => v.hienDen).all (n ≤ ·)

/-- Luật khoảng sống: người thật thiếu năm thì phải khai khoảng; khai thừa hay khoảng ngược đều là lỗi. -/
def luatKhoangSong (ds : List (Life P)) : List Loi :=
  ds.flatMap fun v =>
    let loi (ma nd : String) := [Loi.mk s!"{ma}:{toString v.ai}" s!"{toString v.ai}: {nd}"]
    (if v.coThat && v.sinh.isNone && v.hienTu.isNone then loi "thieuHienTu" "người thật không rõ năm sinh mà chưa khai hienTu" else []) ++
    (if v.coThat && v.mat.isNone && v.hienDen.isNone then loi "thieuHienDen" "người thật không rõ năm mất mà chưa khai hienDen" else []) ++
    (if v.sinh.isSome && v.hienTu.isSome then loi "thuaHienTu" "đã có năm sinh thì bỏ hienTu" else []) ++
    (if v.mat.isSome && v.hienDen.isSome then loi "thuaHienDen" "đã có năm mất thì bỏ hienDen" else []) ++
    (match v.sinh.orElse (fun _ => v.hienTu), v.mat.orElse (fun _ => v.hienDen) with
     | some a, some b => if a ≤ b then [] else loi "khoangNguoc" s!"khoảng sống ngược ({a}–{b})"
     | _, _ => [])

/-- Tuổi của `p` vào năm `n` (năm trừ năm sinh); `none` khi không rõ năm sinh. -/
def tuoi (p : P) (n : Nat) (nv : List (Life P)) : Option Nat :=
  ((tim p nv).bind (·.sinh)).map (n - ·)

end Life
end Hrlwm
