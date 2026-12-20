import Hrlwm.Rules
import Hrlwm.CanChi
/-!
# HRLWM · Đối chiếu câu trích với nguyên văn trong corpus

Phát biểu nào dẫn nguồn có tệp nguyên văn (`NguonTL.tep`, trong `packs/dai-viet-1516-1631/sources/`: một tệp
hoặc một thư mục các trang `*.txt`) thì câu trích phải có thật trong tệp, dài ít nhất sáu chữ
Hán, và mọi chỗ nó xuất hiện phải nằm dưới một đầu mục năm ứng với khoảng năm phát biểu khai.
Cách đọc đầu mục theo từng nguồn (`NguonTL.kieu`):

* `tt`: `'''` rồi hai chữ can chi (Toàn thư).
* `dntl`: can chi rồi số năm và `年` (`庚午十七年`, `戊午元年`), hoặc can chi rồi `，` hoặc mùa
  (`癸巳，`, `乙巳夏五月`) như các mục năm tiền biên q.1. Dòng không có đầu mục thuộc đầu mục trước.
* `cm`: `{{annotate|` can chi `}}` (Cương mục).
* `minhYL`: `=={{YL|niên hiệu N年}}==`, năm chính xác = năm đầu niên hiệu + N − 1.
* `khong`: không có đầu mục năm, chỉ kiểm có mặt (tiểu truyện Đại Nam liệt truyện).

Trước khi so khớp, cả nguyên văn lẫn câu trích được chuẩn hóa: bỏ `{{注|…}}` và `〈…〉`, bỏ vỏ
mẫu `{{tên|` `}}` (giữ nội dung), bỏ khoảng trắng. Phần thuần ở đây, có ví dụ kiểm;
`lake exe kiemtra` đọc tệp thật rồi gọi `doiChieuTrich`. Thiếu tệp là lỗi, không phải qua.
-/
namespace Hrlwm

/-- Cách đọc đầu mục năm trong tệp nguyên văn của một nguồn (xem `Hrlwm.Citation`). -/
inductive KieuMuc where
  /-- `'''` rồi can chi (Toàn thư). -/
  | tt
  /-- Can chi rồi số năm, hoặc `，`, hoặc mùa (Đại Nam thực lục). -/
  | dntl
  /-- `{{annotate|` can chi `}}` (Cương mục). -/
  | cm
  /-- `=={{YL|niên hiệu N年}}==`, năm chính xác (Minh sử). -/
  | minhYL
  /-- Không có đầu mục năm: chỉ kiểm có mặt. -/
  | khong
  deriving Repr, DecidableEq

structure PhatBieu where
  ma : String
  nguon : String
  /-- Chỗ trong nguồn: quyển, năm mục, hoặc URL. -/
  cho : String
  /-- Đoạn nguyên văn; bắt buộc khi nguồn có tệp trong corpus. -/
  trich : String := ""
  noiDung : String
  tu : Nat
  den : Nat

/-- Chữ Hán (CJK thống nhất, phần mở rộng A và B). -/
def laChuHan (c : Char) : Bool :=
  let n := c.toNat
  (decide (0x3400 ≤ n) && decide (n ≤ 0x9FFF)) || (decide (0x20000 ≤ n) && decide (n ≤ 0x2FA1F))

/-- Bỏ mọi đoạn bắt đầu bằng `dau` và kết thúc bằng `cuoi` (kể cả hai dấu). -/
def boDoan (dau cuoi s : String) : String :=
  match s.splitOn dau with
  | [] => ""
  | d :: ds => d ++ String.join (ds.map fun p => match p.splitOn cuoi with
      | [] => ""
      | _ :: rest => cuoi.intercalate rest)

/-- Bỏ vỏ mẫu `{{tên|` ở đầu, giữ nội dung bên trong: `{{annotate|癸卯}}` ↦ `癸卯`. -/
def boVoMau (s : String) : String :=
  match s.splitOn "{{" with
  | [] => ""
  | d :: ds => d ++ String.join (ds.map fun p => match p.splitOn "|" with
      | a :: rest@(_ :: _) => if a.contains '}' then p else "|".intercalate rest
      | _ => p)

/-- Chuẩn hóa để so khớp: bỏ `{{注|…}}`, `〈…〉`, vỏ mẫu và mọi khoảng trắng. -/
def chuanNguyen (s : String) : String :=
  String.ofList ((String.join ((boVoMau (boDoan "〈" "〉" (boDoan "{{注|" "}}" s))).splitOn "}}")).toList.filter
    (!·.isWhitespace))

/-- Số một chữ: 一…九. -/
def soDonVi (s : String) : Option Nat :=
  match s.toList with
  | [c] => ("一二三四五六七八九".toList.findIdx? (· == c)).map (· + 1)
  | _ => none

/-- Số năm trong niên hiệu: 元, 一…十, 十一…十九, 二十…, 廿, 廿X. -/
def soNam (s : String) : Option Nat :=
  if s == "元" then some 1
  else if s.startsWith "廿" then
    let r := String.ofList (s.toList.drop 1)
    if r.isEmpty then some 20 else (soDonVi r).map (20 + ·)
  else match s.splitOn "十" with
    | [a] => soDonVi a
    | [a, b] => do
      let x ← if a.isEmpty then some 1 else soDonVi a
      let y ← if b.isEmpty then some 0 else soDonVi b
      return x * 10 + y
    | _ => none

/-- Niên hiệu Minh dùng trong `{{YL|…}}` và năm đầu của mỗi niên hiệu. -/
def nienHieuMinh : List (String × Nat) :=
  [("正德", 1506), ("嘉靖", 1522), ("隆慶", 1567), ("萬曆", 1573), ("泰昌", 1620), ("天啟", 1621), ("崇禎", 1628)]

/-- Đầu mục năm: can chi (đúng năm nào có can chi ấy trong khoảng) hoặc năm chính xác. -/
inductive DauMuc where
  | canChi (chu : String)
  | nam (y : Nat)
  deriving Repr, DecidableEq

/-- Đầu mục năm của một dòng, nếu dòng ấy là đầu mục: hai chữ can chi sau `'''`. -/
def dauMucNam (dong : String) : Option String :=
  if dong.startsWith "'''" then
    match (dong.toList.drop 3) with
    | a :: b :: _ => if canHan.contains a && chiHan.contains b then some (String.ofList [a, b]) else none
    | _ => none
  else none

/-- Đầu mục Đại Nam thực lục: can chi, rồi số năm và `年`, hoặc `，`, hoặc một mùa. -/
def dauMucDNTL (dong : String) : Option DauMuc :=
  match dong.toList with
  | a :: b :: rest =>
    if canHan.contains a && chiHan.contains b then
      let so := rest.takeWhile (fun c => "元一二三四五六七八九十廿".toList.contains c)
      let sau := rest.drop so.length
      if rest.head? == some '，' || rest.head?.any (fun c => "春夏秋冬".toList.contains c) ||
          (!so.isEmpty && sau.head? == some '年') then
        some (.canChi (String.ofList [a, b]))
      else none
    else none
  | _ => none

/-- Đầu mục Cương mục: `{{annotate|` can chi `}}`. -/
def dauMucCM (dong : String) : Option DauMuc :=
  if !dong.startsWith "{{annotate|" then none else
  match (dong.toList.drop "{{annotate|".length) with
  | a :: b :: '}' :: '}' :: _ =>
    if canHan.contains a && chiHan.contains b then some (.canChi (String.ofList [a, b])) else none
  | _ => none

/-- Đầu mục niên hiệu Minh: `=={{YL|嘉靖二十年}}==`, năm = năm đầu niên hiệu + N − 1. -/
def dauMucMinh (dong : String) : Option DauMuc :=
  if !dong.startsWith "=={{YL|" then none else
  match (String.ofList (dong.toList.drop "=={{YL|".length)).splitOn "}}" with
  | ten :: _ => do
    let than ← if ten.endsWith "年" then some (String.ofList ten.toList.dropLast) else none
    let r ← nienHieuMinh.find? (fun r => than.startsWith r.1)
    let n ← soNam (String.ofList (than.toList.drop 2))
    return .nam (r.2 + n - 1)
  | _ => none

/-- Đầu mục của một dòng theo cách đọc của nguồn. -/
def dauMuc (k : KieuMuc) (dong : String) : Option DauMuc :=
  match k with
  | .tt => (dauMucNam dong).map DauMuc.canChi
  | .dntl => dauMucDNTL dong
  | .cm => dauMucCM dong
  | .minhYL => dauMucMinh dong
  | .khong => none

/-- Dấu tách hai tệp nối trong một thư mục nguồn: đặt lại đầu mục về không. -/
def dauTep : String := "⟦tệp mới⟧"

/-- Các đầu mục phủ lên từng lần xuất hiện của `trich` (đã chuẩn hóa). Mỗi lần một mục. -/
def mucChua (k : KieuMuc) (noiDung trich : String) : List (Option DauMuc) := Id.run do
  let mut cur : Option DauMuc := none
  let mut out : List (Option DauMuc) := []
  for d in noiDung.splitOn "\n" do
    if d == dauTep then cur := none
    else if let some m := dauMuc k d then cur := some m
    let dem := ((chuanNguyen d).splitOn trich).length - 1
    for _ in List.range dem do out := out ++ [cur]
  return out

/-- Đầu mục khớp khoảng năm `[tu, den]`: can chi có năm nào trong khoảng, hoặc năm chính xác nằm trong khoảng. -/
def hopNam (tu den : Nat) : Option DauMuc → Bool
  | none => false
  | some (.canChi c) => (List.range (den + 1 - tu)).any fun i => canChiHan (tu + i) == c
  | some (.nam y) => decide (tu ≤ y ∧ y ≤ den)

def mucNoi : Option DauMuc → String
  | none => "?"
  | some (.canChi c) => c
  | some (.nam y) => toString y

/-- Lỗi đối chiếu của một phát biểu với nội dung tệp nguyên văn của nguồn nó dẫn. -/
def doiChieuTrich (tep noiDung : String) (k : KieuMuc) (p : PhatBieu) : List Loi :=
  let t := chuanNguyen p.trich
  if t.isEmpty then [] else
  let nChu := (t.toList.filter laChuHan).length
  if nChu < 6 then
    [⟨s!"trichQuaNgan:{p.ma}", s!"phát biểu {p.ma}: câu trích 「{t}」 chỉ có {nChu} chữ Hán, dưới 6 chữ nên không đối chiếu được"⟩]
  else
  let mucs := mucChua k noiDung t
  if mucs.isEmpty then
    [⟨s!"trichKhongCo:{p.ma}", s!"phát biểu {p.ma}: câu trích 「{t}」 không có trong {tep}"⟩]
  else if k == KieuMuc.khong || mucs.all (hopNam p.tu p.den) then []
  else
    let thay := ", ".intercalate (mucs.map mucNoi)
    [⟨s!"trichSaiNam:{p.ma}", s!"phát biểu {p.ma}: câu trích nằm dưới mục {thay} trong {tep}, mà khai năm {p.tu}–{p.den} ({canChiHan p.tu})"⟩]

/-! ## Ví dụ kiểm -/

private def pbThu (trich : String) (tu den : Nat) : PhatBieu := ⟨"x", "N", "", trich, "n", tu, den⟩

private def loiMa (k : KieuMuc) (noiDung : String) (p : PhatBieu) : List String :=
  (doiChieuTrich "m" noiDung k p).map (·.ma)

private def tepTT : String :=
  "'''癸酉，嘉泰元年[1573]'''\n帝避于蔗田，有僚等跪拜于田\n'''甲戌，二年[1574]'''\n他事\n"

private def tepDNTL : String :=
  "庚午十七年春三月，築長育{{注|社名}}壘，初\n辛未十八年夏六月，皇長子\n秋八月，日麗壘{{注|即今廣平長城}}成。\n"

private def tepDNTLCanChi : String :=
  "癸巳，迎立黎昭尊之少子寧為帝\n乙巳夏五月辛巳，莫降將名忠{{注|缺姓}}進毒，肇祖崩\n"

private def tepCM : String :=
  "{{annotate|癸卯}}十一年{{annotate|莫廣和三年}}帝進軍西都，莫宦者楊執一降。\n" ++
  "帝進軍至西都城，營于義略。莫總鎭宦者忠厚侯楊執一率其子弟詣軍前拜見，三軍大喜。\n{{annotate|甲辰}}十二年\n"

private def tepMinh : String :=
  "=={{YL|嘉靖二十年}}==\n某事發生於此年，甲子之年也。\n=={{YL|萬曆元年}}==\n另有記述於萬曆之初。\n"

-- chuẩn hóa: vỏ mẫu, chú thích, khoảng trắng
example : chuanNguyen "建營於愛子〈社名，屬武昌縣，即今登昌〉" = "建營於愛子" := by native_decide
example : chuanNguyen "建營於愛子{{注|社名，屬武昌縣}}" = "建營於愛子" := by native_decide
example : chuanNguyen "{{annotate|癸卯}}十一年" = "癸卯十一年" := by native_decide
example : chuanNguyen " 帝 避\t於 " = "帝避於" := by native_decide

-- số năm và đầu mục
example : canChiHan 1573 = "癸酉" := by native_decide
example : canChiHan 1545 = "乙巳" := by native_decide
example : canChiHan 1630 = "庚午" := by native_decide
example : soNam "元" = some 1 := by native_decide
example : soNam "十七" = some 17 := by native_decide
example : soNam "二十" = some 20 := by native_decide
example : soNam "廿二" = some 22 := by native_decide
example : soNam "" = none := by native_decide
example : dauMucNam "'''甲戌，二年[1574]'''" = some "甲戌" := by native_decide
example : dauMuc .tt "'''癸酉，嘉泰元年[1573]'''" = some (.canChi "癸酉") := by native_decide
example : dauMuc .dntl "庚午十七年春三月" = some (.canChi "庚午") := by native_decide
example : dauMuc .dntl "戊午元年{{注|黎正治元年}}冬十月" = some (.canChi "戊午") := by native_decide
example : dauMuc .dntl "癸巳，迎立黎昭尊" = some (.canChi "癸巳") := by native_decide
example : dauMuc .dntl "乙巳夏五月辛巳" = some (.canChi "乙巳") := by native_decide
example : dauMuc .dntl "秋八月，日麗壘" = none := by native_decide
example : dauMuc .cm "{{annotate|癸卯}}十一年" = some (.canChi "癸卯") := by native_decide
example : dauMuc .cm "帝進軍至西都城" = none := by native_decide
example : dauMuc .minhYL "=={{YL|嘉靖二十年}}==" = some (.nam 1541) := by native_decide
example : dauMuc .minhYL "=={{YL|正德元年}}==" = some (.nam 1506) := by native_decide
example : dauMuc .minhYL "=={{YL|崇禎十六年}}==" = some (.nam 1643) := by native_decide
example : dauMuc .khong "庚午十七年春三月" = none := by native_decide

-- TT: đúng năm, sai năm, không có, quá ngắn, trước mọi đầu mục
example : loiMa .tt tepTT (pbThu "帝避于蔗田，有僚等跪拜于田" 1573 1573) = [] := by native_decide
example : loiMa .tt tepTT (pbThu "帝避于蔗田，有僚等跪拜于田" 1574 1574) = ["trichSaiNam:x"] := by native_decide
example : loiMa .tt tepTT (pbThu "帝避于甘田，有僚等跪拜于田" 1573 1573) = ["trichKhongCo:x"] := by native_decide
example : loiMa .tt tepTT (pbThu "帝避于蔗田" 1573 1573) = ["trichQuaNgan:x"] := by native_decide
example : loiMa .tt ("帝出于此地是也\n" ++ tepTT) (pbThu "帝出于此地是也" 1573 1573) = ["trichSaiNam:x"] := by native_decide
-- chú thích trong nguyên văn bị bỏ khi so khớp
example : loiMa .tt "'''癸酉，嘉泰元年[1573]'''\n帝避于蔗田{{注|社名}}，有僚等跪拜于田\n"
    (pbThu "帝避于蔗田〈社名〉，有僚等跪拜于田" 1573 1573) = [] := by native_decide

-- DNTL: năm do can chi, phải khớp mọi chỗ xuất hiện, tách tệp đặt lại đầu mục
example : loiMa .dntl tepDNTL (pbThu "庚午十七年春三月，築長育壘" 1630 1630) = [] := by native_decide
example : loiMa .dntl tepDNTL (pbThu "庚午十七年春三月，築長育壘" 1631 1631) = ["trichSaiNam:x"] := by native_decide
example : loiMa .dntl tepDNTL (pbThu "秋八月，日麗壘〈即今廣平長城〉成" 1631 1631) = [] := by native_decide
example : loiMa .dntl tepDNTL (pbThu "秋八月，日麗壘〈即今廣平長城〉成" 1630 1630) = ["trichSaiNam:x"] := by native_decide
example : loiMa .dntl tepDNTL (pbThu "築長育壘" 1630 1630) = ["trichQuaNgan:x"] := by native_decide
example : loiMa .dntl tepDNTL (pbThu "築長育城牆於此地" 1630 1630) = ["trichKhongCo:x"] := by native_decide
example : loiMa .dntl ("辛未十八年夏六月，皇長子\n" ++ dauTep ++ "\n秋八月，日麗壘成\n") (pbThu "秋八月，日麗壘成" 1631 1631)
    = ["trichSaiNam:x"] := by native_decide
example : loiMa .dntl tepDNTLCanChi (pbThu "莫降將名忠〈缺姓〉進毒，肇祖崩" 1545 1545) = [] := by native_decide
example : loiMa .dntl tepDNTLCanChi (pbThu "莫降將名忠〈缺姓〉進毒，肇祖崩" 1533 1533) = ["trichSaiNam:x"] := by native_decide

-- CM: đầu mục {{annotate|can chi}}, và đoạn không đầu mục thuộc mục trước
example : loiMa .cm tepCM (pbThu "莫總鎭宦者忠厚侯楊執一率其子弟詣軍前拜見" 1543 1543) = [] := by native_decide
example : loiMa .cm tepCM (pbThu "莫總鎭宦者忠厚侯楊執一率其子弟詣軍前拜見" 1544 1544) = ["trichSaiNam:x"] := by native_decide
example : loiMa .cm tepCM (pbThu "帝進軍西都，莫宦者楊執一降" 1543 1543) = [] := by native_decide

-- niên hiệu Minh: năm chính xác
example : loiMa .minhYL tepMinh (pbThu "某事發生於此年，甲子之年也" 1541 1541) = [] := by native_decide
example : loiMa .minhYL tepMinh (pbThu "某事發生於此年，甲子之年也" 1542 1542) = ["trichSaiNam:x"] := by native_decide
example : loiMa .minhYL tepMinh (pbThu "另有記述於萬曆之初" 1573 1573) = [] := by native_decide

-- khong: chỉ kiểm có mặt
example : loiMa .khong "皇女玉寶，太祖皇帝姊也，適鄭檢。\n" (pbThu "皇女玉寶，太祖皇帝姊也，適鄭檢" 1000 1000) = [] := by native_decide
example : loiMa .khong "皇女玉寶，太祖皇帝姊也，適鄭檢。\n" (pbThu "皇女玉寶，太祖皇帝姊也，適鄧檢" 1000 1000) = ["trichKhongCo:x"] := by native_decide

end Hrlwm
