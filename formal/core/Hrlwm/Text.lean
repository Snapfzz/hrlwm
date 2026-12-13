import Hrlwm.Unicode
/-!
# HRLWM · Tách từ và tìm cụm trọn chữ trong văn

Dùng chung cho `kiemtra` (văn các hồi, `--van`) và `MortalWorld.Culture` (quét danh mục văn hóa).

Quy ước so khớp (EVAL-08 việc 4):
* Văn được chuẩn hóa trước khi quét (`chuanVanGoc`: NFC, bỏ ký tự ẩn, khoảng trắng Unicode thành dấu cách,
  chữ Cyrillic/Hy Lạp giống Latin thành Latin, dấu thanh nguyên âm đôi về một cách: hòa = hoà).
  `coCum` nhận văn đã chuẩn hóa; cụm được chuẩn hóa bên trong.
* Dấu câu là một mã riêng. Cụm chỉ khớp khi các mã liền nhau trong văn đúng như trong cụm,
  nên "kinh. Tế" không khớp "kinh tế" (RT-027). Cụm có dấu trong nó (như "Nhật/Triều") vẫn khớp.
* Các dạng gạch ngang (–, —, ‐) coi là một; nháy kép và nháy đơn cũng vậy.
* Khớp không phân biệt hoa thường chữ Việt (`coCumHa`).
-/
namespace Hrlwm

def laNgat (c : Char) : Bool :=
  c.isWhitespace || ".,;:!?—–-()[]*\"'“”‘’…/>|#_`".toList.contains c

/-- Từ (không kể dấu câu), dùng để đếm âm tiết. -/
def tachTu (s : String) : Array String := Id.run do
  let mut out : Array String := #[]
  let mut cur := ""
  for c in s.toList do
    if laNgat c then
      if cur != "" then out := out.push cur
      cur := ""
    else
      cur := cur.push c
  if cur != "" then out := out.push cur
  return out

/-- Đưa các dạng gạch và nháy về một mã, để so khớp không lệch vì ký hiệu. -/
def dauChuan (c : Char) : Char :=
  if ['–', '—', '‐', '‑', '‒', '−'].contains c then '-'
  else if ['“', '”', '„', '«', '»'].contains c then '"'
  else if ['‘', '’'].contains c then '\''
  else c

/-- Gạch nối nằm giữa hai chữ (không phải dấu câu thật): tính như dấu cách, nên "hạt-ngô" là hai từ
"hạt" và "ngô" (RT-065). Gạch có dấu cách bao quanh, hoặc cạnh dấu câu, vẫn là dấu câu và chặn cụm. -/
def laNoiChu (cs : Array Char) (i : Nat) : Bool :=
  cs[i]! == '-' && i > 0 && i + 1 < cs.size &&
    !(cs[i-1]!.isWhitespace || laNgat cs[i-1]!) && !(cs[i+1]!.isWhitespace || laNgat cs[i+1]!)

/-- Tách văn thành từ và dấu câu. Mỗi dấu câu là một mã riêng (không nối qua dấu câu). -/
def tachMa (s : String) : Array String := Id.run do
  let cs : Array Char := (s.toList.map dauChuan).toArray
  let mut out : Array String := #[]
  let mut cur := ""
  for i in [0:cs.size] do
    let c := cs[i]!
    if c.isWhitespace || laNoiChu cs i then
      if cur != "" then out := out.push cur
      cur := ""
    else if laNgat c then
      if cur != "" then out := out.push cur
      cur := ""
      out := out.push (String.singleton c)
    else
      cur := cur.push c
  if cur != "" then out := out.push cur
  return out

/-- Dãy mã `ck` có nằm liền nhau trong `vm` không. Mã không chứa dấu cách, nên khớp theo mã là khớp trọn. -/
def coDayMa (vm ck : Array String) : Bool := Id.run do
  let k := ck.size
  if k == 0 || vm.size < k then return false
  for i in [0:vm.size + 1 - k] do
    let mut ok := true
    for j in [0:k] do
      if ok && vm[i+j]! != ck[j]! then ok := false
    if ok then return true
  return false

/-- Cụm có trọn trong văn đã tách mã (`tachMa`, văn đã chuẩn hóa). Tách văn một lần khi so nhiều cụm. -/
def coCumM (vm : Array String) (cum : String) : Bool := coDayMa vm (tachMa (chuanVanGoc cum))

/-- Cụm có trọn trong văn (văn đã chuẩn hóa, cụm không phân biệt hoa thường nếu gọi qua `coCumMHa`). -/
def coCum (van cum : String) : Bool := coCumM (tachMa van) cum

/-- Chữ thường cho chữ Việt (để so khớp, không dùng để in). -/
def haChar (c : Char) : Char :=
  let n := c.toNat
  if 65 ≤ n && n ≤ 90 then Char.ofNat (n + 32)
  else if 0xC0 ≤ n && n ≤ 0xDE && n != 0xD7 then Char.ofNat (n + 32)
  else if 0x100 ≤ n && n ≤ 0x137 && n % 2 == 0 then Char.ofNat (n + 1)
  else if n == 0x1AF then Char.ofNat 0x1B0
  else if n == 0x1A0 then Char.ofNat 0x1A1
  else if 0x1EA0 ≤ n && n ≤ 0x1EF9 && n % 2 == 0 then Char.ofNat (n + 1)
  else c

def haLower (s : String) : String := s.map haChar

/-- Văn đã tách mã và hạ chữ thường: tính một lần, dùng cho nhiều cụm. -/
def vanMangHa (van : String) : Array String := tachMa (haLower van)

/-- Khớp cụm với văn đã tách (`vanMangHa`), không phân biệt hoa thường. -/
def coCumMHa (vm : Array String) (cum : String) : Bool := coDayMa vm (tachMa (chuanVanGoc (haLower cum)))

/-- Khớp cụm trọn chữ, không phân biệt hoa thường (văn đã chuẩn hóa). -/
def coCumHa (van cum : String) : Bool := coCumMHa (vanMangHa van) cum

/-- Khoảng trắng liên tiếp thành một dấu cách, bỏ đầu và cuối (không đổi dấu câu). -/
def gonKhoang (s : String) : String := Id.run do
  let mut out := ""
  let mut cach := false
  for c in s.toList do
    if c.isWhitespace then
      cach := true
    else
      if cach && out != "" then out := out.push ' '
      cach := false
      out := out.push c
  return out

example : coCum "dó bầu ở Quảng Nam" "dó bầu" = true := by native_decide
example : coCum "giấy dó" "dó" = true := by native_decide
example : coCum "khoai langs" "khoai lang" = false := by native_decide
example : coCumHa "Áo dài đỏ" "áo dài" = true := by native_decide
example : coCumHa "ĐẠO THIÊN CHÚA" "đạo thiên chúa" = true := by native_decide
example : coCumHa "Ư ư" "ư" = true := by native_decide
-- Dấu câu chặn cụm: "kinh. Tế" không phải "kinh tế" (RT-027); khoảng trắng thường vẫn khớp.
example : coCum "tụng kinh. Tế lễ bắt đầu" "kinh tế" = false := by native_decide
example : coCum "kinh tế quốc dân" "kinh tế" = true := by native_decide
-- Gạch ngang các dạng là một mã; cụm có "/" và "—" khớp đúng.
example : coCum "Súng điểu — Nhật/Triều Tiên 1592" "Súng điểu - Nhật/Triều Tiên 1592" = true := by native_decide
example : coCum "Trịnh–Nguyễn" "Trịnh-Nguyễn" = true := by native_decide
-- Dạng NFD và ký tự ẩn: sau chuẩn hóa vẫn khớp (RT-025, RT-026, G4 NFD).
example : coCumHa (chuanVanGoc "kinh tế") "kinh tế" = true := by native_decide
example : coCumHa (chuanVanGoc "cách mạng") "cách mạng" = true := by native_decide
example : coCumHa (chuanVanGoc "cách ​mạng") "cách mạng" = true := by native_decide
-- ZWSP (U+200B) giữa hai chữ là dấu cách (EVAL-09 RT9-059); ZWJ/ZWNJ/BOM/soft hyphen bỏ đi.
example : coCumHa (chuanVanGoc "cách​mạng") "cách mạng" = true := by native_decide
example : coCumHa (chuanVanGoc "cách‍mạng") "cáchmạng" = true := by native_decide
-- Gạch nối giữa hai chữ là dấu cách (RT-065, hồi quy của việc 4): "hạt-ngô" khớp "hạt ngô".
example : coCum "Mấy hạt-ngô phơi đầy sân" "hạt ngô" = true := by native_decide
example : coCum "Mấy hạt–ngô phơi" "hạt ngô" = true := by native_decide
-- Dấu câu thật vẫn chặn: gạch có dấu cách bao quanh, hoặc dấu phẩy, không nối được hai chữ.
example : coCum "hạt - ngô" "hạt ngô" = false := by native_decide
example : coCum "hạt, ngô" "hạt ngô" = false := by native_decide
-- Cụm trong bảng ở dạng NFD cũng được chuẩn hóa.
example : coCumHa "đi kinh tế" "kinh tế" = true := by native_decide

end Hrlwm
