import DaiViet.Evidence
import Hrlwm.RawLayer
/-!
# Tầng lời chép (Claim)

Ba tầng, xem `Hrlwm.TangTho` (thô), `DaiViet.Evidence` (sử và mốc cũ), và
tài liệu phương pháp của sách (repo sách):

* tầng thô: bản ghi có sha1 trong `packs/dai-viet-1516-1631/records/records.tsv`;
* tầng lời chép (file này): `LoiChep`, một câu của một nguồn, trỏ về một bản ghi thô;
* tầng tinh: `MocLC`, mốc xác lập hoặc giả thuyết, trỏ về lời chép.

`MenhDeCK` là mệnh đề công khai, điều sử có thể chép. Mỗi mệnh đề có người và năm.
`DiBan` là các lời chép cùng khoa mệnh đề (cùng loại, cùng người) mà nói khác nhau.
Dị bản được tính từ danh sách lời chép, không khai tay. Không gộp dị bản.

Quy tắc dị bản: mốc xác lập có dị bản phải chỉ đích danh một lời chép có lý do, hoặc
đổi thành giả thuyết. Không được làm phẳng.

Kiểm lúc chạy (`luatLoiChepTho`, cần tầng thô đã đọc và kiểm sha1): bản ghi có thật,
nguồn khớp, trích có trong văn bản bản ghi (so chữ Hán, bỏ dấu câu và khoảng trắng),
năm khớp. Bản ghi kiểu `nienHieu` hoặc `chuaRo` không tin được năm (năm lan theo niên hiệu,
xem `packs/dai-viet-1516-1631/records/README.md`): lời chép phải khai `namSua` kèm chữ đối chiếu có trong văn.

Phe `nguyen` là triều Nguyên (Mông Cổ), không phải họ Nguyễn. Phe Nguyễn trong `DaiViet.Evidence`
là `Phe.nguyen`.
-/
namespace DaiViet
open Hrlwm

open Hrlwm.TangTho

inductive Phia where
  | viet | minh | nguyen | luuVong | khac
  deriving Repr, DecidableEq

/-- Hai cách gọi nguồn gốc dòng dõi Trần Cảo. -/
inductive DongDoi where
  | taiTongHuyen
  | tranThiHau
  deriving Repr, DecidableEq

inductive DanhGia where
  | nhuNhuoc
  | trungHieu
  /-- Bị kỵ vì công cao (DNTL 1600: 以功高見忌於鄭). -/
  | biKy
  deriving Repr, DecidableEq

/-- Hành động quân sự (đánh, chỉ huy), gom theo `packs/dai-viet-1516-1631/chronicles/README.md`. -/
inductive DanhCach where
  | xuatQuan | thamChien | chiHuy | danhDep | tienDanh | tanCong | xamLan | tienQuan | giaoQuyen
  deriving Repr, DecidableEq

/-- Di chuyển: về, trốn, vào triều, bỏ thành, dời doanh, hội quân. -/
inductive DiCach where
  | troVe | tron | nhapTrieu | roiDoThanh | trieu | hoiQuan | doiDinh | chuyenDinh | botThanh
  deriving Repr, DecidableEq

/-- Bắt và giết. -/
inductive BatCach where
  | sat | biBat | truyBat
  deriving Repr, DecidableEq

/-- Lập, tôn, mời, cử: tìm thấy người để lập, hành điện, mời vào doanh, trấn thủ, gửi thư. -/
inductive LapCach where
  | timThay | hanhDien | moiVaoDoanh | khuyen | tranThu | guiThu
  deriving Repr, DecidableEq

/-- Xây: đắp lũy, đắp đình. -/
inductive XayCach where
  | xayLuy
  deriving Repr, DecidableEq

/-- Mệnh đề công khai: điều một sử thần có thể chép. Mỗi mệnh đề có người và năm. -/
inductive MenhDeCK where
  | lenNgoi (ai : Person) (nam : Nat)
  | mat (ai : Person) (nam : Nat)
  | hang (ai : Person) (nam : Nat)
  | phong (ai : Person) (tuoc : String) (nam : Nat)
  | tran (ai : Person) (nam : Nat) (ketQua : String)
  | theoQuan (ai : Person) (nam : Nat)
  | xungDong (ai : Person) (dong : DongDoi) (nam : Nat)
  | danhGia (ai : Person) (loai : DanhGia) (nam : Nat)
  | gayLoan (ai : Person) (nam : Nat)
  /-- Năm sinh (DNTL chép ngày sinh của Nguyễn Hoàng). -/
  | sinh (ai : Person) (nam : Nat)
  | danhQuan (ai : Person) (cach : DanhCach) (nam : Nat)
  | diChuyen (ai : Person) (cach : DiCach) (nam : Nat)
  | batGiet (ai : Person) (cach : BatCach) (nam : Nat)
  | lap (ai : Person) (cach : LapCach) (nam : Nat)
  | xay (ai : Person) (cach : XayCach) (nam : Nat)
  /-- Chưa có lời chép nào dùng; giữ để mở rộng. -/
  | doiTen (ai : Person) (nam : Nat)
  deriving Repr, DecidableEq

namespace MenhDeCK

def ai : MenhDeCK → Person
  | lenNgoi a _ | mat a _ | hang a _ | phong a _ _ | tran a _ _ | theoQuan a _
  | xungDong a _ _ | danhGia a _ _ | gayLoan a _ | doiTen a _ | sinh a _
  | danhQuan a _ _ | diChuyen a _ _ | batGiet a _ _ | lap a _ _ | xay a _ _ => a

def nam : MenhDeCK → Nat
  | lenNgoi _ n | mat _ n | hang _ n | phong _ _ n | tran _ n _ | theoQuan _ n
  | xungDong _ _ n | danhGia _ _ n | gayLoan _ n | doiTen _ n | sinh _ n
  | danhQuan _ _ n | diChuyen _ _ n | batGiet _ _ n | lap _ _ n | xay _ _ n => n

/-- Khoa dị bản: cùng loại mệnh đề, cùng người. `phong` thêm tước, `tran` thêm kết quả.
Năm không nằm trong khoa của các loại có năm (sinh, lenNgoi, mat, hang, phong, gayLoan), để hai cách nói khác nhau
về cùng việc thành dị bản. Các nhóm hành động (đánh, di chuyển, bắt, lập, xây) có thêm năm và cách vào khoa:
cùng người làm hai chiến dịch khác năm không thành dị bản. -/
def khoa : MenhDeCK → String
  | lenNgoi a _ => s!"lenNgoi:{a.ten}"
  | mat a _ => s!"mat:{a.ten}"
  | hang a _ => s!"hang:{a.ten}"
  | phong a t _ => s!"phong:{a.ten}:{t}"
  | tran a _ k => s!"tran:{a.ten}:{k}"
  | theoQuan a _ => s!"theoQuan:{a.ten}"
  | xungDong a _ _ => s!"xungDong:{a.ten}"
  | danhGia a _ _ => s!"danhGia:{a.ten}"
  | gayLoan a _ => s!"gayLoan:{a.ten}"
  | sinh a _ => s!"sinh:{a.ten}"
  | danhQuan a c n => s!"danhQuan:{a.ten}:{reprStr c}:{n}"
  | diChuyen a c n => s!"diChuyen:{a.ten}:{reprStr c}:{n}"
  | batGiet a c n => s!"batGiet:{a.ten}:{reprStr c}:{n}"
  | lap a c n => s!"lap:{a.ten}:{reprStr c}:{n}"
  | xay a c n => s!"xay:{a.ten}:{reprStr c}:{n}"
  | doiTen a _ => s!"doiTen:{a.ten}"

end MenhDeCK

/-! ## Chữ Hán trong trích -/

/-- Chữ Hán (CJK ideograph, kể cả Ext A/B và Khối Tương thích). -/
def laHanTu (c : Char) : Bool :=
  (0x3400 ≤ c.toNat && c.toNat ≤ 0x4DBF) || (0x4E00 ≤ c.toNat && c.toNat ≤ 0x9FFF) ||
  (0xF900 ≤ c.toNat && c.toNat ≤ 0xFAFF) || (0x20000 ≤ c.toNat && c.toNat ≤ 0x2FA1F)

/-- Chỉ giữ chữ Hán: bỏ dấu câu, khoảng trắng, mã đánh dấu của nguồn. -/
def chuHan (s : String) : String := String.ofList (s.toList.filter laHanTu)

def soChuHan (s : String) : Nat := (chuHan s).length

/-- Trích có nằm trọn trong văn bản (theo chữ Hán). -/
def chuaHan (van trich : String) : Bool := ((chuHan van).splitOn (chuHan trich)).length > 1

example : chuHan "益稷，上皇次子。" = "益稷上皇次子" := by native_decide
example : soChuHan "假稱陳太宗玄孫，光淑皇后外戚" = 13 := by native_decide
example : chuaHan "上位彰憲侯鍵及僚屬黎崱{{annotate|土力切}}等挈家降元" "上位彰憲侯鍵及僚属黎崱" = false := by native_decide
example : chuaHan "上位彰憲侯鍵及僚属黎崱{{annotate|土力切}}等挈家降元" "上位彰憲侯鍵及僚属黎崱" = true := by native_decide
example : chuaHan "封弟益稷爲昭國王" "封弟益稷為昭國王" = false := by native_decide

/-! ## Lời chép -/

/-- Năm sửa tay: dùng khi bản ghi kiểu `nienHieu`/`chuaRo` không tin được năm. `cum` là chữ niên đại
phải có trong văn bản bản ghi (rỗng nếu không có, khi đó `lyDo` giải thích). -/
structure NamSua where
  nam : Nat
  cum : String
  lyDo : String
  deriving Repr

/-- Một lời chép: một câu của một nguồn. `namTu`–`namDen` là khoảng năm nó nói tới. -/
structure LoiChep where
  ma : String
  /-- Cột `nguon` của bản ghi thô. -/
  nguon : String
  /-- Mã bản ghi thô (cột `ma`). -/
  banGhi : String
  /-- Đoạn nguyên văn; so sánh theo chữ Hán. Phải dài ≥ 6 chữ Hán. -/
  trich : String
  menhDe : MenhDeCK
  namTu : Nat
  namDen : Nat
  phia : Phia
  namSua : Option NamSua := none
  deriving Repr

def lc (ma nguon banGhi trich : String) (m : MenhDeCK) (tu den : Nat) (p : Phia)
    (ns : Option NamSua := none) : LoiChep :=
  { ma, nguon, banGhi, trich, menhDe := m, namTu := tu, namDen := den, phia := p, namSua := ns }

/-! ## Dữ liệu lời chép -/

open Person in
def loiChep : List LoiChep := [
  -- Trần Ích Tắc: phong Chiêu Quốc vương 1267 (hai nguồn, cùng nói)
  lc "lc.itt.chieu.tt" "toan-thu" "toan-thu:本紀卷之五.txt:428" "封弟益稷為昭國王"
    (.phong tranIchTac "Chiêu Quốc vương" 1267) 1267 1267 .viet,
  lc "lc.itt.chieu.cm" "cuong-muc" "cuong-muc:正編_卷之七.txt:118" "封弟益稷爲昭國王"
    (.phong tranIchTac "Chiêu Quốc vương" 1267) 1267 1267 .viet,
  -- hàng Nguyên 1285 (hai nguồn, cùng nói; không phải dị bản)
  lc "lc.itt.hang.tt" "toan-thu" "toan-thu:本紀卷之五.txt:640" "昭國王益稷及范巨地黎演鄭隆等皆挈家降元"
    (.hang tranIchTac 1285) 1285 1285 .viet,
  lc "lc.itt.hang.cm" "cuong-muc" "cuong-muc:正編_卷之七.txt:422" "陳益稷降于元"
    (.hang tranIchTac 1285) 1285 1285 .viet,
  -- phong An Nam quốc vương: Cương mục 1285, Toàn thư và An Nam chí lược 1286 (dị bản)
  lc "lc.itt.annam.1285.cm" "cuong-muc" "cuong-muc:正編_卷之七.txt:426" "元封安南國王以羈之"
    (.phong tranIchTac "An Nam quốc vương" 1285) 1285 1285 .viet,
  lc "lc.itt.annam.1286.tt" "toan-thu" "toan-thu:本紀卷之五.txt:666" "立為安南國王"
    (.phong tranIchTac "An Nam quốc vương" 1286) 1286 1286 .viet,
  lc "lc.itt.annam.1286.dnchl" "kanripo" "kanripo:KR2i0020.txt:1079" "封陳益稷為安南國王"
    (.phong tranIchTac "An Nam quốc vương" 1286) 1286 1286 .luuVong
    (some { nam := 1286, cum := "", lyDo := "dòng 1078 ngay trên: 至元丙戌春三月制 (1286); tầng thô ghi 724 do niên hiệu lan" }),
  -- theo quân Nguyên về nước 1287
  lc "lc.itt.theoQuan.1287" "kanripo" "kanripo:KR2i0020.txt:3141" "丁亥歳支給月俸冬隨師還國"
    (.theoQuan tranIchTac 1287) 1287 1287 .luuVong
    (some { nam := 1287, cum := "丁亥歳", lyDo := "can chi 丁亥 trong chính dòng = 1287; tầng thô ghi 971" }),
  -- đánh giá: Cương mục (nhu nhược) và An Nam chí lược (trung hiếu) là hai dị bản
  lc "lc.itt.nhuNhuoc.1289" "cuong-muc" "cuong-muc:正編_卷之八.txt:121"
    "惟益稷以近親不忍改姓但命之曰阿陳謂其柔懦似婦人也"
    (.danhGia tranIchTac .nhuNhuoc 1289) 1289 1289 .viet,
  lc "lc.itt.trungHieu.1286" "kanripo" "kanripo:KR2i0020.txt:3138" "至元丙戌春二月帝憫其忠孝"
    (.danhGia tranIchTac .trungHieu 1286) 1286 1286 .luuVong
    (some { nam := 1286, cum := "至元丙戌春二月", lyDo := "chiếu phong vương, cùng khối 3138–3140; tầng thô ghi 971" }),
  -- mất 1329 (An Nam chí lược; chỉ nguồn này)
  lc "lc.itt.mat.1329" "kanripo" "kanripo:KR2i0020.txt:3159" "明年四月薨壽七十六葬於漢陽賀家山"
    (.mat tranIchTac 1329) 1329 1329 .luuVong
    (some { nam := 1329, cum := "明年四月薨", lyDo := "天曆戊辰 (1328) ở dòng 3158, 明年 = 1329; tầng thô ghi 971" }),
  -- Lê Tắc (黎崱) hàng 1285
  lc "lc.leTac.hang.tt" "toan-thu" "toan-thu:本紀卷之五.txt:632" "上位彰憲侯鍵及僚属黎崱"
    (.hang leTac 1285) 1285 1285 .viet,
  lc "lc.leTac.hang.cm" "cuong-muc" "cuong-muc:正編_卷之七.txt:406" "鍵與其屬黎崱挈家迎降"
    (.hang leTac 1285) 1285 1285 .viet,
  -- Mạc Đăng Dung: mất 1541 (Toàn thư, Cương mục) so với 1543 (Minh sử An Nam truyện)
  lc "lc.mac.mat.1541.tt" "toan-thu" "toan-thu:本紀卷之十六.txt:86" "八月二十二日莫登庸卒"
    (.mat macDangDung 1541) 1541 1541 .viet,
  lc "lc.mac.mat.1541.cm" "cuong-muc" "cuong-muc:正編_卷之二十七.txt:287" "秋八月登庸卒"
    (.mat macDangDung 1541) 1541 1541 .viet,
  lc "lc.mac.mat.1543.minh" "minh-su-an-nam" "minh-su-an-nam:_goc.txt:122" "二十二年登庸卒"
    (.mat macDangDung 1543) 1543 1543 .minh
    (some { nam := 1543, cum := "二十二年", lyDo := "dòng 122 mở bằng 二十二年 (嘉靖二十二年 = 1543); tầng thô ghi 1543 do niên hiệu lan" }),
  -- Mạc Đăng Dung: đầu hàng 1540 (Việt, Minh An Nam truyện) so với nạp khoản 1541 (Minh thực lục)
  lc "lc.mac.hang.1540.tt" "toan-thu" "toan-thu:本紀卷之十六.txt:74" "冬十一月莫登庸與其姪文明"
    (.hang macDangDung 1540) 1540 1540 .viet,
  lc "lc.mac.hang.1540.minh" "minh-su-an-nam" "minh-su-an-nam:_goc.txt:120" "十一月率從子文明及部目四十二人入鎮南關"
    (.hang macDangDung 1540) 1540 1540 .minh
    (some { nam := 1540, cum := "十九年", lyDo := "dòng 120 mở bằng 十九年 (嘉靖十九年 = 1540); tầng thô ghi 1537" }),
  lc "lc.mac.hang.1541.minh" "minh-su-ban-ky-17" "minh-su-ban-ky-17:_goc.txt:15"
    "夏四月己未莫登庸納欵改安南國為安南都統使司"
    (.hang macDangDung 1541) 1541 1541 .minh,
  -- Minh sử (Thế Tông thực lục, Bản kỷ 17): chuỗi 1537–1541
  lc "lc.mac.gayLoan.1537" "minh-su-ban-ky-17" "minh-su-ban-ky-17:_goc.txt:4" "安南黎寧遣使告莫登庸之難"
    (.gayLoan macDangDung 1537) 1537 1537 .minh,
  lc "lc.mac.tran.1538" "minh-su-ban-ky-17" "minh-su-ban-ky-17:_goc.txt:7" "戊午罷安南師"
    (.tran macDangDung 1538 "罷兵") 1538 1538 .minh,
  lc "lc.mac.tran.1539" "minh-su-ban-ky-17" "minh-su-ban-ky-17:_goc.txt:10" "復命仇鸞毛伯溫征安南"
    (.tran macDangDung 1539 "復征") 1539 1539 .minh,
  -- Trần Cảo (1516): xưng dòng Trần, Việt sử gọi là giả xưng; Minh sử gọi là "Trần thị hậu"
  lc "lc.cao.dong.tt" "toan-thu" "toan-thu:本紀卷之十五.txt:220" "假稱陳太宗玄孫光淑皇后外戚"
    (.xungDong tranCao .taiTongHuyen 1516) 1516 1516 .viet,
  lc "lc.cao.dong.cm" "cuong-muc" "cuong-muc:正編_卷之二十六.txt:215" "假稱陳太宗玄孫光淑皇后外戚"
    (.xungDong tranCao .taiTongHuyen 1516) 1516 1516 .viet,
  lc "lc.cao.dong.minh" "minh-su-an-nam" "minh-su-an-nam:_goc.txt:108" "詭言前王陳氏後"
    (.xungDong tranCao .tranThiHau 1516) 1516 1516 .minh
    (some { nam := 1516, cum := "十一年", lyDo := "dòng 108 mở bằng 十一年 (正德十一年 = 1516); tầng thô ghi 1506 do niên hiệu lan từ dòng 106" }),
  -- ---- Vòng 9: nạp de-xuat-v9.tsv (EVAL-08 việc 2). Bốn dòng có chủ thể chung (vuaLe, nguoiKhac,
  -- thuongDe) không nạp, ghi ở mục mở. ----
  -- Nguyễn Hoàng sinh 1525: DNTL q.1 (dòng 9), chỉ có 乙酉年 trong niên hiệu nên dùng năm sửa tay
  lc "lc.hoang.sinh.1525.dntl" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:9" "姓阮氏，諱潢，清華河中府宋山縣嘉苗外庄人，聖誕乙酉年{{注|黎統元四年，明嘉靖四年}}秋八月丙寅，肇祖靖皇帝第二子也"
    (.sinh nguyenHoang 1525) 1525 1525 .viet
    (some { nam := 1525, cum := "乙酉年", lyDo := "dòng 9 ghi 聖誕乙酉年 (黎統元四年 = 明嘉靖四年 = 1525); tầng thô ghi 1525 do niên hiệu lan" }),
  -- lc.v9.001: TT15, mục 丙子 (1516). Dòng dài; trích chỉ lấy phần có tên.
  lc "lc.v9.001" "toan-thu" "toan-thu:本紀卷之十五.txt:220" "初六日，水棠養眞庄純美殿監陳暠作亂"
    (.gayLoan tranCao 1516) 1516 1516 .viet,
  -- lc.v9.002: TT15 dòng 328.
  lc "lc.v9.002" "toan-thu" "toan-thu:本紀卷之十五.txt:328" "九月二十一日，莫登庸殺御史臺都御史杜岳"
    (.batGiet macDangDung BatCach.sat 1518) 1518 1518 .viet,
  -- lc.v9.003: TT15 dòng 303. Năm lấy từ bản ghi.
  lc "lc.v9.003" "toan-thu" "toan-thu:本紀卷之十五.txt:303" "加封莫登庸爲武川侯"
    (.phong macDangDung "武川侯" 1518) 1518 1518 .viet,
  -- lc.v9.004: TT15 dòng 325.
  lc "lc.v9.004" "toan-thu" "toan-thu:本紀卷之十五.txt:325" "召莫登庸于海陽"
    (.diChuyen macDangDung DiCach.trieu 1518) 1518 1518 .viet,
  -- lc.v9.005: TT15 dòng 330.
  lc "lc.v9.005" "toan-thu" "toan-thu:本紀卷之十五.txt:330" "命莫登庸提統水歩諸營事"
    (.danhQuan macDangDung DanhCach.giaoQuyen 1518) 1518 1518 .viet,
  -- lc.v9.006: TT15 dòng 362.
  lc "lc.v9.006" "toan-thu" "toan-thu:本紀卷之十五.txt:362" "封莫登庸爲明郡公"
    (.phong macDangDung "明郡公" 1519) 1519 1519 .viet,
  -- lc.v9.007: TT15 dòng 369.
  lc "lc.v9.007" "toan-thu" "toan-thu:本紀卷之十五.txt:369" "命莫登庸節制各處水歩諸營"
    (.danhQuan macDangDung DanhCach.giaoQuyen 1520) 1520 1520 .viet,
  -- lc.v9.008: TT15 dòng 394.
  lc "lc.v9.008" "toan-thu" "toan-thu:本紀卷之十五.txt:394" "封莫登庸爲仁國公"
    (.phong macDangDung "仁國公" 1521) 1521 1521 .viet,
  -- lc.v9.009: TT15 dòng 403.
  lc "lc.v9.009" "toan-thu" "toan-thu:本紀卷之十五.txt:403" "帝幸莫登庸邸，加封太傅"
    (.phong macDangDung "太傅" 1521) 1521 1521 .viet,
  -- lc.v9.011: TT15 dòng 416.
  lc "lc.v9.011" "toan-thu" "toan-thu:本紀卷之十五.txt:416" "莫登庸親率諸將討之不克"
    (.danhQuan macDangDung DanhCach.danhDep 1522) 1522 1522 .viet,
  -- lc.v9.012: TT15 mục 丁亥 (1527).
  lc "lc.v9.012" "toan-thu" "toan-thu:本紀卷之十五.txt:537" "六月，莫登庸自古齋入京，逼帝禪位"
    (.lenNgoi macDangDung 1527) 1527 1527 .viet,
  -- lc.v9.013: CM ghi người bị ép là 椿; TT15 ghi 帝. Không lệch năm.
  lc "lc.v9.013" "cuong-muc" "cuong-muc:正編_卷之二十七.txt:129" "登庸自古齋入京，逼椿禪位"
    (.lenNgoi macDangDung 1527) 1527 1527 .viet,
  -- lc.v9.014: TT16 dòng 18, mục 1533 (元和). Cùng việc: CM 27 dòng 219 (xem bên dưới).
  lc "lc.v9.014" "toan-thu" "toan-thu:本紀卷之十六.txt:18" "尊大將軍阮淦爲尙父太師興國公"
    (.phong nguyenKim "太師興國公" 1533) 1533 1533 .viet,
  -- lc.v9.015: CM dòng 219; năm lấy từ bản ghi CM.
  lc "lc.v9.015" "cuong-muc" "cuong-muc:正編_卷之二十七.txt:219" "晉我肇祖靖皇帝爲尙父、太師、興國公"
    (.phong nguyenKim "太師興國公" 1533) 1533 1533 .viet,
  -- lc.v9.016: TT16 dòng 63.
  lc "lc.v9.016" "toan-thu" "toan-thu:本紀卷之十六.txt:63" "帝封大將軍鄭檢爲翼郡公"
    (.phong trinhKiem "翼郡公" 1539) 1539 1539 .viet,
  -- lc.v9.017: TT16 dòng 77. Chữ 與國 là chữ viết khác của 興國 (ghi nguyên văn).
  lc "lc.v9.017" "toan-thu" "toan-thu:本紀卷之十六.txt:77" "太師與國公阮淦督兵攻乂安"
    (.danhQuan nguyenKim DanhCach.chiHuy 1540) 1540 1540 .viet,
  -- lc.v9.018: TT16 dòng 84: Nguyễn Kim sai giết 西安侯 黎丕承 (người bị giết không thuộc enum).
  lc "lc.v9.018" "toan-thu" "toan-thu:本紀卷之十六.txt:84" "太師阮淦使人扼殺之"
    (.batGiet nguyenKim BatCach.sat 1541) 1541 1541 .viet,
  -- lc.v9.019: TT16 dòng 93.
  lc "lc.v9.019" "toan-thu" "toan-thu:本紀卷之十六.txt:93" "命太師興國公阮淦，統督諸營將士先發"
    (.danhQuan nguyenKim DanhCach.chiHuy 1542) 1542 1542 .viet,
  -- lc.v9.020: TT16 dòng 112.
  lc "lc.v9.020" "toan-thu" "toan-thu:本紀卷之十六.txt:112" "帝命翼郡公鄭檢討誅之"
    (.danhQuan trinhKiem DanhCach.danhDep 1543) 1543 1543 .viet,
  -- lc.v9.021: TT16 dòng 110. Tên 缺名.
  lc "lc.v9.021" "toan-thu" "toan-thu:本紀卷之十六.txt:110" "莫將忠厚侯缺名率子弟詣軍前"
    (.hang trungHauHau 1543) 1543 1543 .viet,
  -- lc.v9.022: CM dòng 313. Dị bản tên: TT16 缺名, CM 楊執一.
  lc "lc.v9.022" "cuong-muc" "cuong-muc:正編_卷之二十七.txt:313" "莫總鎭宦者忠厚侯楊執一率其子弟詣軍前"
    (.hang trungHauHau 1543) 1543 1543 .viet,
  -- lc.v9.023: DNTL 卷01 dòng 29. Người hạ độc là 名忠 (khuyết họ); khác TT16 (忠厚侯缺名) và CM (楊執一).
  lc "lc.v9.023" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:29" "乙巳夏五月辛巳，莫降將名忠"
    (.mat nguyenKim 1545) 1545 1545 .viet
    (some { nam := 1545, cum := "乙巳", lyDo := "dòng 29 không có đầu mục năm; can chi 乙巳 trong chính dòng = 1545; bản ghi tầng thô ghi 1525 do niên hiệu lan" }),
  -- lc.v9.024: TT16 dòng 124 (mục 乙巳, 1545). Người mời Nguyễn Kim là 忠厚侯 (TT16) hay 楊執一 (CM).
  lc "lc.v9.024" "toan-thu" "toan-thu:本紀卷之十六.txt:124" "五月二十日，莫降將忠厚侯陰懐貳心"
    (.lap trungHauHau LapCach.moiVaoDoanh 1545) 1545 1545 .viet,
  -- lc.v9.025: TT16 dòng 126.
  lc "lc.v9.025" "toan-thu" "toan-thu:本紀卷之十六.txt:126" "八月，帝封翼郡公鄭檢爲都將"
    (.phong trinhKiem "都將" 1545) 1545 1545 .viet,
  -- lc.v9.026: TT16 dòng 124.
  lc "lc.v9.026" "toan-thu" "toan-thu:本紀卷之十六.txt:124" "忠厚侯是夜遁去，復歸于莫"
    (.diChuyen trungHauHau DiCach.troVe 1545) 1545 1545 .viet,
  -- lc.v9.027: TT16 dòng 124.
  lc "lc.v9.027" "toan-thu" "toan-thu:本紀卷之十六.txt:124" "淦信食之中毒，及回，心悶而薨"
    (.mat nguyenKim 1545) 1545 1545 .viet,
  -- lc.v9.028: CM dòng 329. Người mời là 楊執一 (khác TT16).
  lc "lc.v9.028" "cuong-muc" "cuong-muc:正編_卷之二十七.txt:329" "莫降將楊執一奉邀我肇祖靖皇帝幸其營"
    (.mat nguyenKim 1545) 1545 1545 .viet,
  -- lc.v9.029: TT16 dòng 131. 'Vua' là Lê Trang Tông (chưa có trong enum Person).
  lc "lc.v9.029" "toan-thu" "toan-thu:本紀卷之十六.txt:131" "帝立行殿于萬賴册"
    (.lap leTrangTong LapCach.hanhDien 1546) 1546 1546 .viet,
  -- lc.v9.030: TT16 dòng 147.
  lc "lc.v9.030" "toan-thu" "toan-thu:本紀卷之十六.txt:147" "春，正月二十九日，帝崩"
    (.mat leTrangTong 1548) 1548 1548 .viet,
  -- lc.v9.031: TT16 dòng 177.
  lc "lc.v9.031" "toan-thu" "toan-thu:本紀卷之十六.txt:177" "太師諒國公鄭檢使莫降將黎伯驪"
    (.danhQuan trinhKiem DanhCach.xuatQuan 1551) 1551 1551 .viet,
  -- lc.v9.032: TT16 dòng 182.
  lc "lc.v9.032" "toan-thu" "toan-thu:本紀卷之十六.txt:182" "太師鄭檢領兵略定西南"
    (.danhQuan trinhKiem DanhCach.xuatQuan 1552) 1552 1552 .viet,
  -- lc.v9.033: TT16 dòng 194.
  lc "lc.v9.033" "toan-thu" "toan-thu:本紀卷之十六.txt:194" "太師諒國公鄭檢移行營于汴上"
    (.danhQuan trinhKiem DanhCach.xuatQuan 1554) 1554 1554 .viet,
  -- lc.v9.034: TT16 dòng 203.
  lc "lc.v9.034" "toan-thu" "toan-thu:本紀卷之十六.txt:203" "八月，莫使謙王莫敬典將兵入寇淸華"
    (.danhQuan macKinhDien DanhCach.tienQuan 1555) 1555 1555 .viet,
  -- lc.v9.035: TT16 dòng 208.
  lc "lc.v9.035" "toan-thu" "toan-thu:本紀卷之十六.txt:208" "乃使人訪求黎氏子孫立之"
    (.lenNgoi leAnhTong 1556) 1556 1556 .viet,
  -- lc.v9.036: TT16 dòng 208. 黎維邦 là Lê Duy Bang (Lê Anh Tông) theo mốc anhTongLen; dòng này chép việc tì
  lc "lc.v9.036" "toan-thu" "toan-thu:本紀卷之十六.txt:208" "尋得藍國公黎除之玄孫黎維邦於東山布衛郷"
    (.lap leAnhTong LapCach.timThay 1556) 1556 1556 .viet,
  -- lc.v9.037: TT16 dòng 231.
  lc "lc.v9.037" "toan-thu" "toan-thu:本紀卷之十六.txt:231" "太師鄭檢大率水歩諸軍五萬"
    (.danhQuan trinhKiem DanhCach.xuatQuan 1557) 1557 1557 .viet,
  -- lc.v9.038: TT16 dòng 223.
  lc "lc.v9.038" "toan-thu" "toan-thu:本紀卷之十六.txt:223" "莫使敬典率兵侵淸華"
    (.danhQuan macKinhDien DanhCach.xamLan 1557) 1557 1557 .viet,
  -- lc.v9.039: DNTL 卷01 dòng 33 (戊午元年 = 1558). Tháng 10; TT16 dòng 247 ghi tháng 11, cùng năm.
  lc "lc.v9.039" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:33" "冬十月，上初鎮順化，時年三十四"
    (.lap nguyenHoang LapCach.tranThu 1558) 1558 1558 .viet,
  -- lc.v9.040: TT16 dòng 245 (mục 1557 theo bản ghi, xem cột năm).
  lc "lc.v9.040" "toan-thu" "toan-thu:本紀卷之十六.txt:245" "太師鄭檢親督大兵"
    (.danhQuan trinhKiem DanhCach.xuatQuan 1558) 1558 1558 .viet,
  -- lc.v9.041: CM 28 dòng 101 (sau 順平元年 = 1549). Đây là hồi cố về công trạng trước khi 'vào trấn' 1558; k
  lc "lc.v9.041" "cuong-muc" "cuong-muc:正編_卷之二十八.txt:101" "我太祖嘉裕皇帝領兵征討，多立戰功，進封端郡公"
    (.phong nguyenHoang "端郡公" 1558) 1549 1558 .viet,
  -- lc.v9.042: TT16 dòng 247 (十一月, 戊午 1558). Dị bản tên: 阮演 (TT16); DNTL 卷01 dòng 9 ghi 諱潢; TT17 dòng 355
  lc "lc.v9.042" "toan-thu" "toan-thu:本紀卷之十六.txt:247" "次子端郡公阮演，使將兵鎭守順化處"
    (.lap nguyenHoang LapCach.tranThu 1558) 1558 1558 .viet,
  -- lc.v9.043: TT16 dòng 370.
  lc "lc.v9.043" "toan-thu" "toan-thu:本紀卷之十六.txt:370" "九月順化鎭守端郡公阮潢入朝"
    (.diChuyen nguyenHoang DiCach.nhapTrieu 1569) 1569 1569 .viet,
  -- lc.v9.044: TT16 dòng 381.
  lc "lc.v9.044" "toan-thu" "toan-thu:本紀卷之十六.txt:381" "上相上表奏帝令阮潢行下順化"
    (.lap nguyenHoang LapCach.tranThu 1570) 1570 1570 .viet,
  -- lc.v9.045: DNTL 卷01 (庚午十三年, 1570).
  lc "lc.v9.045" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:57" "上自西都移營於茶鉢"
    (.diChuyen nguyenHoang DiCach.doiDinh 1570) 1570 1570 .viet,
  -- lc.v9.047: TT16 dòng 385. Cùng dòng ghi 詔長子俊德侯鄭檜代領其權 (người kế theo TT).
  lc "lc.v9.047" "toan-thu" "toan-thu:本紀卷之十六.txt:385" "二月十八日，上相太國公鄭檢病篤"
    (.mat trinhKiem 1570) 1570 1570 .viet,
  -- lc.v9.048: CM dòng 207. Ghi 以子檜代領其軍 (người kế theo CM).
  lc "lc.v9.048" "cuong-muc" "cuong-muc:正編_卷之二十八.txt:207" "二月，太師尚父鄭檢卒"
    (.mat trinhKiem 1570) 1570 1570 .viet,
  -- lc.v9.049: DNTL 卷01 dòng 59. Người kế nghiệp theo DNTL là 次子松 (鄭松, tức Trịnh Tùng). TT16 dòng 385 ghi
  lc "lc.v9.049" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:59" "二月，黎鄭檢卒，次子松"
    (.mat trinhKiem 1570) 1570 1570 .viet,
  -- lc.v9.050: TT16 dòng 402.
  lc "lc.v9.050" "toan-thu" "toan-thu:本紀卷之十六.txt:402" "鄭檜與其母太王夫人及家小"
    (.hang trinhCoi 1570) 1570 1570 .viet,
  -- lc.v9.051: TT16 dòng 446.
  lc "lc.v9.051" "toan-thu" "toan-thu:本紀卷之十六.txt:446" "潢亦以兵來會"
    (.diChuyen nguyenHoang DiCach.hoiQuan 1572) 1572 1572 .viet,
  -- lc.v9.052: TT17 dòng 19.
  lc "lc.v9.052" "toan-thu" "toan-thu:本紀卷之十七.txt:19" "左相鄭松遺阮有僚等進兵至城"
    (.danhQuan trinhTung DanhCach.xuatQuan 1573) 1573 1573 .viet,
  -- lc.v9.053: TT17 dòng 19 (mục 癸酉, 1573).
  lc "lc.v9.053" "toan-thu" "toan-thu:本紀卷之十七.txt:19" "帝避于蔗田，有僚等跪拜于田"
    (.diChuyen leAnhTong DiCach.tron 1573) 1573 1573 .viet,
  -- lc.v9.054: TT17 dòng 19. Tác nhân ngầm bức: 宋德位 theo lệnh 鄭松.
  lc "lc.v9.054" "toan-thu" "toan-thu:本紀卷之十七.txt:19" "時左相鄭松使宋德位陰逼，陽言自縊"
    (.mat leAnhTong 1573) 1573 1573 .viet,
  -- lc.v9.055: CM dòng 23 (mục 癸酉, 1573). CM không chép việc bức như TT17 dòng 19; không xem là dị bản vì
  lc "lc.v9.055" "cuong-muc" "cuong-muc:正編_卷之二十九.txt:23" "松遣阮有僚等引兵至乂安，帝避于蔗田"
    (.diChuyen leAnhTong DiCach.tron 1573) 1573 1573 .viet,
  -- lc.v9.056: CM dòng 53 (mục 癸酉, 1573). Không phải mốc xác lập; ghi chú chỗ đóng quân Mạc.
  lc "lc.v9.056" "cuong-muc" "cuong-muc:正編_卷之二十九.txt:53" "莫主茂洽懼，移居菩提"
    (.diChuyen macMauHop DiCach.chuyenDinh 1573) 1573 1573 .viet,
  -- lc.v9.057: TT17 dòng 108. Chưa có bản song song trong CM đã kiểm.
  lc "lc.v9.057" "toan-thu" "toan-thu:本紀卷之十七.txt:108" "十月，莫敬典卒"
    (.mat macKinhDien 1580) 1580 1580 .viet,
  -- lc.v9.058: TT17 dòng 158.
  lc "lc.v9.058" "toan-thu" "toan-thu:本紀卷之十七.txt:158" "九月四日，鄭檜卒于莫"
    (.mat trinhCoi 1584) 1584 1584 .viet,
  -- lc.v9.059: DNLT 卷2 dòng 333.
  lc "lc.v9.059" "dnlt-tien-bien" "dnlt-tien-bien:卷2.txt:333" "丙戌秋，鄭宮災，薨"
    (.mat ngocBao 1586) 1586 1586 .viet
    (some { nam := 1586, cum := "丙戌秋", lyDo := "Bính Tuất = 1586; DNLT không có năm đầu mục (khong), can chi nằm trong chính câu." }),
  -- lc.v9.060: Minh sử An Nam truyện (dòng 126, mục 萬曆十九年 = 1591). 維潭 là húy của Lê Thế Tông (TT17 dòng 11: 諱維潭，英宗第五子); trước vòng 10 gán nhầm cho Lê Duy Tân (維新, Lê Kính Tông, TT17 dòng 677).
  lc "lc.v9.060" "minh-su-an-nam" "minh-su-an-nam:_goc.txt:126" "維潭漸強，舉兵攻茂洽"
    (.danhQuan leTheTong DanhCach.tanCong 1591) 1591 1591 .minh
    (some { nam := 1591, cum := "萬曆十九年", lyDo := "dòng 126 mở bằng 萬曆十九年 (Minh 萬曆 19 = 1591)" }),
  -- lc.v9.061: Minh sử An Nam truyện (dòng 126). Người giết là 鄭松 (Trịnh Tùng) với nội ứng là thổ nhân; M
  lc "lc.v9.061" "minh-su-an-nam" "minh-su-an-nam:_goc.txt:126" "明年冬，松誘土人內應，襲殺茂洽"
    (.mat macMauHop 1592) 1591 1592 .minh
    (some { nam := 1591, cum := "明年冬", lyDo := "明年 = năm sau 萬曆十九年 (1591) = 1592; bản ghi tầng thô ghi 1591" }),
  -- lc.v9.062: TT17 dòng 334.
  lc "lc.v9.062" "toan-thu" "toan-thu:本紀卷之十七.txt:334" "時莫茂洽棄舟歩行"
    (.diChuyen macMauHop DiCach.tron 1592) 1592 1592 .viet,
  -- lc.v9.063: TT17 dòng 334 (mục 壬辰, 1592). Người chở là Vũ quận công (không rõ tên).
  lc "lc.v9.063" "toan-thu" "toan-thu:本紀卷之十七.txt:334" "武郡公令人以象載之及二妓女"
    (.batGiet macMauHop BatCach.biBat 1592) 1592 1592 .viet,
  -- lc.v9.064: TT17 dòng 334.
  lc "lc.v9.064" "toan-thu" "toan-thu:本紀卷之十七.txt:334" "生梟三日，斬于菩提"
    (.mat macMauHop 1592) 1592 1592 .viet,
  -- lc.v9.065: CM dòng 311 (mục 壬辰).
  lc "lc.v9.065" "cuong-muc" "cuong-muc:正編_卷之二十九.txt:311" "生梟三日，斬于菩提"
    (.mat macMauHop 1592) 1592 1592 .viet,
  -- lc.v9.066: TT17 dòng 308 (mục 壬辰, 1592).
  lc "lc.v9.066" "toan-thu" "toan-thu:本紀卷之十七.txt:308" "遂棄昇龍城，渡珥河至菩提"
    (.diChuyen macMauHop DiCach.botThanh 1592) 1592 1592 .viet,
  -- lc.v9.067: TT17 dòng 355 (mục 癸巳, 1593). Tước 太傅端郡公.
  lc "lc.v9.067" "toan-thu" "toan-thu:本紀卷之十七.txt:355" "五月，太傅端郡公阮潢自順化"
    (.diChuyen nguyenHoang DiCach.nhapTrieu 1593) 1593 1593 .viet,
  -- lc.v9.068: CM dòng 29 của quyển 30 (1593). Tước 晉封太尉、端國公. Dị bản tước với TT17.
  lc "lc.v9.068" "cuong-muc" "cuong-muc:正編_卷之三十.txt:29" "五月，我太祖嘉裕皇帝自順化入覲"
    (.diChuyen nguyenHoang DiCach.nhapTrieu 1593) 1593 1593 .viet,
  -- lc.v9.069: TT17 dòng 412.
  lc "lc.v9.069" "toan-thu" "toan-thu:本紀卷之十七.txt:412" "節制鄭松使太尉阮潢統兵攻破于武崑"
    (.danhQuan nguyenHoang DanhCach.thamChien 1594) 1594 1594 .viet,
  -- lc.v9.070: TT17 dòng 392: Nguyễn Hoàng đánh cho Trịnh Tùng.
  lc "lc.v9.070" "toan-thu" "toan-thu:本紀卷之十七.txt:392" "節制鄭松差阮潢率水軍，直進至海陽"
    (.danhQuan nguyenHoang DanhCach.thamChien 1594) 1594 1594 .viet,
  -- lc.v9.071: TT17 dòng 587.
  lc "lc.v9.071" "toan-thu" "toan-thu:本紀卷之十七.txt:587" "又使太尉阮潢統領水軍"
    (.danhQuan nguyenHoang DanhCach.thamChien 1598) 1598 1598 .viet,
  -- lc.v9.072: TT17 dòng 581.
  lc "lc.v9.072" "toan-thu" "toan-thu:本紀卷之十七.txt:581" "節制鄭松又使太尉阮潢領水軍略定海陽"
    (.danhQuan nguyenHoang DanhCach.thamChien 1598) 1598 1598 .viet,
  -- lc.v9.073: TT17 dòng 656.
  lc "lc.v9.073" "toan-thu" "toan-thu:本紀卷之十七.txt:656" "爲都元帥總國政尙父平安王"
    (.phong trinhTung "平安王" 1599) 1599 1599 .viet,
  -- lc.v9.074: DNTL 卷01 dòng 139. Hoàng được ghi là đi đánh.
  lc "lc.v9.074" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:139" "上因將兵進討"
    (.danhQuan nguyenHoang DanhCach.tienDanh 1600) 1600 1600 .viet,
  -- lc.v9.075: DNTL 卷01 dòng 139: Hoàng bị Trịnh kỵ vì công lớn (nguồn Nguyễn).
  lc "lc.v9.075" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:139" "以功高見忌於鄭"
    (.danhGia nguyenHoang DanhGia.biKy 1600) 1600 1600 .viet,
  -- lc.v9.076: DNTL 卷01 dòng 139.
  lc "lc.v9.076" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:139" "夏五月，上遷自東都"
    (.diChuyen nguyenHoang DiCach.roiDoThanh 1600) 1600 1600 .viet,
  -- lc.v9.077: TT18 dòng 18 (mục 庚子, 1600). TT18 ghi Hoàng ngầm sai 潘彥 làm phản rồi lén về Thuận Hóa (潛回順
  lc "lc.v9.077" "toan-thu" "toan-thu:本紀卷之十八.txt:18" "太尉端國公阮潢陰使薊郡公潘彥"
    (.gayLoan nguyenHoang 1600) 1600 1600 .viet,
  -- lc.v9.078: TT18 dòng 22.
  lc "lc.v9.078" "toan-thu" "toan-thu:本紀卷之十八.txt:22" "平安王遺僉都御史嘉祿子黎義澤齋書于廣南太尉端國公阮潢"
    (.lap trinhTung LapCach.guiThu 1600) 1600 1600 .viet,
  -- lc.v9.079: TT18 dòng 20. Trước đó cùng dòng: 彥 đã sai người 射殺 裴文奎 (giai đoạn khác, không phải dị bản
  lc "lc.v9.079" "toan-thu" "toan-thu:本紀卷之十八.txt:20" "文奎妻兵射殺彥于江中"
    (.mat phanNgan 1600) 1600 1600 .viet,
  -- lc.v9.080: DNTL 卷01 dòng 139. DNTL ghi 黎將 nổi loạn; Hoàng được ghi là đi đánh (上因將兵進討). Dị bản tác nh
  lc "lc.v9.080" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:139" "會黎將潘彥、吳廷峩、裴文奎反于大安海口"
    (.gayLoan phanNgan 1600) 1600 1600 .viet,
  -- lc.v9.081: DNTL 卷01 dòng 139. TT18 dòng 18 ghi 潛回順化 (lén về). Dị bản cách trở về.
  lc "lc.v9.081" "dntl-tien-bien" "dntl-tien-bien:卷01.txt:139" "由海道駛回順化"
    (.diChuyen nguyenHoang DiCach.troVe 1600) 1600 1600 .viet,
  -- lc.v9.082: TT18 dòng 143.
  lc "lc.v9.082" "toan-thu" "toan-thu:本紀卷之十八.txt:143" "六月，順廣太尉端國公阮潢卒"
    (.mat nguyenHoang 1613) 1613 1613 .viet,
  -- lc.v9.083: TT18 dòng 278.
  lc "lc.v9.083" "toan-thu" "toan-thu:本紀卷之十八.txt:278" "護王至靑威縣靑春館"
    (.mat trinhTung 1623) 1623 1623 .viet,
  -- lc.v9.084: DNTL 卷02 dòng 65. Tên 陶維慈 = Đào Duy Từ (theo DNTL).
  lc "lc.v9.084" "dntl-tien-bien" "dntl-tien-bien:卷02.txt:65" "初陶維慈嘗勸上勿輸貢賦於鄭"
    (.lap daoDuyTu LapCach.khuyen 1630) 1630 1630 .viet,
  -- lc.v9.086: TT18 dòng 374 (mục 1631). Người được nói tới: 武眞 (Vũ Trinh), bị 阮潢 ngăn 18 năm.
  lc "lc.v9.086" "toan-thu" "toan-thu:本紀卷之十八.txt:374" "初爲阮潢所阻凡十八年"
    (.diChuyen vuTrinh DiCach.troVe 1631) 1631 1631 .viet,
  -- lc.v9.088: DNTL 卷02 dòng 93.
  lc "lc.v9.088" "dntl-tien-bien" "dntl-tien-bien:卷02.txt:93" "甲戌二十一年冬十月，內贊陶維慈病篤"
    (.mat daoDuyTu 1634) 1634 1634 .viet,
  -- ---- Vòng 10 (qd-v01-11): Lê Thế Tông (維潭), tách khỏi Lê Duy Tân (維新). ----
  -- lc.v10.001: TT17 dòng 13, phần dẫn trước mục năm đầu 癸酉 1573; năm lấy từ niên hiệu trong câu.
  lc "lc.v10.001" "toan-thu" "toan-thu:本紀卷之十七.txt:13" "帝以正治十年十一月日誕生"
    (.sinh leTheTong 1567) 1567 1567 .viet
    (some { nam := 1567, cum := "正治十年", lyDo := "dòng 13 ghi 正治十年 (正治 bắt đầu 1558, năm thứ 10 = 1567); dòng nằm trước mục năm đầu 1573" }),
  -- lc.v10.002: TT17 dòng 675, mục 己亥 (1599, dòng 638).
  lc "lc.v10.002" "toan-thu" "toan-thu:本紀卷之十七.txt:675" "二十四日，丑時，帝崩"
    (.mat leTheTong 1599) 1599 1599 .viet,
  -- ---- Vòng 11: Trần Thủ Độ (陳守度), Cương mục chính biên ----
  lc "lc.ttd.chiHuy.1224" "cuong-muc" "cuong-muc:正編_卷之五.txt:595" "以后從弟陳守度爲殿前指揮使"
    (.phong tranThuDo "Điện tiền chỉ huy sứ" 1224) 1224 1224 .viet,
  lc "lc.ttd.mat.1264" "cuong-muc" "cuong-muc:正編_卷之七.txt:69" "春正月，陳守度卒"
    (.mat tranThuDo 1264) 1264 1264 .viet,
  -- ---- Vòng 11: năm mất Lê Duy Tân (維新, Kính Tông), để khoảng sống của ông có neo. ----
  -- lc.v11.001: TT18 dòng 241, mục 己未 (1619, dòng 231); đối chiếu CM31 dòng 193 (cùng năm).
  lc "lc.v11.001" "toan-thu" "toan-thu:本紀卷之十八.txt:241" "遂逼絞帝，崩後追尊爲惠皇帝，廟號敬宗"
    (.mat leDuyTan 1619) 1619 1619 .viet
]

/-! ## Dị bản (suy ra từ danh sách lời chép) -/

structure DiBan where
  khoa : String
  thanhVien : List String
  phuongAn : List MenhDeCK

/-- Mỗi khoa có từ hai mệnh đề khác nhau trở lên là một dị bản. Cùng khoa mà cùng mệnh đề thì không. -/
def dibanCua (ls : List LoiChep) : List DiBan :=
  (ls.map (·.menhDe.khoa)).eraseDups.filterMap fun k =>
    let nhom := ls.filter (·.menhDe.khoa == k)
    let mds := (nhom.map (·.menhDe)).eraseDups
    if mds.length ≥ 2 then some ⟨k, nhom.map (·.ma), mds⟩ else none

def namSuaCount (ls : List LoiChep) : Nat := (ls.filter (·.namSua.isSome)).length

/-! ## Mốc của tầng lời chép -/

/-- Mốc gắn với một mệnh đề. `chon` là lời chép được chọn (bắt buộc khi xác lập có dị bản). -/
structure MocLC where
  ma : String
  menhDe : MenhDeCK
  tri : Tri
  chon : Option String := none
  lyDo : String := ""

open Person in
def mocLC : List MocLC := [
  { ma := "moc.itt.chieu", menhDe := .phong tranIchTac "Chiêu Quốc vương" 1267, tri := .xacLap },
  { ma := "moc.itt.hang", menhDe := .hang tranIchTac 1285, tri := .xacLap },
  { ma := "moc.itt.annam", menhDe := .phong tranIchTac "An Nam quốc vương" 1286, tri := .xacLap,
    chon := some "lc.itt.annam.1286.tt",
    lyDo := "chọn 1286: chiếu phong ghi tháng 3 năm Bính Tuất (toan-thu:666; An Nam chí lược KR2i0020.txt:1078–1079). Cương mục (cuong-muc:426) đặt 1285 và gọi là 'để ràng buộc', không phải chiếu phong. Tác giả có thể đổi." },
  { ma := "moc.itt.theoQuan", menhDe := .theoQuan tranIchTac 1287, tri := .xacLap },
  { ma := "moc.itt.mat", menhDe := .mat tranIchTac 1329, tri := .xacLap },
  { ma := "moc.mac.mat", menhDe := .mat macDangDung 1541, tri := .xacLap,
    chon := some "lc.mac.mat.1541.tt",
    lyDo := "chọn 1541: Toàn thư (toan-thu:86) và Cương mục (cuong-muc:287) cùng năm, cùng ngày 22 tháng 8. Minh sử An Nam truyện 1543 là nguồn Minh có khác; được giữ làm dị bản." },
  { ma := "moc.mac.hang", menhDe := .hang macDangDung 1540, tri := .xacLap,
    chon := some "lc.mac.hang.1540.tt",
    lyDo := "qd-v01-22: chọn 1540 theo Toàn thư (toan-thu:74, 冬十一月); Minh sử An Nam truyện (minh-su-an-nam:120) cũng ghi 1540 nhập Trấn Nam quan; Minh thực lục 1541 nạp khoản (minh-su-ban-ky-17:15) giữ làm dị bản." },
  { ma := "moc.cao.dong", menhDe := .xungDong tranCao .taiTongHuyen 1516, tri := .xacLap,
    chon := some "lc.cao.dong.tt",
    lyDo := "qd-v01-22: chọn bản Toàn thư (toan-thu 本紀卷之十五:220, 假稱陳太宗玄孫): Cao xưng là huyền tôn Thái Tông. Minh sử (詭言前王陳氏後) là dị bản, giữ lại." },
  { ma := "moc.itt.danhGia", menhDe := .danhGia tranIchTac .nhuNhuoc 1289, tri := .xacLap,
    chon := some "lc.itt.nhuNhuoc.1289",
    lyDo := "qd-v01-22: Toàn thư không chép dòng này; chọn bản sử Việt (Cương mục, cuong-muc 正編_卷之八:121, 柔懦). An Nam chí lược (kanripo KR2i0020.txt:3138, 忠孝) là sử Nguyên, giữ làm dị bản." }
]

/-! ## Luật -/

def nhungLC (b : Bool) (l : Loi) : List Loi := if b then [] else [l]

/-- L-LC1. Cấu trúc lời chép: mã duy nhất; trích ≥ 6 chữ Hán; khoảng năm đúng chiều;
năm của mệnh đề nằm trong khoảng; năm sửa tay nằm trong khoảng, có chữ đối chiếu hoặc lý do. -/
def luatLoiChepCauTruc (ls : List LoiChep) : List Loi :=
  let mas := ls.map (·.ma)
  let trung := (mas.filter fun m => mas.count m > 1).eraseDups
  trung.map (fun m => (⟨s!"lcTrung:{m}", s!"mã lời chép {m} trùng"⟩ : Loi)) ++
  ls.flatMap fun l =>
    nhungLC (soChuHan l.trich ≥ 6) ⟨s!"lcTrichNgan:{l.ma}", s!"lời chép {l.ma}: trích dưới 6 chữ Hán"⟩ ++
    nhungLC (l.namTu ≤ l.namDen) ⟨s!"lcNam:{l.ma}", s!"lời chép {l.ma}: năm đầu sau năm cuối"⟩ ++
    nhungLC (l.namTu ≤ l.menhDe.nam && l.menhDe.nam ≤ l.namDen)
      ⟨s!"lcNamMenhDe:{l.ma}", s!"lời chép {l.ma}: năm mệnh đề {l.menhDe.nam} ngoài khoảng {l.namTu}–{l.namDen}"⟩ ++
    (match l.namSua with
     | none => []
     | some s =>
       nhungLC (l.namTu ≤ s.nam && s.nam ≤ l.namDen)
         ⟨s!"lcNamSua:{l.ma}", s!"lời chép {l.ma}: năm sửa tay {s.nam} ngoài khoảng {l.namTu}–{l.namDen}"⟩ ++
       nhungLC (s.lyDo != "") ⟨s!"lcNamSuaLyDo:{l.ma}", s!"lời chép {l.ma}: năm sửa tay thiếu lý do"⟩)

/-- L-LC2. Mốc: có lời chép đứng sau mệnh đề; mốc xác lập còn sống suốt năm của mệnh đề
(mất tính là còn sống); mốc xác lập có dị bản thì phải chọn một lời chép cùng mệnh đề và có lý do. -/
def luatMocLC (ls : List LoiChep) (ms : List MocLC) (nv : List (Life Person) := persons) : List Loi :=
  let dbs := dibanCua ls
  ms.flatMap fun m =>
    nhungLC (ls.any (·.menhDe == m.menhDe))
      ⟨s!"mocLCKhongCoLoiChep:{m.ma}", s!"mốc {m.ma}: không có lời chép nào đứng sau mệnh đề này"⟩ ++
    (if m.tri != .xacLap then [] else
      nhungLC (Life.songLuc m.menhDe.ai m.menhDe.nam nv)
        ⟨s!"mocLCSong:{m.ma}", s!"mốc {m.ma}: {m.menhDe.ai.ten} không còn sống năm {m.menhDe.nam}"⟩ ++
      (match dbs.find? (·.khoa == m.menhDe.khoa) with
       | none => []
       | some d =>
         nhungLC (match m.chon with
             | some id => m.lyDo != "" && ls.any (fun l => l.ma == id && l.menhDe == m.menhDe)
             | none => false)
           ⟨s!"mocLCDiBanChuaChon:{m.ma}",
            s!"mốc {m.ma} xác lập mà có dị bản {d.khoa}: phải chọn một lời chép có lý do, hoặc đổi thành giả thuyết"⟩))

/-- L-LC3. Kiểm lúc chạy: bản ghi có trong tầng thô đã kiểm sha1; nguồn khớp; trích có trong văn bản;
năm khớp năm bản ghi (kiểu tin được) hoặc năm sửa tay có chữ đối chiếu trong văn bản và trùng với khoảng. -/
def tinNam (r : BanGhi) : Bool := ["tt", "dntl", "cm", "minhYL", "bangNam"].contains r.kieuMuc

def luatLoiChepTho (ls : List LoiChep) (rs : Array BanGhi) : List Loi :=
  ls.flatMap fun l =>
    match rs.find? (·.ma == l.banGhi) with
    | none => [⟨s!"loiChepThieuBanGhi:{l.ma}", s!"lời chép {l.ma}: bản ghi {l.banGhi} không có trong tầng thô đã kiểm sha1"⟩]
    | some r =>
      nhungLC (r.nguon == l.nguon)
        ⟨s!"loiChepKhongKhop:{l.ma}", s!"lời chép {l.ma}: nguồn {l.nguon} khác nguồn bản ghi {r.nguon}"⟩ ++
      nhungLC (chuaHan r.van l.trich)
        ⟨s!"loiChepKhongKhop:{l.ma}", s!"lời chép {l.ma}: trích không nằm trong văn bản bản ghi {l.banGhi}"⟩ ++
      (match l.namSua with
       | some s =>
         nhungLC (s.cum == "" || chuaHan r.van s.cum)
           ⟨s!"loiChepKhongKhop:{l.ma}", s!"lời chép {l.ma}: chữ đối chiếu '{s.cum}' không có trong bản ghi"⟩ ++
         (if tinNam r then
            (match r.namTu with
             | some y => nhungLC (y == (s.nam : Int))
                 ⟨s!"loiChepSaiNam:{l.ma}", s!"lời chép {l.ma}: năm sửa tay {s.nam} khác năm {y} của bản ghi kiểu {r.kieuMuc}"⟩
             | none => [⟨s!"loiChepSaiNam:{l.ma}", s!"lời chép {l.ma}: bản ghi không có năm"⟩])
          else [])
       | none =>
         if tinNam r then
           (match r.namTu with
            | some y => nhungLC ((l.namTu : Int) ≤ y && y ≤ (l.namDen : Int))
                ⟨s!"loiChepSaiNam:{l.ma}", s!"lời chép {l.ma}: năm {y} của bản ghi ngoài khoảng {l.namTu}–{l.namDen}"⟩
            | none => [⟨s!"loiChepSaiNam:{l.ma}", s!"lời chép {l.ma}: bản ghi không có năm"⟩])
         else
           [⟨s!"loiChepSaiNam:{l.ma}", s!"lời chép {l.ma}: bản ghi kiểu {r.kieuMuc} không tin được năm; cần namSua kèm chữ đối chiếu"⟩])

/-- L-LC9 (N8, gap a). Năm lời chép khớp năm bản ghi nó cite, cả khi dị bản đổi năm mà mệnh đề không đổi.
Lời chép có năm sửa tay: năm đầu phải bằng năm sửa tay. Lời chép không sửa tay mà bản ghi kiểu tin được:
năm muộn phải bằng năm bản ghi. Khoảng nhiều năm (`namTu` < `namDen`) không có sửa tay chỉ được đếm ở sổ cái
(`khoangNhieuNam`), vì có lời chép trải nhiều năm thật (lc.v9.041). -/
def luatNamBanGhi (ls : List LoiChep) (rs : Array BanGhi) : List Loi :=
  ls.flatMap fun l =>
    match rs.find? (·.ma == l.banGhi) with
    | none => []
    | some r =>
      match l.namSua with
      | some s =>
        nhungLC (l.namTu == s.nam)
          ⟨s!"lcNamBanGhi:{l.ma}", s!"lời chép {l.ma}: năm đầu {l.namTu} khác năm sửa tay {s.nam} của chính nó"⟩
      | none =>
        if tinNam r then
          match r.namTu with
          | some y => nhungLC ((l.namDen : Int) == y)
              ⟨s!"lcNamBanGhi:{l.ma}", s!"lời chép {l.ma}: năm muộn {l.namDen} khác năm {y} của bản ghi {l.banGhi}"⟩
          | none => []
        else []

/-- Số lời chép trải nhiều năm (`namTu` < `namDen`): sổ cái, không phải lỗi. -/
def khoangNhieuNam (ls : List LoiChep) : Nat := (ls.filter fun l => l.namTu < l.namDen).length

/-! ## Vòng 9: đối chiếu mệnh đề với trích, dị bản bắt buộc, neo dữ liệu (EVAL-08 việc 2, 3) -/

/-- Tên Hán của từng người, để đối chiếu mệnh đề với trích. Nguồn: `packs/dai-viet-1516-1631/names/names.tsv`
(loại tên gọi, húy, tước, miếu hiệu, thụy hiệu; không gồm tên Việt hiện đại và "đồng danh").
Rỗng nghĩa là chưa có tên Hán trong bảng: luật báo, không đoán. -/
def tenHan : Person → List String
  | .tranCao => ["陳暠"]
  | .macDangDung => ["莫登庸", "登庸", "仁國公", "武川侯", "明郡公"]
  | .nguyenKim => ["阮淦", "淦", "興國公", "安淸侯", "肇祖靖皇帝"]
  | .nguyenHoang => ["阮潢", "諱潢", "潢", "端郡公", "端國公", "嘉裕"]
  | .trinhKiem => ["鄭檢", "翼郡公", "諒國公", "上相太國公", "明康太王"]
  | .trinhCoi => ["鄭檜", "俊德侯", "忠良侯", "忠郡公"]
  | .trinhTung => ["鄭松", "松", "平安王", "左相鄭松"]
  | .trungHauHau => ["忠厚侯", "楊執一"]
  | .macKinhDien => ["莫敬典", "敬典", "謙王"]
  | .leAnhTong => ["黎維邦", "英宗", "黎英宗"]
  | .macMauHop => ["莫茂洽", "茂洽"]
  | .phanNgan => ["潘彥", "彥", "薊郡公"]
  | .daoDuyTu => ["陶維慈", "維慈"]
  | .ngocBao => ["玉寶", "長公主"]
  | .tranIchTac => ["陳益稷", "益稷", "昭國王", "安南國王", "忠懿王"]
  | .leTac => ["黎崱"]
  | .tranThuDo => ["陳守度", "守度"]
  | .leTrangTong => ["黎寧", "諱寧", "莊宗裕皇帝", "黎莊宗", "莊尊"]
  | .leDuyTan => ["維新"]
  | .leTheTong => ["維潭", "黎維潭", "世宗"]
  | .vuTrinh => ["武眞"]
  | .nguyenBinhKhiem => ["阮秉謙"]
  | .nguyenUong => ["阮汪", "朗郡公汪"]
  | _ => []

/-- Chữ Hán bắt buộc theo loại tước của `DongDoi`: trích của lời chép xưng dòng phải có. -/
def tuKhoaDongDoi : DongDoi → List String
  | .taiTongHuyen => ["外戚"]
  | .tranThiHau => ["陳氏後"]

/-- Lời chép có chủ thể ẩn trong trích (đại từ 上, 帝, 其; hoặc câu không nêu tên): tên ở câu trước,
nên luật tên không đối chiếu được trong trích. Mỗi ca có lý do; `kiemtra` in các ca này ở mục mở. -/
def chuTheAn : List (String × String) := [
  -- Vòng 10: phần TT17 của 世宗 gọi vua là 帝; tên ở tiêu đề mục (dòng 9) và dòng húy (dòng 11)
  ("lc.v10.001", "trích dùng 帝: chủ thể là 世宗 Lê Thế Tông, theo tiêu đề TT17 dòng 9 (世宗毅皇帝) và dòng 11 (諱維潭)"),
  ("lc.v10.002", "trích dùng 帝: chủ thể là 世宗 Lê Thế Tông (mục 己亥 1599 thuộc phần 世宗, TT17 dòng 9, 11); 帝崩 đi liền 平安王… 奉次子維新立之 ở dòng 677"),
  -- Vòng 11: phần TT18 của 敬宗 gọi vua là 帝; húy ở dòng 12 (諱維新); trích chỉ có miếu hiệu 敬宗
  ("lc.v11.001", "trích dùng 帝 và miếu hiệu 敬宗: chủ thể là Lê Duy Tân, theo TT18 dòng 12 (諱維新，世宗次子也)"),
  -- Có sẵn trước vòng 9: chủ thể ẩn
  ("lc.itt.theoQuan.1287", "trích không nêu tên (丁亥歲 支給月俸 冬隨師還國): chủ thể là Trần Ích Tắc ở câu trước, theo Cương mục"),
  ("lc.itt.trungHieu.1286", "trích dùng 帝 (vua Nguyên) và 其 (Trần Ích Tắc) ở câu trước"),
  ("lc.itt.mat.1329", "trích không nêu tên (明年四月薨): chủ thể là Trần Ích Tắc ở dòng 3159 không có tên"),
  ("lc.mac.hang.1540.minh", "trích không nêu tên (十一月率從子文明): chủ thể là Mạc Đăng Dung ở đầu mục"),
  ("lc.mac.tran.1538", "trích không nêu tên (戊午罷安南師): chủ thể là triều Minh, không phải người"),
  ("lc.mac.tran.1539", "trích không nêu tên (復命仇鸞毛伯溫征安南): chủ thể là triều Minh, không phải người"),
  ("lc.cao.dong.tt", "trích không nêu tên (假稱陳太宗玄孫): chủ thể là Trần Cảo ở dòng 217 (陳暠作亂)"),
  ("lc.cao.dong.cm", "trích không nêu tên (假稱陳太宗玄孫): chủ thể là Trần Cảo ở đầu mục 1516"),
  ("lc.cao.dong.minh", "trích không nêu tên (詭言前王陳氏後): chủ thể là Trần Cảo ở đầu mục 1516"),
  -- Vòng 9: chủ thể là đại từ hoặc người khác trong câu
  ("lc.v9.023", "trích nêu 名忠 (kẻ dâng độc, khuyết họ); cái chết của Nguyễn Kim (淦) nằm ở dòng 27"),
  ("lc.v9.029", "trích dùng 帝 (Lê Trang Tông) làm chủ thể"),
  ("lc.v9.030", "trích dùng 帝 (Lê Trang Tông) làm chủ thể"),
  ("lc.v9.035", "trích nêu 黎氏子孫 (dòng tôn thất); người được lập là Lê Duy Bang ở dòng 36"),
  ("lc.v9.039", "trích dùng 上 (Nguyễn Hoàng) làm chủ thể"),
  ("lc.v9.045", "trích dùng 上 (Nguyễn Hoàng) làm chủ thể"),
  ("lc.v9.053", "trích dùng 帝 (Lê Anh Tông) làm chủ thể"),
  ("lc.v9.054", "trích dùng 陽言自縊 không nêu tên; chủ thể là Lê Anh Tông ở câu trước (帝)"),
  ("lc.v9.055", "trích dùng 帝 (Lê Anh Tông) làm chủ thể (帝避于蔗田); 松 là chủ thể của vế đầu"),
  ("lc.v9.059", "trích nêu 鄭宮 (cung Trịnh); chủ thể là Ngọc Bảo (玉寶) qua cung đó"),
  ("lc.v9.063", "trích dùng 之 (Mạc Mậu Hợp) làm tân ngữ"),
  ("lc.v9.064", "trích không nêu tên (生梟三日): chủ thể là Mạc Mậu Hợp ở câu trước"),
  ("lc.v9.065", "trích không nêu tên (生梟三日): chủ thể là Mạc Mậu Hợp ở câu trước"),
  ("lc.v9.066", "trích không nêu tên (遂棄昇龍城): chủ thể là Mạc Mậu Hợp ở câu trước"),
  ("lc.v9.074", "trích dùng 上 (Nguyễn Hoàng) làm chủ thể"),
  ("lc.v9.075", "trích không nêu tên (以功高見忌於鄭): chủ thể là Nguyễn Hoàng ở câu trước"),
  ("lc.v9.076", "trích dùng 上 (Nguyễn Hoàng) làm chủ thể"),
  ("lc.v9.081", "trích không nêu tên (由海道駛回順化): chủ thể là Nguyễn Hoàng ở câu trước"),
  ("lc.v9.083", "trích gọi 護王 (Trịnh Tùng) chưa có trong bảng ten-nguoi.tsv: tác giả đối chiếu"),
  ("lc.v9.086", "trích không nêu tên (初爲阮潢所阻): chủ thể là Vũ Trinh (武眞) ở câu trước")
]

def coHan (trich t : String) : Bool := ((chuHan trich).splitOn (chuHan t)).length > 1

/-- L-LC4. Mệnh đề và trích: tên người trong mệnh đề phải có một tên Hán trong trích (trừ ca `chuTheAn`);
người chưa có tên Hán trong bảng là lỗi; ca `chuTheAn` phải còn lời chép. -/
def luatLoiChepTen (ls : List LoiChep) (ca : List (String × String) := chuTheAn) : List Loi :=
  ca.flatMap (fun c => nhungLC (ls.any (·.ma == c.1) && c.2 != "")
      ⟨s!"chuTheAnThua:{c.1}", s!"chủ thể ẩn {c.1}: không còn lời chép hoặc thiếu lý do"⟩) ++
  ls.flatMap fun l =>
    if ca.any (·.1 == l.ma) then []
    else
      let ts := tenHan l.menhDe.ai
      if ts.isEmpty then [⟨s!"lcTenThieu:{l.ma}", s!"lời chép {l.ma}: {l.menhDe.ai.ten} chưa có tên Hán trong bảng"⟩]
      else nhungLC (ts.any (coHan l.trich))
        ⟨s!"lcTenTrich:{l.ma}", s!"lời chép {l.ma}: trích không có tên Hán của {l.menhDe.ai.ten}"⟩

/-- L-LC5. Loại xưng dòng: trích của `xungDong` phải có chữ khóa của loại đó. -/
def luatLoiChepDongDoi (ls : List LoiChep) : List Loi :=
  ls.flatMap fun l => match l.menhDe with
    | .xungDong _ d _ => nhungLC ((tuKhoaDongDoi d).any (coHan l.trich))
        ⟨s!"lcDongDoi:{l.ma}", s!"lời chép {l.ma}: trích không có chữ xưng dòng {repr d}"⟩
    | _ => []

/-- Dị bản bắt buộc: 5 nhóm cũ và 8 nhóm DB-01..08 (EVAL-08 việc 3). `ids` là các lời chép phải có.
`chiTen`: dị bản về tên hay tước, mệnh đề giống nhau (không đòi hai mệnh đề khác nhau).
`moVe`: một vế chưa nạp (ghi ở mục mở); chỉ đòi còn ít nhất một lời chép. -/
structure DiBanBatBuoc where
  ma : String
  ids : List String
  chiTen : Bool := false
  moVe : Bool := false
  ghi : String := ""

def diBanBatBuoc : List DiBanBatBuoc := [
  ⟨"C-annam", ["lc.itt.annam.1285.cm", "lc.itt.annam.1286.tt", "lc.itt.annam.1286.dnchl"], false, false,
    "Trần Ích Tắc, An Nam quốc vương 1285/1286"⟩,
  ⟨"C-macMat", ["lc.mac.mat.1541.tt", "lc.mac.mat.1541.cm", "lc.mac.mat.1543.minh"], false, false,
    "Mạc Đăng Dung mất 1541/1543"⟩,
  ⟨"C-macHang", ["lc.mac.hang.1540.tt", "lc.mac.hang.1540.minh", "lc.mac.hang.1541.minh"], false, false,
    "Mạc Đăng Dung hàng 1540/1541"⟩,
  ⟨"C-caoDong", ["lc.cao.dong.tt", "lc.cao.dong.cm", "lc.cao.dong.minh"], false, false,
    "Trần Cảo xưng dòng: taiTongHuyen / tranThiHau"⟩,
  ⟨"C-ittDanhGia", ["lc.itt.nhuNhuoc.1289", "lc.itt.trungHieu.1286"], false, false,
    "Trần Ích Tắc: nhu nhược / trung hiếu"⟩,
  ⟨"DB-01", ["lc.v9.021", "lc.v9.022"], true, false, "tên Trung Hậu hầu 1543: 缺名 / 楊執一"⟩,
  ⟨"DB-02", ["lc.v9.023", "lc.v9.024", "lc.v9.028"], false, false, "người hạ độc Nguyễn Kim 1545"⟩,
  ⟨"DB-03", ["lc.v9.047", "lc.v9.048", "lc.v9.049"], true, false, "người kế nghiệp Trịnh Kiểm 1570 (TT16 長子 / DNTL 次子)"⟩,
  ⟨"DB-04", ["lc.v9.050"], false, true, "chủ thể đầu hàng Mạc 1570: lc.v9.046 (nguoiKhac) chưa nạp, ở mục mở"⟩,
  ⟨"DB-05", ["lc.v9.061", "lc.v9.063", "lc.v9.064", "lc.v9.065"], false, false, "tác nhân và cách Mạc Mậu Hợp mất 1592"⟩,
  ⟨"DB-06", ["lc.v9.067", "lc.v9.068"], true, false, "tước Nguyễn Hoàng ra Bắc 1593: 太傅端郡公 / 太尉端國公"⟩,
  ⟨"DB-07", ["lc.v9.074", "lc.v9.077", "lc.v9.080", "lc.v9.081"], false, false, "tác nhân và cách trở về 1600 (Phan Ngạn)"⟩,
  ⟨"DB-08", ["lc.v9.042"], false, true, "tên người trấn Thuận Hóa 1558 (阮演 / 阮潢): vế có 阮潢 chưa có lời chép 1558; lc.v9.040 không phải dòng này"⟩
]

/-- L-LC6. Dị bản bắt buộc: mỗi nhóm còn ít nhất một lời chép; nhóm đủ vế thì không thiếu lời chép nào
và (trừ `chiTen`) còn ít nhất hai mệnh đề khác nhau. Xóa một vế là lỗi. -/
def luatDiBanBatBuoc (ls : List LoiChep) (ds : List DiBanBatBuoc := diBanBatBuoc) : List Loi :=
  ds.flatMap fun d =>
    let co := ls.filter fun l => d.ids.contains l.ma
    let thieu := d.ids.filter fun id => !ls.any (·.ma == id)
    if co.isEmpty then [⟨s!"dbThieu:{d.ma}", s!"dị bản {d.ma}: không còn lời chép nào"⟩]
    else if d.moVe then []
    else
      (if thieu.isEmpty then [] else [⟨s!"dbThieuVe:{d.ma}", s!"dị bản {d.ma}: thiếu lời chép {thieu}"⟩]) ++
      (if d.chiTen || (co.map (·.menhDe)).eraseDups.length ≥ 2 then []
       else [⟨s!"dbMotMenhDe:{d.ma}", s!"dị bản {d.ma}: các lời chép cùng một mệnh đề, không còn hai cách nói"⟩])

/-- Mốc xác lập → lời chép neo (mỗi mốc `xacLap` trong `BangChung.mocSu`). Lời chép neo đã nạp
(`LoiChep`), kể cả mốc có vế chưa nạp (`luyThay`: 1631 còn ở mục mở). -/
def neoMocSu : List (String × List String) := [
  ("tranCaoDayBinh", ["lc.v9.001"]),
  ("macLenNgoi", ["lc.v9.012", "lc.v9.013"]),
  ("macDangDungMat", ["lc.mac.mat.1541.tt", "lc.mac.mat.1541.cm", "lc.mac.mat.1543.minh"]),
  ("tayDoHang", ["lc.v9.021", "lc.v9.022"]),
  ("nguyenKimMat", ["lc.v9.023", "lc.v9.027", "lc.v9.028"]),
  ("trungHauTron", ["lc.v9.024", "lc.v9.026"]),
  ("vanLai", ["lc.v9.029"]),
  ("trangTongMat", ["lc.v9.030"]),
  ("thanPhu1555", ["lc.v9.034"]),
  ("anhTongLen", ["lc.v9.035", "lc.v9.036"]),
  ("hoangVaoNam", ["lc.v9.039", "lc.v9.042"]),
  ("kiemMat", ["lc.v9.047", "lc.v9.048", "lc.v9.049"]),
  ("coiHangMac", ["lc.v9.050"]),
  ("anhTongMat", ["lc.v9.053", "lc.v9.054", "lc.v9.055"]),
  ("kinhDienMat", ["lc.v9.057"]),
  ("coiMat", ["lc.v9.058"]),
  ("ngocBaoMat", ["lc.v9.059"]),
  ("mauHopMat", ["lc.v9.060", "lc.v9.061", "lc.v9.062", "lc.v9.063", "lc.v9.064", "lc.v9.065"]),
  ("layThangLong", ["lc.v9.066"]),
  ("hoangRaBac", ["lc.v9.067", "lc.v9.068"]),
  ("binhAnVuong", ["lc.v9.073"]),
  ("hoangVeNam1600", ["lc.v9.074", "lc.v9.081"]),
  ("phanNganMat", ["lc.v9.079"]),
  ("hoangMat", ["lc.v9.082"]),
  ("tungMat", ["lc.v9.083"]),
  ("luyThay", ["lc.v9.084"]),
  ("duyTuMat", ["lc.v9.088"]),
  ("theTongMat", ["lc.v10.002"]),
  ("kinhTongMat", ["lc.v11.001"]),
  ("thuDoMat", ["lc.ttd.mat.1264"]),
  ("tranIchTacMat", ["lc.itt.mat.1329"])
]

def khoangNam : List Nat → Option (Nat × Nat)
  | [] => none
  | n :: rest => some (rest.foldl min n, rest.foldl max n)

/-- L-LC7. Mốc xác lập có neo: mỗi mốc có lời chép neo đã nạp; năm đầu của mốc nằm trong khoảng năm
của các lời chép neo (dị bản). Năm mốc ngoài khoảng là lỗi. -/
def luatNeoMocSu (ls : List LoiChep) (ms : List MocSu := mocSu) (neo : List (String × List String) := neoMocSu) : List Loi :=
  ms.flatMap fun m =>
    if m.tri != .xacLap then [] else
    match neo.lookup m.ma with
    | none => [⟨s!"neoMocThieu:{m.ma}", s!"mốc {m.ma} xác lập chưa có lời chép neo"⟩]
    | some ids =>
      let co := ls.filter fun l => ids.contains l.ma
      let thieu := ids.filter fun id => !ls.any (·.ma == id)
      match khoangNam (co.map (·.menhDe.nam)) with
      | none => [⟨s!"neoMocRong:{m.ma}", s!"mốc {m.ma}: không còn lời chép neo nào"⟩]
      | some (lo, hi) =>
        (if thieu.isEmpty then [] else [⟨s!"neoMocThieuLC:{m.ma}", s!"mốc {m.ma}: lời chép neo {thieu} chưa nạp"⟩]) ++
        nhungLC (lo ≤ m.tu && m.tu ≤ hi)
          ⟨s!"neoMocNam:{m.ma}", s!"mốc {m.ma}: năm {m.tu} ngoài khoảng neo {lo}–{hi}"⟩

/-- Năm sinh, năm mất của người thật chưa có lời chép: khóa theo tác giả (mục mở, nhãn
"không có nguồn, chờ tác giả"). Năm trong `persons` phải bằng khóa, nên đột biến năm bị bắt. -/
structure KhoaNam where
  ai : Person
  laSinh : Bool
  nam : Nat
  ghi : String

def khoaChoTacGia : List KhoaNam := [
  ⟨.macDangDung, true, 1483, "không có nguồn, chờ tác giả"⟩,
  ⟨.nguyenBinhKhiem, true, 1491, "không có nguồn, chờ tác giả"⟩,
  ⟨.nguyenBinhKhiem, false, 1585, "không có nguồn, chờ tác giả (mất 1585 chỉ có trong Wikipedia; mốc nbkMat là giả thuyết)"⟩,
  ⟨.nguyenKim, true, 1468, "không có nguồn, chờ tác giả"⟩,
  ⟨.nguyenUong, false, 1550, "không có nguồn, chờ tác giả (sử khuyết năm mất; mốc nguyenUongMat là giả thuyết)"⟩,
  ⟨.trinhKiem, true, 1503, "không có nguồn, chờ tác giả"⟩,
  ⟨.trinhTung, true, 1550, "không có nguồn, chờ tác giả"⟩,
  ⟨.leAnhTong, true, 1532, "không có nguồn, chờ tác giả"⟩,
  ⟨.macMauHop, true, 1560, "không có nguồn, chờ tác giả"⟩,
  ⟨.daoDuyTu, true, 1572, "không có nguồn, chờ tác giả"⟩,
  ⟨.tranIchTac, true, 1254, "không có nguồn, chờ tác giả (suy: thọ 76 tuổi mụ, mất 1329)"⟩
]

/-- Năm sinh (`laSinh`) hoặc năm mất của `p` do mệnh đề `m` chép. -/
def namCuaNguoi (m : MenhDeCK) (p : Person) (laSinh : Bool) : Option Nat :=
  match m with
  | .sinh a n => if laSinh && a == p then some n else none
  | .mat a n => if !laSinh && a == p then some n else none
  | _ => none

/-- L-LC8. Năm người thật: mỗi năm sinh, năm mất của người thật (`persons`, `coThat`) có lời chép neo
hoặc khóa chờ tác giả; năm nằm ngoài khoảng neo là lỗi; khóa thừa (không còn khớp `persons`) là lỗi. -/
def luatNeoNguoi (ls : List LoiChep) (nv : List (Life Person) := persons) (ks : List KhoaNam := khoaChoTacGia) : List Loi :=
  let theoNam (v : Life Person) (laSinh : Bool) : List Loi :=
    match (if laSinh then v.sinh else v.mat) with
    | none => []
    | some y =>
      let kind := if laSinh then "sinh" else "mất"
      match khoangNam (ls.filterMap fun l => namCuaNguoi l.menhDe v.ai laSinh) with
      | some (lo, hi) => nhungLC (lo ≤ y && y ≤ hi)
          ⟨s!"neoNam:{v.ai.ten}:{kind}", s!"{v.ai.ten}: năm {kind} {y} ngoài khoảng neo {lo}–{hi}"⟩
      | none => nhungLC (ks.any fun k => k.ai == v.ai && k.laSinh == laSinh && k.nam == y)
          ⟨s!"neoNamThieu:{v.ai.ten}:{kind}", s!"{v.ai.ten}: năm {kind} {y} không có lời chép và không có khóa chờ tác giả"⟩
  let theoNguoi := (nv.filter (·.coThat)).flatMap fun v => theoNam v true ++ theoNam v false
  let thua := ks.flatMap fun k =>
    nhungLC (nv.any fun v => v.ai == k.ai && (if k.laSinh then v.sinh else v.mat) == some k.nam)
      ⟨s!"neoKhoaThua:{k.ai.ten}", s!"khóa {k.ai.ten} {k.nam} không khớp NhanVat"⟩
  theoNguoi ++ thua

/-- Thống kê neo (không phải luật): năm có neo / năm tổng; người thật có năm đều neo / người có năm. -/
def thongKeNeo (ls : List LoiChep) (nv : List (Life Person) := persons) : Nat × Nat × Nat × Nat :=
  let ngs := nv.filter (·.coThat)
  let cacNam := ngs.flatMap fun v =>
    ([(true, v.sinh), (false, v.mat)].filterMap fun (b, y?) => y?.map fun y => (v.ai, b, y))
  let coNeo := cacNam.filter fun (p, b, _) => (ls.filterMap fun l => namCuaNguoi l.menhDe p b).length > 0
  let nguoiCoNam := (cacNam.map (·.1)).eraseDups
  let nguoiDuNeo := nguoiCoNam.filter fun p => cacNam.all fun (q, b, _) => q != p || (ls.filterMap fun l => namCuaNguoi l.menhDe p b).length > 0
  (coNeo.length, cacNam.length, nguoiDuNeo.length, nguoiCoNam.length)

/-! ## Ví dụ kiểm (chạy khi build) -/

def bgMau (ma van : String) (kieu : String) (nam : Option Int) : BanGhi :=
  { ma, nguon := "toan-thu", tep := "t", dong := 1, namTu := nam, namDen := nam, kieuMuc := kieu,
    tang := .loiViet, van, sha1 := "0000000000000000000000000000000000000000", dinhViet := 0,
    namNguon := "tu_co", loai := "noi_dung" }

def lcMau : LoiChep := lc "x" "toan-thu" "bg1" "封弟益稷為昭國王" (.phong Person.tranIchTac "Chiêu Quốc vương" 1267) 1267 1267 .viet

example : (luatLoiChepCauTruc [lcMau]).isEmpty = true := by native_decide
example : (luatLoiChepCauTruc [{ lcMau with trich := "益稷" }]).isEmpty = false := by native_decide
example : (luatLoiChepCauTruc [{ lcMau with namTu := 1300, namDen := 1300 }]).isEmpty = false := by native_decide
example : (luatLoiChepCauTruc [{ lcMau with namTu := 1260, namDen := 1270, menhDe := .phong Person.tranIchTac "x" 1300 }]).isEmpty = false := by native_decide
example : (luatLoiChepCauTruc [{ lcMau with namSua := some ⟨1267, "", ""⟩ }]).isEmpty = false := by native_decide
example : (luatLoiChepCauTruc [lcMau, lcMau]).isEmpty = false := by native_decide

example : (luatLoiChepTho [lcMau] #[bgMau "bg1" "封弟益稷為昭國王" "tt" (some 1267)]).isEmpty = true := by native_decide
example : (luatLoiChepTho [lcMau] #[]).isEmpty = false := by native_decide
example : (luatLoiChepTho [lcMau] #[bgMau "bg1" "封弟益稷為昭國王" "tt" (some 1300)]).isEmpty = false := by native_decide
example : (luatLoiChepTho [lcMau] #[bgMau "bg1" "封弟益稷為昭國王" "tt" (some 1267)]).isEmpty = true := by native_decide
example : (luatLoiChepTho [lcMau] #[bgMau "bg1" "一個句子khác" "tt" (some 1267)]).isEmpty = false := by native_decide
example : (luatLoiChepTho [lcMau] #[bgMau "bg1" "封弟益稷為昭國王" "nienHieu" (some 971)]).isEmpty = false := by native_decide
example : (luatLoiChepTho [{ lcMau with namSua := some ⟨1267, "封弟益稷", "thử"⟩ }]
    #[bgMau "bg1" "封弟益稷為昭國王" "nienHieu" (some 971)]).isEmpty = true := by native_decide
example : (luatLoiChepTho [{ lcMau with namSua := some ⟨1267, "不有", "thử"⟩ }]
    #[bgMau "bg1" "封弟益稷為昭國王" "nienHieu" (some 971)]).isEmpty = false := by native_decide

example : (dibanCua [lcMau, { lcMau with ma := "y" }]).isEmpty = true := by native_decide
example : (dibanCua [lcMau, { lcMau with ma := "y", menhDe := .phong Person.tranIchTac "Chiêu Quốc vương" 1268 }]).length = 1 := by native_decide
example : (dibanCua [lcMau, { lcMau with ma := "y", menhDe := .phong Person.tranIchTac "An Nam quốc vương" 1268 }]).isEmpty = true := by native_decide

def mocPhong1267 : MocLC := ⟨"m", .phong Person.tranIchTac "Chiêu Quốc vương" 1267, .xacLap, none, ""⟩
def lcPhong1268 : LoiChep := { lcMau with ma := "y", menhDe := .phong Person.tranIchTac "Chiêu Quốc vương" 1268 }

example : (luatMocLC [lcMau] [mocPhong1267]).isEmpty = true := by native_decide
example : (luatMocLC [lcMau] [{ mocPhong1267 with menhDe := .phong Person.tranIchTac "Chiêu Quốc vương" 1300 }]).isEmpty = false := by native_decide
-- dị bản xác lập mà không chọn: lỗi
example : (luatMocLC [lcMau, lcPhong1268] [mocPhong1267]).isEmpty = false := by native_decide
-- dị bản, giả thuyết: không đòi chọn
example : (luatMocLC [lcMau, lcPhong1268] [{ mocPhong1267 with tri := .giaThuyet }]).isEmpty = true := by native_decide
-- dị bản, chọn đúng lời chép có lý do: đạt
example : (luatMocLC [lcMau, lcPhong1268] [{ mocPhong1267 with chon := some "x", lyDo := "lý" }]).isEmpty = true := by native_decide
-- chọn lời chép không tồn tại: lỗi
example : (luatMocLC [lcMau, lcPhong1268] [{ mocPhong1267 with chon := some "bg1", lyDo := "lý" }]).isEmpty = false := by native_decide
-- chọn đúng nhưng thiếu lý do: lỗi
example : (luatMocLC [lcMau, lcPhong1268] [{ mocPhong1267 with chon := some "x" }]).isEmpty = false := by native_decide
-- xác lập mà người đã mất trước năm mệnh đề: lỗi
example : (luatMocLC [{ lcMau with menhDe := .phong Person.tranIchTac "Chiêu Quốc vương" 1400 }]
    [⟨"m", .phong Person.tranIchTac "Chiêu Quốc vương" 1400, .xacLap, none, ""⟩]).isEmpty = false := by native_decide

-- Dữ liệu thật không kiểm ở đây: `kiemtra` (Main) chạy các luật trên dữ liệu thật và in lỗi,
-- để một sửa đổi sai không làm `lake build` dừng trước khi có báo cáo.

end DaiViet
