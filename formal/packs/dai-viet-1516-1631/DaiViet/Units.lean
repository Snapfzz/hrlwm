import DaiViet.Geography

/-! Hai lát cắt theo mục sử. Năm 1604 chỉ nhập phần Điện Bàn.
Mã trong một lô là chữ Hán, không phải định danh bất biến qua các đời.
Cùng chữ khác cấp trong hai năm không chứng minh hai địa giới trùng nhau. -/
namespace DaiViet.HanhChinh
open Hrlwm

inductive Cap where
  | xu | phu | huyen | chau
  deriving Repr, DecidableEq

structure DonVi where
  han : String
  ten : String
  cap : Cap
  tren : Option String
  deriving Repr, DecidableEq

structure Lo where
  pb : String
  namMuc : Nat
  ds : List DonVi
  deriving Repr

/-- Nhãn đọc của hai lô này. Không suy rộng ra địa danh đồng tự ở vùng khác.
Đối chiếu bản dịch Tiền biên I và Báo Đà Nẵng, xem EVAL-05.md. -/
def tenDoc : String → String
  | "順化" => "Thuận Hóa"
  | "廣南" => "Quảng Nam"
  | "先平" => "Tiên Bình"
  | "肇豐" => "Triệu Phong"
  | "康祿" => "Khang Lộc"
  | "麗水" => "Lệ Thủy"
  | "明靈" => "Minh Linh"
  | "布政" => "Bố Chánh"
  | "武昌" => "Vũ Xương"
  | "海陵" => "Hải Lăng"
  | "廣田" => "Quảng Điền"
  | "香茶" => "Hương Trà"
  | "富榮" => "Phú Vang"
  | "奠磐" => "Điện Bàn"
  | "順平" => "Thuận Bình"
  | "沙盆" => "Sa Bồn"
  | "升華" => "Thăng Hoa"
  | "思義" => "Tư Nghĩa"
  | "懷仁" => "Hoài Nhân"
  | "黎江" => "Lê Giang"
  | "河東" => "Hà Đông"
  | "熙江" => "Hy Giang"
  | "平山" => "Bình Sơn"
  | "慕華" => "Mộ Hoa"
  | "義江" => "Nghĩa Giang"
  | "蓬山" => "Bồng Sơn"
  | "符籬" => "Phù Ly"
  | "綏遠" => "Tuy Viễn"
  | "新福" => "Tân Phúc"
  | "安農" => "An Nông"
  | "和榮" => "Hòa Vang"
  | "延慶" => "Diên Khánh"
  | "富洲" => "Phú Châu"
  | _ => ""

/-- Bung từng nhóm có cùng cấp và đơn vị chủ quản. Không tự tạo cấp trung gian. -/
def nhom (cap : Cap) (tren : Option String) (xs : List String) : List DonVi :=
  xs.map fun han => ⟨han, tenDoc han, cap, tren⟩

def thuanQuang : Lo := ⟨"hc.tq", 1570,
  nhom .xu none ["順化", "廣南"] ++
  nhom .phu (some "順化") ["先平", "肇豐"] ++
  nhom .huyen (some "先平") ["康祿", "麗水", "明靈"] ++
  nhom .chau (some "先平") ["布政"] ++
  nhom .huyen (some "肇豐") ["武昌", "海陵", "廣田",
    "香茶", "富榮", "奠磐"] ++
  nhom .chau (some "肇豐") ["順平", "沙盆"] ++
  nhom .phu (some "廣南") ["升華", "思義", "懷仁"] ++
  nhom .huyen (some "升華") ["黎江", "河東", "熙江"] ++
  nhom .huyen (some "思義") ["平山", "慕華", "義江"] ++
  nhom .huyen (some "懷仁") ["蓬山", "符籬", "綏遠"]⟩

def dienBan : Lo := ⟨"hc.db", 1604,
  nhom .xu none ["廣南"] ++
  nhom .phu (some "廣南") ["奠磐"] ++
  nhom .huyen (some "奠磐") ["新福", "安農",
    "和榮", "延慶", "富洲"]⟩

def cacLo := [thuanQuang, dienBan]

def Lo.tra (l : Lo) (han : String) := l.ds.find? (·.han == han)

def dungCap (l : Lo) (d : DonVi) : Bool :=
  match d.cap, d.tren with
  | .xu, none => true
  | .phu, some k => (l.tra k).any (·.cap == .xu)
  | .huyen, some k | .chau, some k => (l.tra k).any (·.cap == .phu)
  | _, _ => false

/-- Đối chiếu cấu trúc với các vế của chú giải. Bỏ chú tên cũ khi so,
không biến tên cũ thành đơn vị mới. -/
def cum (l : Lo) (phu : String) (cap : Cap) : String :=
  String.intercalate "、" ((l.ds.filter fun d => d.tren == some phu && d.cap == cap).map (·.han))

def khopVan (l : Lo) (p : PhatBieu) : Bool :=
  let co := fun (s : String) => (p.trich.splitOn s).length > 1
  let phu := fun (x : String) => l.ds.filter fun d => d.tren == some x && d.cap == .phu
  let ma := fun (x : String) => (phu x).map (·.han)
  let van := (((p.trich.replace "〈古新平〉" "").replace "〈古丹田〉" "").replace "〈古金茶〉" "").replace "〈古思榮〉" ""
  let khoi := fun (f n : String) =>
    let h := cum l f .huyen
    let c := cum l f .chau
    f ++ "府領縣" ++ n ++ "：" ++ h ++ (if c.isEmpty then "" else
      (if f == "先平" then "，州一：" else "，州二：") ++ c)
  match l.pb with
  | "hc.tq" =>
    let a := String.intercalate "；" ((ma "順化").map fun f => khoi f (if f == "先平" then "三" else "六"))
    let b := String.intercalate "；" ((ma "廣南").map fun f => khoi f "三")
    l.namMuc == 1570 && l.ds.length == 28 && (ma "順化").length == 2 && (ma "廣南").length == 3 &&
      van == "黎順化二府九縣三州，" ++ a ++ "。廣南三府九縣，" ++ b ++ "。"
  | "hc.db" => l.namMuc == 1604 && l.ds.length == 7 && ma "廣南" == ["奠磐"] &&
      co ("以肇豐府奠磐縣置為奠磐府，管五縣〈" ++ cum l "奠磐" .huyen ++ "〉，隸廣南處")
  | _ => false

def kiemLo (ps : List PhatBieu) (l : Lo) : List Loi :=
  luatMa ("donVi:" ++ l.pb) (l.ds.map (·.han)) ++
  (l.ds.flatMap fun d =>
    nhungB (dungCap l d && d.ten == tenDoc d.han && !d.ten.trimAscii.isEmpty)
      ⟨"cap:" ++ d.han, "Sai cấp, thiếu đơn vị chủ quản hoặc tên đọc"⟩) ++
  nhungB (match ps.filter (·.ma == l.pb) with
    | [p] => p.nguon == "DNTL" && p.tu == l.namMuc && p.den == l.namMuc && khopVan l p
    | _ => false) ⟨"van:" ++ l.pb, "Sai nguồn, niên đại hoặc danh sách trực thuộc"⟩

def nhap (ps : List PhatBieu) (ls : List Lo) : Except (List Loi) (List Lo) :=
  let loi := luatMa "lo" (ls.map (·.pb)) ++
    (["hc.tq","hc.db"].flatMap fun k => nhungB (ls.any (·.pb == k)) ⟨"thieu:" ++ k, "Thiếu lô"⟩) ++
    ls.flatMap (kiemLo ps)
  if loi.isEmpty then .ok ls else .error loi

def loiHanhChinh : List Loi := match nhap phatBieu cacLo with
  | .ok _ => []
  | .error es => es

/-- Không trả dữ liệu một phần khi lô bị lỗi. Không nội suy năm vắng mặt. -/
def daNhap := (nhap phatBieu cacLo).toOption.getD []

def traNam (n : Nat) (han : String) : Option DonVi :=
  (daNhap.find? (·.namMuc == n)).bind (·.tra han)

def duongDan (n : Nat) (han : String) : List String :=
  match traNam n han with
  | none => []
  | some d =>
    let cha := d.tren.bind (traNam n)
    let ong := cha.bind fun p => p.tren.bind (traNam n)
    [some d, cha, ong].filterMap fun o => o.map (·.ten)

-- Đếm tên đọc một lần theo chữ Hán, cạnh trực thuộc trực tiếp và cấp theo mục.
-- Không tính lại năm, mã nguồn, tên chữ Hán trong trích dẫn hay đường dẫn suy ra.
def soGiaTri : Nat :=
  let ds := daNhap.flatMap (·.ds)
  (ds.map (·.han)).eraseDups.length + (ds.filter (·.tren.isSome)).length +
    (ds.map fun d => (d.han, d.cap)).eraseDups.length

example : loiHanhChinh = [] := by native_decide
example : duongDan 1570 "奠磐" = ["Điện Bàn", "Triệu Phong", "Thuận Hóa"] := by native_decide
example : duongDan 1604 "奠磐" = ["Điện Bàn", "Quảng Nam"] := by native_decide
example : duongDan 1604 "和榮" = ["Hòa Vang", "Điện Bàn", "Quảng Nam"] := by native_decide
example : duongDan 1599 "奠磐" = [] := by native_decide

private def loiThu (ls : List Lo) (ma : String) (ps := phatBieu) : Bool :=
  match nhap ps ls with
  | .error es => es.any (·.ma == ma)
  | .ok _ => false

private def doi (k : String) (f : DonVi → DonVi) : Lo :=
  { thuanQuang with ds := thuanQuang.ds.map fun d => if d.han == k then f d else d }

example : loiThu [] "thieu:hc.db" = true := by native_decide
example : loiThu (thuanQuang :: cacLo) "maTrung:lo:hc.tq" = true := by native_decide
example : loiThu [{ thuanQuang with ds := thuanQuang.ds ++ thuanQuang.ds.take 1 }, dienBan]
    "maTrung:donVi:hc.tq:順化" = true := by native_decide
example : loiThu [doi "奠磐" (fun d => { d with tren := some "升華" }), dienBan]
    "van:hc.tq" = true := by native_decide
example : loiThu [doi "肇豐" (fun d => { d with tren := some "奠磐" }), dienBan]
    "cap:肇豐" = true := by native_decide
example : loiThu [doi "武昌" (fun d => { d with tren := some "missing" }), dienBan]
    "cap:武昌" = true := by native_decide
example : loiThu [doi "武昌" (fun d => { d with ten := " " }), dienBan]
    "cap:武昌" = true := by native_decide
example : loiThu [thuanQuang, { dienBan with namMuc := 1570 }] "van:hc.db" = true := by native_decide
example : loiThu cacLo "van:hc.tq" (phatBieu.filter (·.ma != "hc.tq")) = true := by native_decide
example : loiThu cacLo "van:hc.tq" (phatBieu.map fun p =>
    if p.ma == "hc.tq" then { p with nguon := "TT16" } else p) = true := by native_decide
example : loiThu cacLo "van:hc.db" (phatBieu.map fun p =>
    if p.ma == "hc.db" then { p with trich := "管五縣" } else p) = true := by native_decide

example : loiThu [doi "廣南" (fun d => { d with ten := "Thuận Hóa" }), dienBan]
    "cap:廣南" = true := by native_decide
example : duongDan 1570 "黎江" = ["Lê Giang", "Thăng Hoa", "Quảng Nam"] := by native_decide
example : loiThu cacLo "van:hc.db" (phatBieu.map fun p =>
    if p.ma == "hc.db" then { p with tu := 1570, den := 1570 } else p) = true := by native_decide

end DaiViet.HanhChinh
