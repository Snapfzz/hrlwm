/-!
# HRLWM · Nguồn gốc của một mục dữ liệu

`Nguon`: sử có ghi nguồn, truyền thuyết có ghi nguồn, hay hư cấu; cùng việc đọc tháng từ chuỗi nguồn.
-/
namespace Hrlwm

/-- Nguồn của một sự kiện: sử có ghi nguồn, truyền thuyết có ghi nguồn, hay hư cấu. -/
inductive Nguon where
  | su (ghi : String)
  | truyenThuyet (ghi : String)
  | hucau
  deriving DecidableEq, Repr

def Nguon.ghiDu : Nguon → Bool
  | .su g | .truyenThuyet g => g != ""
  | .hucau => true

def Nguon.laHuCau : Nguon → Bool
  | .hucau => true
  | _ => false

/-- Chữ nguồn của một nguồn (chuỗi ghi trong `Nguon`, rỗng nếu là hư cấu). -/
def Nguon.chuGhi : Nguon → String
  | .su g | .truyenThuyet g => g
  | .hucau => ""

/-- Tháng ghi trong cột nguồn của sự kiện: `tháng 6`, hoặc `18/2` (ngày/tháng). `none` nếu không ghi tháng. -/
def thangTuNguon (g : String) : Option Nat :=
  let ts := (g.splitOn " ").toArray
  (List.range ts.size).findSome? fun i =>
    let t := ts[i]!
    match t.splitOn "/" with
    | [a, b] => if !a.isEmpty && !b.isEmpty && a.all Char.isDigit && b.all Char.isDigit then b.toNat? else none
    | _ => if t == "tháng" then (ts[i+1]?).bind String.toNat? else none

end Hrlwm
