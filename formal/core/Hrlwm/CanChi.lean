/-!
# HRLWM · Can chi

Năm dương lịch ↔ can chi (chữ Latin và chữ Hán): `canChi`, `canChiHan`, và chiều ngược `namCanChi`.
-/
namespace Hrlwm

/-! ## Can chi -/

def can : List String := ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
def chi : List String := ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

def canChi (nam : Nat) : String :=
  can.getD ((nam + 6) % 10) "" ++ " " ++ chi.getD ((nam + 8) % 12) ""


def canHan : List Char := "甲乙丙丁戊己庚辛壬癸".toList
def chiHan : List Char := "子丑寅卯辰巳午未申酉戌亥".toList

/-- Can chi chữ Hán của một năm dương lịch. -/
def canChiHan (nam : Nat) : String :=
  String.ofList [canHan.getD ((nam + 6) % 10) ' ', chiHan.getD ((nam + 8) % 12) ' ']

/-! ## Can chi ngược: năm dương trong khoảng có can chi cho trước -/

/-- Các năm dương trong `[lo, hi]` có can chi `ten` (chuỗi như `canChi`). -/
def namCanChi (ten : String) (lo hi : Nat) : List Nat :=
  (List.range (hi + 1 - lo)).map (lo + ·) |>.filter fun n => canChi n == ten

example : namCanChi "Đinh Hợi" 1500 1540 = [1527] := by native_decide
example : namCanChi "Ất Tỵ" 1545 1545 = [1545] := by native_decide

end Hrlwm
