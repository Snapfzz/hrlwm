import Hrlwm.Rules
import Hrlwm.EraNames
/-!
# HRLWM · Tháng nhuận: máy đọc và kiểm

Đọc bảng tháng nhuận từ tsv (`lichTuTsv`), kiểm một dòng với tệp nguồn (`kiemDongThangNhuan`), đọc số năm
niên hiệu bằng chữ Hán (`soHanNam`), kiểm chú thích đổi niên hiệu giữa năm (`kiemThangBatNguon`). Bảng tháng nhuận
của từng sách và luật phủ năm của sách nằm ở instance.
-/
namespace Hrlwm

/-! ## Tháng nhuận (EVAL-08 việc 9)

Tệp `packs/dai-viet-1516-1631/calendar/leap-months.tsv`: 77 dòng, một cho mỗi năm 1525–1601. Năm có ghi chép tháng
nhuận (`閏N月` dưới đầu mục năm trong corpus) có tháng, tệp (đường dẫn dưới `packs/dai-viet-1516-1631/sources/`), dòng,
khung (đầu mục năm) và cụm `閏N月`. Năm không có ghi chép là `chưa biết`: không suy bằng lịch Trung Hoa.
`thangNhuanBang` (năm có ghi chép) phải bằng tệp lúc chạy (`soSanhLichTsv`). Mỗi dòng phải đúng với dòng
nguồn (`kiemDongThangNhuan`): cụm đúng tháng, dòng chứa cụm, khung nằm trong 40 dòng trên và đúng năm.
Năm từ niên hiệu Minh (`嘉靖十八年`) đổi theo `nienHieuMing` (năm đầu 1522 của 嘉靖). -/

/-- Chữ Hán của tháng âm 1–12, như corpus viết trong `閏…月` (`正` là tháng 1, `十二` là tháng 12). -/
def thangChuHan (t : Nat) : String :=
  if t == 0 || t > 12 then "" else
  ["正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二"].getD (t - 1) ""

/-- Một năm có tháng nhuận đã có nguồn: năm, tháng, tệp, dòng, niên hiệu (chữ Hán, nếu đếm theo đời), khung và cụm. -/
structure ThangNhuanDong where
  nam : Nat
  thang : Nat
  tep : String
  dong : Nat
  hieu : String
  khung : String
  cum : String
  deriving Repr, BEq

/-- Một dòng đọc từ tệp. `thang = none` là `chưa biết`. -/
structure DongLichTsv where
  nam : Nat
  thang : Option Nat
  tep : String
  dong : Nat
  hieu : String
  khung : String
  cum : String
  deriving Repr, BEq

/-- Đọc `thang-nhuan.tsv`: bỏ tiêu đề; `-` là rỗng. -/
def lichTuTsv (t : String) : List DongLichTsv :=
  ((t.splitOn "\n").drop 1).filterMap fun d =>
    let c := (d.splitOn "\t").toArray
    if c.size < 8 then none else
    let mot (s : String) : String := if s == "-" then "" else s
    some { nam := (c[0]!).toNat?.getD 0, thang := (c[1]!).toNat?, tep := mot c[2]!,
           dong := (c[3]!).toNat?.getD 0, hieu := mot c[4]!, khung := mot c[5]!, cum := mot c[6]! }

/-- Các năm có tháng nhuận đã có nguồn trong tệp, theo đúng dạng `ThangNhuanDong`. -/
def thangNhuanTuTsv (ds : List DongLichTsv) : List ThangNhuanDong :=
  ds.filterMap fun d => d.thang.map fun t =>
    { nam := d.nam, thang := t, tep := d.tep, dong := d.dong, hieu := d.hieu, khung := d.khung, cum := d.cum }

/-- Cụm `s` có chứa `sub` (không rỗng). -/
def chuaCum (s sub : String) : Bool := sub != "" && (s.splitOn sub).length > 1

/-- Số Hán 1–9. -/
def soHan : Char → Option Nat
  | '一' => some 1 | '二' => some 2 | '三' => some 3 | '四' => some 4 | '五' => some 5
  | '六' => some 6 | '七' => some 7 | '八' => some 8 | '九' => some 9 | _ => none

/-- Số năm của đời niên hiệu, đọc từ chữ Hán trước 年 (`十八年` → 18, `二十年` → 20). -/
def soHanNam (s : String) : Option Nat :=
  match ((s.takeWhile (· != '年')).toString).toList with
  | ['十'] => some 10
  | ['十', b] => (soHan b).map (10 + ·)
  | [a, '十'] => (soHan a).map (· * 10)
  | [a, '十', b] => (soHan a).bind fun x => (soHan b).map fun y => x * 10 + y
  | [a] => soHan a
  | _ => none

/-- Năm dương của năm thứ `n` của niên hiệu có chữ Hán `han` (bảng `nienHieuMing`). -/
def namTheoHan (han : String) (n : Nat) : Option Nat :=
  (nienHieuMing.find? (·.han == han)).map fun nh => nh.bat + n - 1

/-- Tiêu đề năm trong corpus: dòng có `[yyyy]`. -/
def laTieuDeNam (l : String) : Bool := (namTrongDong l).isSome

/-- Khung phải là tiêu đề gần nhất phía trên dòng tháng nhuận (EVAL-09 §3, RT9-086): nếu giữa khung và dòng
có tiêu đề `[yyyy]` khác thì cụm nằm dưới năm khác. Khung là dòng chứa khung gần nhất trong 40 dòng trên dòng
(gồm chính dòng ấy). Trả `true` khi có tiêu đề khác chen giữa. -/
def khungBiChen (ls : Array String) (dong : Nat) (khung : String) : Bool :=
  let lo := if dong > 40 then dong - 41 else 0
  match ((List.range (dong - lo)).map (lo + ·)).filter (fun j => chuaCum ls[j]! khung) |>.getLast? with
  | none => false
  | some k => (List.range (dong - 2 - k)).any fun j => laTieuDeNam ls[k + 1 + j]!

/-- Kiểm một dòng tháng nhuận với tệp nguồn `nd`. `none` khi khớp, ngược lại là lý do. -/
def kiemDongThangNhuan (r : ThangNhuanDong) (nd : String) : Option String :=
  let ls := (nd.splitOn "\n").toArray
  let cumDung := "閏" ++ thangChuHan r.thang ++ "月"
  if r.cum != cumDung then some s!"cụm '{r.cum}' không đúng tháng {r.thang} (cần '{cumDung}')"
  else if r.dong == 0 || r.dong > ls.size then some s!"dòng {r.dong} nằm ngoài {r.tep}"
  else if !chuaCum ls[r.dong - 1]! r.cum then some s!"dòng {r.dong} của {r.tep} không chứa '{r.cum}'"
  else
    let lo := if r.dong > 40 then r.dong - 41 else 0
    let coKhung := (List.range (r.dong - lo)).any fun j => chuaCum ls[lo + j]! r.khung
    if !coKhung then some s!"khung '{r.khung}' không thấy trong 40 dòng trên dòng {r.dong} của {r.tep}"
    else if khungBiChen ls r.dong r.khung then
      some s!"khung '{r.khung}' không phải tiêu đề gần nhất trên dòng {r.dong} của {r.tep}: có tiêu đề năm khác chen giữa"
    else if r.hieu == "" then
      (if r.khung == s!"[{r.nam}]" then none else some s!"khung '{r.khung}' không phải năm {r.nam}")
    else
      let rest : String := if r.khung.startsWith r.hieu then (r.khung.drop r.hieu.length).toString else r.khung
      match soHanNam rest with
      | none => some s!"khung '{r.khung}' không đọc được số năm của niên hiệu"
      | some n =>
        match namTheoHan r.hieu n with
        | none => some s!"niên hiệu '{r.hieu}' không có trong nienHieuMing"
        | some y => if y == r.nam then none else some s!"khung '{r.khung}' là năm {y}, không phải {r.nam}"

/-- Niên hiệu đổi giữa năm (`thangBat` > 0) phải có chú thích `N月以後` cùng dòng với tên niên hiệu trong nguồn
(`nd` là nội dung tệp nguồn của niên hiệu). Lệch tháng thì trả lý do (RT9-087). `none` khi khớp hoặc không có `thangBat`. -/
def kiemThangBatNguon (nd : String) (nh : NienHieu) : Option String :=
  if nh.thangBat == 0 then none else
  let cumThang := thangChuHan nh.thangBat ++ "月以後"
  let ls := (nd.splitOn "\n").toArray
  if ls.any fun l => chuaCum l cumThang && chuaCum l nh.cum then none
  else some s!"niên hiệu {nh.ten}: nguồn {nh.tep} không ghi đổi sang {nh.cum} sau tháng {nh.thangBat} ('{cumThang}')"

end Hrlwm
