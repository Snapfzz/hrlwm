import Hrlwm.Citation
import DaiViet.Evidence

/-! Minh sử, Bản kỷ 16–23. Ghi nhận theo mục sử, KHÔNG coi là sự kiện
đã được chứng thực độc lập. Tháng âm và ngày can chi giữ nguyên.
Dấu - là khuyết. Chủ đề chỉ là chỉ mục tìm kiếm. Xem EVAL-06.md. -/
namespace DaiViet.MinhSu
open Hrlwm

structure Muc where
  quyen : Nat
  nam : Nat
  thang : String
  ngay : String
  nhom : String
  chu : String
  deriving Repr, BEq

def phienBan := [2594631,2594632,2594633,2594635,2594636,2594637,2594638,2594639]

def Muc.url (m : Muc) : String :=
  "https://zh.wikisource.org/w/index.php?oldid=" ++ toString (phienBan.getD (m.quyen-16) 0)

def Muc.dan (m : Muc) : String :=
  if m.nhom == "tribute" then m.chu ++ " (入貢)"
  else (if m.ngay == "-" then "" else m.ngay) ++ m.chu

def dungQuyen (q n : Nat) : Bool :=
  match q with
  | 16 => 1516 ≤ n && n ≤ 1521
  | 17 => 1522 ≤ n && n ≤ 1542
  | 18 => 1543 ≤ n && n ≤ 1566
  | 19 => 1567 ≤ n && n ≤ 1572
  | 20 => 1573 ≤ n && n ≤ 1596
  | 21 => 1597 ≤ n && n ≤ 1620
  | 22 => 1621 ≤ n && n ≤ 1627
  | 23 => 1628 ≤ n && n ≤ 1631
  | _ => false

def thangAm := ["正","二","三","四","五","六","七","八","九","十","十一","十二"]
def ngayCanChi := (List.range 60).map fun i => canChiHan (i + 4)

def Muc.dung (m : Muc) : Bool :=
  dungQuyen m.quyen m.nam &&
  !m.chu.trimAscii.isEmpty && m.chu != "-" &&
  (m.thang == "-" || thangAm.contains m.thang || thangAm.any (fun t => m.thang == "閏" ++ t)) &&
  (m.ngay == "-" || (m.thang != "-" && ngayCanChi.contains m.ngay)) &&
  (if m.nhom == "tribute" then
    m.thang == "-" && m.ngay == "-" &&
    ["安南","琉球","暹羅","占城","朝鮮","日本","真臘","爪哇","滿剌加","緬甸","蘇祿"].contains m.chu
   else ["tax","quake","flood","dry","food","sky","weather","ritual","school","relief"].contains m.nhom)

def doc (s : String) : Option Muc := do
  let [q,n,t,d,k,v] := s.splitOn "\t" | none
  let m : Muc := ⟨← q.toNat?, ← n.toNat?, t,d,k,v⟩
  guard m.dung
  return m

def dong := ((include_str "ming-history.tsv").trimAsciiEnd.toString.splitOn "\n")
def duLieu := dong.filterMap doc

def Muc.khoa (m : Muc) := s!"{m.nam}/{m.thang}/{m.ngay}/{m.chu}"

def kiem (xs : List String) : List Loi :=
  let ms := xs.filterMap doc
  nhungB (!xs.isEmpty && xs.length == ms.length) ⟨"ms:dong","Dòng hỏng hoặc ngoài phạm vi"⟩ ++
  luatMa "ms" (ms.map (·.khoa))

/-- Lô phải có đúng 505 mục đã đối chiếu. -/
def kiemSoMuc (n : Nat) : List Loi :=
  nhungB (n == 505) ⟨"ms:lo","Số mục khác lô đã đối chiếu"⟩

def loi : List Loi := kiem dong ++ kiemSoMuc duLieu.length

def tra (n : Nat) (chuDe : String) (tu : String := "") : List Muc :=
  duLieu.filter fun m => m.nam == n && m.nhom == chuDe &&
    (tu.isEmpty || (m.chu.splitOn tu).length > 1)

-- Đếm mỗi năm, cặp năm/tháng, bộ năm/tháng/ngày, và đoạn chữ khác nhau
-- đúng một lần trong lô. Không cộng nhãn máy, liên kết, số quyển, ô trống.
def dem (ms : List Muc) : List Nat :=
  [(ms.map (·.nam)).eraseDups.length,
   ((ms.filter (·.thang != "-")).map fun m => (m.nam,m.thang)).eraseDups.length,
   ((ms.filter (·.ngay != "-")).map fun m => (m.nam,m.thang,m.ngay)).eraseDups.length,
   (ms.map (·.chu)).eraseDups.length]

def soGiaTri := if loi.isEmpty then (dem duLieu).sum else 0

example : loi = [] := by native_decide
example : (tra 1573 "relief" "淮安").any (fun m => m.thang == "六" && m.ngay == "壬申") = true := by native_decide
example : (tra 1606 "tribute" "安南").length = 1 := by native_decide
example : (tra 1575 "tribute" "琉球").length = 1 := by native_decide
example : dem (duLieu ++ duLieu) = dem duLieu := by native_decide
example : (kiem []).isEmpty = false := by native_decide
example : (kiem (dong.take 1 ++ dong.take 1)).isEmpty = false := by native_decide
example : (doc "16\t1515\t正\t-\tdry\t旱").isNone = true := by native_decide
example : (doc "23\t1632\t正\t-\tdry\t旱").isNone = true := by native_decide
example : (doc "16\t1600\t正\t-\tdry\t旱").isNone = true := by native_decide
example : (doc "20\t1573\t十三\t-\tdry\t旱").isNone = true := by native_decide
example : (doc "20\t1573\t正\t甲丑\tdry\t旱").isNone = true := by native_decide
example : (doc "20\t1573\t-\t甲子\tdry\t旱").isNone = true := by native_decide
example : (doc "20\t1573\t正\t-\ttribute\t琉球").isNone = true := by native_decide
example : (doc "20\t1573\t-\t-\ttribute\t未知").isNone = true := by native_decide
end DaiViet.MinhSu
