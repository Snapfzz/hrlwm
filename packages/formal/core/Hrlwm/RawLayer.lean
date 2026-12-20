import Hrlwm.Sha1
import Std.Data.HashMap
/-!
# Tầng thô: `packs/dai-viet-1516-1631/records/records.tsv`

Đọc bản ghi tầng thô lúc chạy (không `include_str`, file ~15 MB), kiểm cấu trúc và năm,
rồi kiểm từng bản ghi khớp dòng gốc trong `packs/dai-viet-1516-1631/sources/` bằng SHA-1 (`Hrlwm.Sha1`).
Mô tả cột và quy tắc sinh: `packs/dai-viet-1516-1631/records/README.md`, `packages/tools/historical/build-records.py`.

## Quy tắc đếm sổ cái tầng thô (`soTang`)

1. Chỉ đếm bản ghi đã kiểm: sha1 khớp dòng gốc. Bản ghi lỗi nằm trong danh sách lỗi, không đếm.
2. Tầng `loiViet` và `khuVuc` đếm riêng; một bản ghi chỉ thuộc một tầng.
3. Trong cùng tầng, khử trùng theo `sha1`, giữ bản đầu tiên theo thứ tự tệp TSV.
   Số bản ghi bị bỏ được in ra (`trungSha1`). Cùng một dòng có thể đứng ở hai tầng; mỗi tầng đếm một lần.
4. Mỗi bản ghi giữ = 3 tham số (văn, nguồn, vị trí `tep:dong`), cộng 2 nếu có năm (`nam_tu`, `nam_den`).
5. `dinhViet` đếm trong tập đã khử trùng của mỗi tầng: `dinhViet > 0` là dính Đại Việt (2 mạnh, 1 yếu).
   Các cột `nam_nguon` và `loai` chỉ là nhãn; không có bản ghi nào bị loại vì chúng. Số chính là sổ
   cái `soTang` (mọi bản ghi đã khử trùng). `soTangLoc` là góc nhìn phụ, in bên cạnh, không thay số chính.
6. Các tầng không cộng vào nhau và không cộng vào `tongThamSo` (tầng tinh). Ghi chú về Minh sử bảng cũ nằm ở repo sách.
-/
namespace Hrlwm.TangTho

open Std

inductive Tang where
  | loiViet
  | khuVuc
  deriving Repr, BEq, DecidableEq, Inhabited

def Tang.tenTang : Tang → String
  | .loiViet => "loiViet"
  | .khuVuc => "khuVuc"

def Tang.doc? : String → Option Tang
  | "loiViet" => some .loiViet
  | "khuVuc" => some .khuVuc
  | _ => none

structure BanGhi where
  ma : String
  nguon : String
  tep : String
  dong : Nat
  namTu : Option Int
  namDen : Option Int
  kieuMuc : String
  tang : Tang
  van : String
  sha1 : String
  /-- 0 không; 1 yếu (chỉ 黎莫鄭阮); 2 mạnh (安南 交趾 大越 …). -/
  dinhViet : Nat
  /-- `tu_co` | `thua_ke` | `rong` (nhãn, không lọc). -/
  namNguon : String
  /-- `noi_dung` | `markup` | `ngan` (nhãn, không lọc). -/
  loai : String
  deriving Repr, BEq, Inhabited

def cotTSV : List String :=
  ["ma", "nguon", "tep", "dong", "nam_tu", "nam_den", "kieu_muc", "tang", "van", "sha1", "dinh_viet",
   "nam_nguon", "loai"]

def nnBiet : List String := ["tu_co", "thua_ke", "rong"]
def loaiBiet : List String := ["noi_dung", "markup", "ngan"]

/-- Kiểu năm đã biết (README). -/
def kieuBiet : List String := ["tt", "dntl", "cm", "minhYL", "nienHieu", "bangNam", "khong", "chuaRo"]
/-- Kiểu có năm đơn điệu theo dòng trong một tệp. -/
def kieuCoNamDon : List String := ["tt", "dntl", "cm", "minhYL"]
/-- Kiểu README ghi là không đơn điệu: vi phạm thành cảnh báo, không thành lỗi. README hiện không ghi kiểu nào. -/
def kieuKhongDonDieu : List String := []
def namNhoNhat : Int := -300
def namLonNhat : Int := 1950

def nam? (s : String) : Except String (Option Int) :=
  if s.isEmpty then .ok none
  else match s.toInt? with
    | some n => .ok (some n)
    | none => .error s!"năm không đọc được: '{s}'"

/-- Một dòng TSV (13 cột) thành bản ghi. -/
def phanTichDong (s : String) : Except String BanGhi := do
  let f := s.splitOn "\t"
  unless f.length == 13 do throw s!"{f.length} cột, cần 13"
  let ma :: nguon :: tep :: dongS :: namTuS :: namDenS :: kieu :: tangS :: van :: sha :: dvS ::
    nnS :: loaiS :: [] := f
    | throw "cột"
  let some dong := dongS.toNat? | throw s!"dòng không phải số: '{dongS}'"
  let namTu ← nam? namTuS
  let namDen ← nam? namDenS
  let some tang := Tang.doc? tangS | throw s!"tầng lạ: '{tangS}'"
  let dinhViet ← match dvS with
    | "0" => pure 0
    | "1" => pure 1
    | "2" => pure 2
    | _ => throw s!"dinh_viet lạ: '{dvS}'"
  return { ma, nguon, tep, dong, namTu, namDen, kieuMuc := kieu, tang, van, sha1 := sha, dinhViet,
           namNguon := nnS, loai := loaiS }

/-- Toàn bộ TSV: lỗi tiêu đề và lỗi dòng, cùng các bản ghi đọc được. Dòng trống bỏ qua. -/
def docTSV (text : String) : List String × Array BanGhi := Id.run do
  let mut dong := (text.splitOn "\n").toArray
  if dong.back? == some "" then dong := dong.pop
  let mut loi : Array String := #[]
  let mut ra : Array BanGhi := #[]
  if dong.isEmpty || dong[0]! != "\t".intercalate cotTSV then
    loi := loi.push "banGhiTieuDe: tiêu đề không khớp cột chuẩn"
  for i in [1:dong.size] do
    let s := dong[i]!
    if s.trimAscii.isEmpty then continue
    match phanTichDong s with
    | .ok r => ra := ra.push r
    | .error e => loi := loi.push s!"banGhiDong:{i + 1}: {e}"
  return (loi.toList, ra)

/-- Kiểm từng bản ghi: kiểu, năm (thứ tự và khoảng), dòng, dạng sha1. -/
def kiemTungBanGhi (r : BanGhi) : List String :=
  let kieu := if kieuBiet.contains r.kieuMuc then [] else [s!"banGhiKieu:{r.ma}: '{r.kieuMuc}'"]
  let namOk (y : Int) : Bool := namNhoNhat ≤ y && y ≤ namLonNhat
  let nam : List String := match r.namTu, r.namDen with
    | none, none => []
    | some a, some b =>
      (if a > b then [s!"banGhiNamNguoc:{r.ma}"] else []) ++
      (if namOk a && namOk b then [] else [s!"banGhiNamNgoaiKhoang:{r.ma}"])
    | _, _ => [s!"banGhiNamLech:{r.ma}"]
  let dong := if r.dong ≥ 1 then [] else [s!"banGhiDongKhongHopLe:{r.ma}"]
  let nn := if nnBiet.contains r.namNguon then [] else [s!"banGhiNamNguon:{r.ma}: '{r.namNguon}'"]
  let nnLech := if (r.namNguon == "rong") == r.namTu.isNone then [] else [s!"banGhiNamNguonLech:{r.ma}"]
  let lo := if loaiBiet.contains r.loai then [] else [s!"banGhiLoai:{r.ma}: '{r.loai}'"]
  let sha := if r.sha1.length == 40 && r.sha1.all (fun c => c.isDigit || ('a' ≤ c && c ≤ 'f'))
    then [] else [s!"banGhiSha1:{r.ma}"]
  kieu ++ nam ++ dong ++ sha ++ nn ++ nnLech ++ lo

/-- Mã `ma` không trùng. -/
def kiemTrungMa (rs : Array BanGhi) : List String := Id.run do
  let mut thay : HashMap String Unit := {}
  let mut loi : Array String := #[]
  for r in rs do
    if thay.contains r.ma then loi := loi.push s!"banGhiTrung:{r.ma}"
    else thay := thay.insert r.ma ()
  return loi.toList

/-- Năm đơn điệu không giảm theo dòng trong mỗi tệp, với các kiểu có năm đơn.
Trả (lỗi, cảnh báo). Cảnh báo chỉ cho kiểu README ghi là không đơn điệu. -/
def kiemDonDieu (rs : Array BanGhi) : List String × List String := Id.run do
  let mut cuoi : HashMap String (Int × Nat) := {}
  let mut loi : Array String := #[]
  let mut canh : Array String := #[]
  for r in rs do
    if kieuCoNamDon.contains r.kieuMuc then
      if let some y := r.namTu then
        if let some (y0, d0) := cuoi.get? r.tep then
          if r.dong ≤ d0 then loi := loi.push s!"banGhiThuTu:{r.ma}"
          if y < y0 then
            let msg := s!"banGhiDonDieu:{r.ma}: năm {y} sau năm {y0} (dòng {d0} cùng tệp)"
            if kieuKhongDonDieu.contains r.kieuMuc then canh := canh.push msg
            else loi := loi.push msg
        cuoi := cuoi.insert r.tep (y, r.dong)
  return (loi.toList, canh.toList)

/-- Kiểm thuần, không đọc tệp: tất cả lỗi và cảnh báo của tầng thô. -/
def kiemThuan (rs : Array BanGhi) : List String × List String :=
  let (loiDD, canhDD) := kiemDonDieu rs
  (rs.toList.flatMap kiemTungBanGhi ++ kiemTrungMa rs ++ loiDD, canhDD)

/-- Dòng thứ `i` (từ 1) của một tệp, bằng offset byte `[start, stop)`; dòng cuối không có `\n` cũng là một dòng. -/
def dongByte (data : ByteArray) : Array (Nat × Nat) := Id.run do
  let mut ra : Array (Nat × Nat) := #[]
  let mut s := 0
  for i in [0:data.size] do
    if data.get! i == 10 then
      ra := ra.push (s, i)
      s := i + 1
  if s < data.size then ra := ra.push (s, data.size)
  return ra

/-- Đọc một tệp nguồn dưới dạng byte. `none` nếu không đọc được. -/
def docNguon (duong : String) : IO (Option (ByteArray × Array (Nat × Nat))) := do
  try
    let d ← IO.FS.readBinFile duong
    return some (d, dongByte d)
  catch _ => return none

/-- Kiểm sha1 từng bản ghi với dòng gốc. Mỗi tệp đọc một lần. Trả các bản ghi khớp và danh sách lỗi. -/
def kiemVen (thuMuc : String) (rs : Array BanGhi) : IO (Array BanGhi × List String) := do
  let mut cache : HashMap String (Option (ByteArray × Array (Nat × Nat))) := {}
  let mut ok : Array BanGhi := #[]
  let mut loi : Array String := #[]
  for r in rs do
    let entry? ← match cache.get? r.tep with
      | some e => pure e
      | none => do
        let e ← docNguon (thuMuc ++ r.tep)
        if e.isNone then loi := loi.push s!"banGhiThieuTep:{r.tep}"
        cache := cache.insert r.tep e
        pure e
    match entry? with
    | none => pure ()
    | some (d, dong) =>
      if r.dong == 0 || r.dong > dong.size then
        loi := loi.push s!"banGhiThieuDong:{r.ma}"
      else
        let (s, e) := dong[r.dong - 1]!
        if Hrlwm.Sha1.sha1 (d.extract s e) == r.sha1 then ok := ok.push r
        else loi := loi.push s!"banGhiSaiBam:{r.ma}"
  return (ok, loi.toList)

/-- Sổ cái một tầng. Quy tắc đếm ở đầu file. -/
structure SoTang where
  tang : Tang
  banGhi : Nat
  coNam : Nat
  thamSo : Nat
  dinhViet : Nat
  trungSha1 : Nat
  deriving Repr

def soTang (t : Tang) (rs : Array BanGhi) : SoTang := Id.run do
  let mut thay : HashMap String Unit := {}
  let mut n := 0
  let mut coNam := 0
  let mut dv := 0
  let mut trung := 0
  for r in rs do
    if r.tang == t then
      if thay.contains r.sha1 then trung := trung + 1
      else
        thay := thay.insert r.sha1 ()
        n := n + 1
        if r.namTu.isSome then coNam := coNam + 1
        if r.dinhViet > 0 then dv := dv + 1
  return { tang := t, banGhi := n, coNam, thamSo := 3 * n + 2 * coNam, dinhViet := dv, trungSha1 := trung }

/-- Góc nhìn phụ đã lọc (không thay `SoTang`): chỉ `loai = noi_dung`; +2 tham số chỉ khi `nam_nguon = tu_co`;
dính Đại Việt tách mạnh/yếu. Khử trùng sha1 như `soTang`. -/
structure SoLoc where
  tang : Tang
  banGhi : Nat
  coNamTuCo : Nat
  thamSo : Nat
  dinhVietManh : Nat
  dinhVietYeu : Nat
  deriving Repr

def soTangLoc (t : Tang) (rs : Array BanGhi) : SoLoc := Id.run do
  let mut thay : HashMap String Unit := {}
  let mut n := 0
  let mut coNam := 0
  let mut manh := 0
  let mut yeu := 0
  for r in rs do
    if r.tang == t && r.loai == "noi_dung" && !thay.contains r.sha1 then
      thay := thay.insert r.sha1 ()
      n := n + 1
      if r.namNguon == "tu_co" && r.namTu.isSome then coNam := coNam + 1
      if r.dinhViet == 2 then manh := manh + 1
      else if r.dinhViet == 1 then yeu := yeu + 1
  return { tang := t, banGhi := n, coNamTuCo := coNam, thamSo := 3 * n + 2 * coNam,
           dinhVietManh := manh, dinhVietYeu := yeu }

/-- Kết quả đầy đủ của tầng thô: đọc TSV, kiểm thuần, kiểm sha1 với nguồn, và sổ cái. -/
structure KetQuaTho where
  soDoc : Nat
  loi : List String
  canhBao : List String
  daKiem : Array BanGhi
  loiViet : SoTang
  khuVuc : SoTang

/-- Chạy toàn bộ tầng thô. Ném lỗi IO nếu không đọc được TSV. `thuMuc` kết thúc bằng `/`. -/
def chayTangTho (tsv thuMuc : String) : IO KetQuaTho := do
  let text ← IO.FS.readFile tsv
  let (loiDoc, rs) := docTSV text
  let (loiThuan, canh) := kiemThuan rs
  let (ok, loiVen) ← kiemVen thuMuc rs
  return { soDoc := rs.size, loi := loiDoc ++ loiThuan ++ loiVen, canhBao := canh,
           daKiem := ok, loiViet := soTang .loiViet ok, khuVuc := soTang .khuVuc ok }

-- Kiểm ví dụ (chạy khi build).
def mauDong : String :=
  "nguon:a.txt:3\tnguon\tnguon/a.txt\t3\t1510\t1510\ttt\tloiViet\t安南\ta9993e364706816aba3e25717850c26c9cd0d89d\t1\ttu_co\tnoi_dung"

example : (phanTichDong mauDong).toOption.map (·.namTu) = some (some 1510) := by native_decide
example : (phanTichDong mauDong).toOption.map (·.dinhViet) = some 1 := by native_decide
example : (phanTichDong mauDong).toOption.map (·.namNguon) = some "tu_co" := by native_decide
example : (kiemTungBanGhi (phanTichDong (mauDong.replace "\tnoi_dung" "\tkhac")).toOption.get!).isEmpty = false := by native_decide
example : (phanTichDong mauDong).toOption.map (·.tang) = some .loiViet := by native_decide
example : (phanTichDong mauDong).toOption.map (·.dong) = some 3 := by native_decide
example : (phanTichDong (mauDong.replace "loiViet" "lạ")).toOption.isNone = true := by native_decide
example : (phanTichDong "a\tb").toOption.isNone = true := by native_decide
example : (phanTichDong (mauDong.replace "\t1510\t1510\t" "\tx\t1510\t")).toOption.isNone = true := by native_decide
example : (docTSV ("ma\tlạ\n" ++ mauDong)).1.length = 1 := by native_decide
def mauBanGhi : BanGhi := (phanTichDong mauDong).toOption.get!
example : (kiemTungBanGhi { mauBanGhi with namTu := some 1600, namDen := some 1500 }).isEmpty = false := by native_decide
example : (kiemTungBanGhi mauBanGhi).isEmpty = true := by native_decide
example : (kiemTrungMa #[mauBanGhi, mauBanGhi]).length = 1 := by native_decide
example : (kiemDonDieu #[
    { (phanTichDong mauDong).toOption.get! with namTu := some 1600, namDen := some 1600, tep := "t", dong := 1 },
    { (phanTichDong mauDong).toOption.get! with namTu := some 1500, namDen := some 1500, tep := "t", dong := 2 }]).1.length = 1 := by native_decide
example : (kiemDonDieu #[
    { (phanTichDong mauDong).toOption.get! with namTu := some 1500, namDen := some 1500, tep := "t", dong := 1 },
    { (phanTichDong mauDong).toOption.get! with namTu := some 1600, namDen := some 1600, tep := "t", dong := 2 }]).1.length = 0 := by native_decide
example : dongByte "a\n\nb".toUTF8 = #[(0, 1), (2, 2), (3, 4)] := by native_decide
example : dongByte "a\n".toUTF8 = #[(0, 1)] := by native_decide

end Hrlwm.TangTho
