import Hrlwm.Rules
/-!
# HRLWM · Niên hiệu (bảng Lê, Mạc, Minh) và luật lịch

Can chi ↔ năm: `canChi` (`CoBan`). Chiều ngược: `namCanChi`.

Niên hiệu: mỗi niên hiệu có năm đầu `bat` (năm dương), số năm `soNam` và chữ Hán `cum` mà nguồn
dùng để ghi năm đầu, cùng tệp nguồn `tep` (dưới `packs/dai-viet-1516-1631/sources/`). `kiemtra` đọc tệp và kiểm
rằng `cum` nằm dưới đúng đầu mục có năm `bat` (`kiemCumTrongNguon`).

Mọi năm `bat` đã kiểm theo corpus (toàn thư, cương mục, bản kỷ tục biên). Ngoại lệ:
* Hoằng Định: nguồn ghi năm 1 là 1600 (tháng 11, sau 愼德 元年 1600), không phải 1601.
* Hồng Ninh: năm đầu 1591 đã kiểm; số năm (đến 1592) thì chưa khớp với dòng '壬辰洪寧三年'
  của toàn thư (`chuaKiem`).
* Minh: 泰昌 (1620) chưa tìm thấy đầu mục trong corpus (`chuaKiem`).

Luật lịch (Lean chứng minh trên dữ liệu):
* không hở trong một triều: niên hiệu sau bắt đầu đúng năm niên hiệu trước hết. Chỉ khi corpus ghi đổi
  niên hiệu giữa năm (`thangBat > 0`) thì cho phép năm chuyển chồng một năm (`luatLienMach`);
* song song: với mỗi năm 1527–1592, Lê, Mạc và Minh đều có niên hiệu phủ năm ấy, và quy đổi năm–niên hiệu
  đi về được (`namDoiChieu`).
-/
namespace Hrlwm

inductive Trieu where
  | le | mac | minh
  deriving DecidableEq, Repr

structure NienHieu where
  ten : String
  han : String
  trieu : Trieu
  bat : Nat
  soNam : Nat
  cum : String := ""
  tep : String := ""
  chuaKiem : Bool := false
  /-- Tháng bắt đầu niên hiệu, khi corpus ghi đổi niên hiệu giữa năm (`{{annotate|N月以後…}}`); 0 = không ghi. -/
  thangBat : Nat := 0
  deriving Repr

/-- Năm dương của năm thứ `k` (từ 1) của niên hiệu `nh`; `none` nếu `k` ngoài số năm của niên hiệu. -/
def namTheoNienHieu (nh : NienHieu) (k : Nat) : Option Nat :=
  if 1 ≤ k && k ≤ nh.soNam then some (nh.bat + k - 1) else none

/-- Niên hiệu phủ năm dương `y` (niên hiệu đầu tiên trong danh sách). -/
def phuNam (ds : List NienHieu) (y : Nat) : Option NienHieu :=
  ds.find? fun nh => nh.bat ≤ y && y < nh.bat + nh.soNam

/-- Năm thứ mấy của niên hiệu phủ năm `y`. -/
def namThu (ds : List NienHieu) (y : Nat) : Option Nat :=
  (phuNam ds y).map fun nh => y + 1 - nh.bat

/-! ## Dữ liệu: Lê (sơ và trung hưng) -/

def nienHieuLe : List NienHieu := [
  { ten := "Thái Trinh", han := "泰貞", trieu := .le, bat := 1504, soNam := 1, cum := "泰貞元年", tep := "toan-thu/本紀卷之十四.txt" },
  { ten := "Đoan Khánh", han := "端慶", trieu := .le, bat := 1505, soNam := 4, cum := "端慶元年", tep := "toan-thu/本紀卷之十四.txt" },
  { ten := "Hồng Thuận", han := "洪順", trieu := .le, bat := 1509, soNam := 7, cum := "洪順元年", tep := "toan-thu/本紀卷之十四.txt" },
  { ten := "Quang Thiệu", han := "光紹", trieu := .le, bat := 1516, soNam := 6, cum := "光紹元年", tep := "toan-thu/本紀卷之十五.txt", thangBat := 4 },
  { ten := "Thống Nguyên", han := "統元", trieu := .le, bat := 1522, soNam := 11, cum := "統元元年", tep := "toan-thu/本紀卷之十五.txt", thangBat := 8 },
  { ten := "Nguyên Hòa", han := "元和", trieu := .le, bat := 1533, soNam := 16, cum := "元和元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Thuận Bình", han := "順平", trieu := .le, bat := 1549, soNam := 8, cum := "順平元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Thiên Hữu", han := "天祐", trieu := .le, bat := 1557, soNam := 1, cum := "天祐元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Chính Trị", han := "正治", trieu := .le, bat := 1558, soNam := 14, cum := "正治元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Hồng Phúc", han := "洪福", trieu := .le, bat := 1572, soNam := 1, cum := "洪福元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Gia Thái", han := "嘉泰", trieu := .le, bat := 1573, soNam := 5, cum := "嘉泰元年", tep := "toan-thu-ban-ky-tuc-bien-17.txt" },
  { ten := "Quang Hưng", han := "光興", trieu := .le, bat := 1578, soNam := 22, cum := "光興元年", tep := "toan-thu-ban-ky-tuc-bien-17.txt" },
  { ten := "Thận Đức", han := "愼德", trieu := .le, bat := 1600, soNam := 1, cum := "愼德元年", tep := "toan-thu-ban-ky-tuc-bien-18.txt" },
  { ten := "Hoằng Định", han := "弘定", trieu := .le, bat := 1600, soNam := 20, cum := "弘定元年", tep := "toan-thu-ban-ky-tuc-bien-18.txt", thangBat := 11 }
]

/-! ## Dữ liệu: Mạc (1527–1592) -/

def nienHieuMac : List NienHieu := [
  { ten := "Minh Đức", han := "明德", trieu := .mac, bat := 1527, soNam := 3, cum := "明德元年", tep := "toan-thu/本紀卷之十五.txt", thangBat := 6 },
  { ten := "Đại Chính", han := "大正", trieu := .mac, bat := 1530, soNam := 11, cum := "大正元年", tep := "toan-thu/本紀卷之十五.txt" },
  { ten := "Quảng Hòa", han := "廣和", trieu := .mac, bat := 1541, soNam := 6, cum := "廣和元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Vĩnh Định", han := "永定", trieu := .mac, bat := 1547, soNam := 1, cum := "永定元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Cảnh Lịch", han := "景曆", trieu := .mac, bat := 1548, soNam := 6, cum := "景曆元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Quang Bảo", han := "光寶", trieu := .mac, bat := 1554, soNam := 8, cum := "光寶元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Thuần Phúc", han := "淳福", trieu := .mac, bat := 1562, soNam := 4, cum := "淳福元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Sùng Khang", han := "崇康", trieu := .mac, bat := 1566, soNam := 12, cum := "崇康元年", tep := "toan-thu/本紀卷之十六.txt" },
  { ten := "Diên Thành", han := "延成", trieu := .mac, bat := 1578, soNam := 8, cum := "延成初年", tep := "toan-thu/本紀卷之十七.txt" },
  { ten := "Đoan Thái", han := "端泰", trieu := .mac, bat := 1586, soNam := 2, cum := "端泰初年", tep := "toan-thu-ban-ky-tuc-bien-17.txt" },
  { ten := "Hưng Trị", han := "興治", trieu := .mac, bat := 1588, soNam := 3, cum := "興治元年", tep := "toan-thu-ban-ky-tuc-bien-17.txt" },
  { ten := "Hồng Ninh", han := "洪寧", trieu := .mac, bat := 1591, soNam := 2, cum := "洪寧初年", tep := "toan-thu-ban-ky-tuc-bien-17.txt", chuaKiem := true }
]

/-! ## Dữ liệu: Minh (đầu niên hiệu, từ `DoiChieu.nienHieuMinh`) -/

def nienHieuMing : List NienHieu := [
  { ten := "Chính Đức", han := "正德", trieu := .minh, bat := 1506, soNam := 16, cum := "正德元年", tep := "toan-thu/本紀卷之十四.txt" },
  { ten := "Gia Tĩnh", han := "嘉靖", trieu := .minh, bat := 1522, soNam := 45, cum := "嘉靖元年", tep := "toan-thu/本紀卷之十五.txt" },
  { ten := "Long Khánh", han := "隆慶", trieu := .minh, bat := 1567, soNam := 6, cum := "隆慶元年", tep := "toan-thu-ban-ky-tuc-bien-16.txt" },
  { ten := "Vạn Lịch", han := "萬曆", trieu := .minh, bat := 1573, soNam := 47, cum := "萬曆元年", tep := "toan-thu-ban-ky-tuc-bien-17.txt" },
  { ten := "Thái Xương", han := "泰昌", trieu := .minh, bat := 1620, soNam := 1, chuaKiem := true },
  { ten := "Thiên Khải", han := "天啟", trieu := .minh, bat := 1621, soNam := 7, cum := "天啟元年", tep := "toan-thu-ban-ky-tuc-bien-18.txt" },
  { ten := "Sùng Trinh", han := "崇禎", trieu := .minh, bat := 1628, soNam := 17, cum := "崇禎元年", tep := "toan-thu-ban-ky-tuc-bien-18.txt", chuaKiem := true }
]

/-! ## Kiểm lịch -/

/-- Năm dương ghi trong ngoặc vuông `[yyyy]` của một dòng, nếu có. -/
def namTrongDong (l : String) : Option Nat :=
  (l.splitOn "[").drop 1 |>.findSome? fun p =>
    let s := (p.takeWhile (· != ']')).toString
    if p.contains ']' && s.length == 4 && s.all Char.isDigit then s.toNat? else none

/-- Chữ Hán `nh.cum` nằm dưới đầu mục có năm `nh.bat` trong nội dung `nd` của tệp nguồn.
Năm đầu mục là năm `[yyyy]` gần nhất trên dòng, tính cả dòng đang xét. -/
def kiemCumTrongNguon (nd : String) (nh : NienHieu) : Bool :=
  if nh.cum == "" then false else
  ((nd.splitOn "\n").foldl (init := ((false : Bool), (none : Option Nat))) fun (ok, last) l =>
    let last' := (namTrongDong l).orElse fun _ => last
    if ok then (ok, last') else
      ((l.splitOn nh.cum).length > 1 && last' == some nh.bat, last')).1

/-- Lịch liền mạch trong một triều. Niên hiệu sau bắt đầu đúng năm niên hiệu trước hết (`soNam` đủ năm).
Chỉ khi niên hiệu sau có `thangBat > 0` (corpus ghi đổi giữa năm) thì năm chuyển được chồng một năm.
Gia Thái (5 năm) rồi Quang Hưng 1578 không ghi đổi giữa năm: Gia Thái 6 năm là lỗi (RT-041). -/
def luatLienMach (ds : List NienHieu) : List Loi :=
  ((ds.zip ds.tail).flatMap fun (a, b) =>
    nhungLich (lienMach a b)
      ⟨s!"lichHo:{a.ten}:{b.ten}", s!"niên hiệu {a.ten} ({a.bat}+{a.soNam} năm) và {b.ten} ({b.bat}) không liền mạch"⟩) ++
  ds.flatMap fun nh => nhungLich (nh.soNam ≥ 1) ⟨s!"lichSoNam:{nh.ten}", s!"niên hiệu {nh.ten} không có năm nào"⟩
where
  nhungLich (b : Bool) (l : Loi) : List Loi := if b then [] else [l]
  lienMach (a b : NienHieu) : Bool :=
    if b.thangBat == 0 then a.bat + a.soNam == b.bat
    else b.bat ≤ a.bat + a.soNam && a.bat + a.soNam ≤ b.bat + 1

/-- Song song: với mỗi năm 1527–1592, Lê, Mạc và Minh đều có niên hiệu phủ năm ấy; quy đổi đi về được. -/
def luatSongSong (le : List NienHieu := nienHieuLe) (mac : List NienHieu := nienHieuMac)
    (ming : List NienHieu := nienHieuMing) (namDau : Nat := 1527) (soNamKiem : Nat := 66) : List Loi :=
  (List.range soNamKiem).flatMap fun i =>
    let y := namDau + i
    match phuNam le y, phuNam mac y, phuNam ming y with
    | some l, some m, some g =>
      let rt (nh : NienHieu) := (namTheoNienHieu nh (y + 1 - nh.bat)) == some y
      if rt l && rt m && rt g then [] else [⟨s!"songSong:{y}", s!"năm {y}: quy đổi niên hiệu không về lại năm"⟩]
    | _, _, _ => [⟨s!"songSong:{y}", s!"năm {y} thiếu niên hiệu Lê, Mạc hoặc Minh"⟩]

/-- Cặp (năm thứ Lê, năm thứ Mạc, năm thứ Minh) của một năm dương. -/
def namDoiChieu (y : Nat) : Option (Nat × Nat × Nat) :=
  match namThu nienHieuLe y, namThu nienHieuMac y, namThu nienHieuMing y with
  | some l, some m, some g => some (l, m, g)
  | _, _, _ => none

def luatNienHieu : List Loi :=
  luatLienMach nienHieuLe ++ luatLienMach nienHieuMac ++ luatLienMach nienHieuMing ++ luatSongSong

/-- Niên hiệu có trong danh sách nhưng chưa kiểm được với corpus, in ở mục mở. -/
def niemHieuChuaKiem : List NienHieu :=
  (nienHieuLe ++ nienHieuMac ++ nienHieuMing).filter (·.chuaKiem)

/-! ## Ví dụ kiểm -/

example : namTheoNienHieu { ten := "x", han := "x", trieu := .mac, bat := 1527, soNam := 3 } 1 = some 1527 := by native_decide
example : namTheoNienHieu { ten := "x", han := "x", trieu := .mac, bat := 1527, soNam := 3 } 3 = some 1529 := by native_decide
example : namTheoNienHieu { ten := "x", han := "x", trieu := .mac, bat := 1527, soNam := 3 } 4 = none := by native_decide
example : namTheoNienHieu { ten := "x", han := "x", trieu := .mac, bat := 1527, soNam := 3 } 0 = none := by native_decide

example : namDoiChieu 1527 = some (6, 1, 6) := by native_decide
example : namDoiChieu 1541 = some (9, 1, 20) := by native_decide
example : namDoiChieu 1592 = some (15, 2, 20) := by native_decide

example : (luatLienMach nienHieuMac).isEmpty = true := by native_decide
example : (luatLienMach [{ ten := "a", han := "a", trieu := .mac, bat := 1527, soNam := 3 },
    { ten := "b", han := "b", trieu := .mac, bat := 1531, soNam := 1 }]).isEmpty = false := by native_decide
example : (luatLienMach [{ ten := "a", han := "a", trieu := .mac, bat := 1527, soNam := 3 },
    { ten := "b", han := "b", trieu := .mac, bat := 1530, soNam := 1 }]).isEmpty = true := by native_decide

example : luatNienHieu.isEmpty = true := by native_decide


example : kiemCumTrongNguon "'''丁亥，統元六年（明嘉靖六年）[1527]'''\nx 明德元年 y" { ten := "m", han := "明", trieu := .mac, bat := 1527, soNam := 3, cum := "明德元年" } = true := by native_decide
example : kiemCumTrongNguon "'''丁亥，統元六年（明嘉靖六年）[1527]'''\nx 明德元年 y" { ten := "m", han := "明", trieu := .mac, bat := 1530, soNam := 3, cum := "明德元年" } = false := by native_decide
example : kiemCumTrongNguon "'''丁亥，統元六年（明嘉靖六年）[1527]'''" { ten := "m", han := "明", trieu := .mac, bat := 1527, soNam := 3, cum := "" } = false := by native_decide


end Hrlwm
