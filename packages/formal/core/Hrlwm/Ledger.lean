import Hrlwm.Source
/-!
# HRLWM · Sổ cái tham số: phép đếm

Đếm giá trị nguyên tử có nghĩa: `dChuoi` và `dSo` (không đếm giá trị mặc định chưa biết), `tong`, `PhanHe`
(tên, mục tiêu, thực tế) và `nguonDem`. Dữ liệu của sổ cái (từng phân hệ trên dữ liệu của sách) nằm ở instance.
-/
namespace Hrlwm

def dChuoi (s : String) : Nat := if s.isEmpty then 0 else 1
def dSo (o : Option Nat) : Nat := if o.isSome then 1 else 0
def tong (l : List Nat) : Nat := l.foldl (· + ·) 0

structure PhanHe where
  ten : String
  mucTieu : Nat
  thucTe : Nat

def nguonDem : Nguon → Nat
  | .su g | .truyenThuyet g => 1 + dChuoi g
  | .hucau => 1

end Hrlwm
