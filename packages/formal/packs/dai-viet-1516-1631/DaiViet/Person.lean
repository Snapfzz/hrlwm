import Hrlwm.Rules
import Hrlwm.Life
/-!
# Đại Việt 1516–1631 · Người thật

Kiểu `Person` liệt kê người thật có mặt trong dữ liệu của gói; `persons` ghi năm sinh, năm mất của từng
người, lấy từ sử liệu trong `packs/dai-viet-1516-1631/sources/`. Không có người hư cấu ở đây: sách
mở rộng gói bằng kiểu người của riêng nó, bọc `Person` (xem `governances/docs/book-integration.md`).

Năm là năm dương lịch của năm âm lịch tương ứng (năm Đinh Hợi = 1527). Tuổi tính theo kiểu tây.
`none` nghĩa là sử không chép năm ấy. Người thật thiếu năm sinh phải khai `hienTu`, thiếu năm mất phải
khai `hienDen` (luật `Hrlwm.Life.luatKhoangSong`), để không "sống mãi" trong mô hình.
Quy ước khi không có gì chặt hơn: `hienTu` = năm sớm nhất nguồn chép trừ 70, hoặc năm sinh của cha cộng 15;
`hienDen` = năm muộn nhất nguồn chép cộng 20. Các khoảng này là quy ước của mô hình, không phải phát biểu của sử.
-/
namespace DaiViet
open Hrlwm

/-- Người thật trong dữ liệu của gói. -/
inductive Person where
  | tranCao | macDangDung | nguyenBinhKhiem | nguyenKim | nguyenUong | nguyenHoang
  | tranIchTac | baY | leTac
  | trinhKiem | ngocBao | trinhCoi | trinhTung | trungHauHau | macKinhDien
  | leAnhTong | macMauHop | phanNgan | daoDuyTu | tongDucVi
  -- vòng 9: người từ lời chép (packs/dai-viet-1516-1631/chronicles/proposal-v9.tsv); chưa có trong NhanVat
  | leTrangTong | leDuyTan | vuChan
  -- vòng 10: Lê Thế Tông (Duy Đàm 維潭), tách khỏi Lê Duy Tân (維新, Lê Kính Tông) theo TT17 dòng 11, 677
  | leTheTong
  -- vòng 11: Trần Thủ Độ (陳守度), theo yêu cầu của sách (gia phả nhân vật hư cấu); nguồn Cương mục
  | tranThuDo
  deriving DecidableEq, Repr, Inhabited

def Person.ten : Person → String
  | .tranCao => "Trần Cảo"
  | .macDangDung => "Mạc Đăng Dung"
  | .nguyenBinhKhiem => "Nguyễn Bỉnh Khiêm"
  | .nguyenKim => "Nguyễn Kim"
  | .nguyenUong => "Nguyễn Uông"
  | .nguyenHoang => "Nguyễn Hoàng"
  | .trinhKiem => "Trịnh Kiểm"
  | .ngocBao => "Ngọc Bảo"
  | .trinhCoi => "Trịnh Cối"
  | .trinhTung => "Trịnh Tùng"
  | .trungHauHau => "Trung Hậu hầu"
  | .macKinhDien => "Mạc Kính Điển"
  | .leAnhTong => "Lê Anh Tông"
  | .macMauHop => "Mạc Mậu Hợp"
  | .phanNgan => "Phan Ngạn"
  | .daoDuyTu => "Đào Duy Từ"
  | .tongDucVi => "Tống Đức Vị"
  | .tranIchTac => "Trần Ích Tắc"
  | .baY => "Bá Ý"
  | .leTac => "Lê Tắc"
  | .leTrangTong => "Lê Trang Tông"
  | .leDuyTan => "Lê Duy Tân"
  | .vuChan => "Vũ Chân"
  | .leTheTong => "Lê Thế Tông"
  | .tranThuDo => "Trần Thủ Độ"

instance : ToString Person := ⟨Person.ten⟩

/-- Khoảng sống của người thật: `Hrlwm.Life Person`. -/
def persons : List (Life Person) := [
  { ai := .tranCao,         sinh := none,      mat := none,      coThat := true, ghi := "TT15 (1516): 陳暠 chạy về 諒源, biệt tích; \"đi tu\" là suy, Toàn thư TT15 không chép 削髮爲僧 (qd-v01-11). Khoảng: nguồn chép 1516",
    hienTu := some 1445, hienDen := some 1536 },
  { ai := .macDangDung,     sinh := some 1483, mat := some 1541, coThat := true },
  { ai := .nguyenBinhKhiem, sinh := some 1491, mat := some 1585, coThat := true },
  { ai := .nguyenKim,       sinh := some 1468, mat := some 1545, coThat := true, ghi := "mất 20/5 Ất Tỵ" },
  { ai := .nguyenUong,      sinh := none,      mat := some 1550, coThat := true, ghi := "1550 là năm đặt trong truyện. Liệt truyện tiền biên II khuyết năm mất. Khoảng: cha Nguyễn Kim sinh 1468",
    hienTu := some 1483 },
  { ai := .nguyenHoang,     sinh := some 1525, mat := some 1613, coThat := true },
  { ai := .trinhKiem,       sinh := some 1503, mat := some 1570, coThat := true, ghi := "mất 18/2 Canh Ngọ" },
  { ai := .ngocBao,         sinh := none,      mat := some 1586, coThat := true,
    ghi := "DNLT q.2: mùa thu Bính Tuất 1586, cung Trịnh cháy, bà mất. Khoảng: cha Nguyễn Kim sinh 1468; chồng Trịnh Kiểm mất 1570",
    hienTu := some 1483 },
  { ai := .trinhCoi,        sinh := none,      mat := some 1584, coThat := true, ghi := "TT17: mất ở đất Mạc. Khoảng: cha Trịnh Kiểm sinh 1503",
    hienTu := some 1518 },
  { ai := .trinhTung,       sinh := some 1550, mat := some 1623, coThat := true },
  { ai := .trungHauHau,     sinh := none,      mat := none,      coThat := true, ghi := "sau 1545 sử không nhắc. Khoảng: nguồn chép 1543–1545",
    hienTu := some 1473, hienDen := some 1565 },
  { ai := .macKinhDien,     sinh := none,      mat := some 1580, coThat := true,
    ghi := "Khoảng: nguồn sớm nhất trong mô hình 1555", hienTu := some 1485 },
  { ai := .leAnhTong,       sinh := some 1532, mat := some 1573, coThat := true },
  { ai := .leTheTong,       sinh := some 1567, mat := some 1599, coThat := true,
    ghi := "Lê Thế Tông, húy 維潭, 英宗第五子 (TT17 dòng 11); sinh 正治十年 = 1567 (dòng 13); lên ngôi 1573 (dòng 15–17); 帝崩 năm 己亥 1599 (dòng 638, 675)" },
  { ai := .macMauHop,       sinh := some 1560, mat := some 1592, coThat := true, ghi := "bị bắt, chém cuối năm Nhâm Thìn" },
  { ai := .phanNgan,        sinh := none,      mat := some 1600, coThat := true,
    ghi := "Khoảng: nguồn chép 1600", hienTu := some 1530 },
  { ai := .daoDuyTu,        sinh := some 1572, mat := some 1634, coThat := true },
  { ai := .tongDucVi,       sinh := none,      mat := none,      coThat := true,
    ghi := "TT17: theo Trịnh Tùng, ngầm bức Lê Anh Tông năm 1573. Khoảng: chỉ có năm 1573 trong nguồn",
    hienTu := some 1573, hienDen := some 1573 },
  { ai := .tranIchTac,      sinh := some 1254, mat := some 1329, coThat := true,
    ghi := "Sinh 1254 là suy: thọ 76 tuổi mụ, mất 1329 (kanripo KR2i0020.txt:3159). Không có năm sinh trong nguồn. Tước: Chiêu Quốc vương 1267, An Nam quốc vương 1285/1286 (dị bản)" },
  { ai := .baY,             sinh := none,      mat := none,      coThat := true,
    ghi := "Con trưởng Trần Ích Tắc (kanripo KR2i0020.txt:3140). hienTu = năm đầu có mặt trong nguồn; hienDen = năm muộn nhất có mặt + 20 (quy ước)",
    hienTu := some 1286, hienDen := some 1306 },
  { ai := .leTac,           sinh := none,      mat := none,      coThat := true,
    ghi := "黎崱, tác giả An Nam chí lược. Có mặt từ 1285 (toan-thu 632) đến 1307 (KR2i0020.txt:3151); mất không rõ. hienDen = 1307 + 20 (quy ước)",
    hienTu := some 1285, hienDen := some 1327 },
  -- vòng 11: ba người vòng 9 chưa có khoảng sống (thieuKhoangSong); năm và dòng tra trong kho nguồn của gói
  { ai := .leTrangTong,     sinh := none,      mat := some 1548, coThat := true,
    ghi := "húy 寧 (又 㫬). Mất 戊申 1548: TT16 dòng 147 「帝崩…廟號莊宗」, CM27 dòng 349. Không có năm sinh; TT16 dòng 11 「壽三十四歳」 nên hienTu = 1548 − 34 = 1514 (suy từ tuổi thọ)",
    hienTu := some 1514 },
  { ai := .leDuyTan,        sinh := none,      mat := some 1619, coThat := true,
    ghi := "húy 維新, Kính Tông, con thứ Thế Tông (TT18 dòng 12 「壽三十二」). Lên ngôi 1599 (TT17 dòng 677). Mất 己未 1619 tháng 5: TT18 dòng 241, CM31 dòng 193. Không có năm sinh; hienTu = 1619 − 32 = 1587 (suy từ tuổi thọ)",
    hienTu := some 1587 },
  { ai := .vuChan,         sinh := none,      mat := none,      coThat := true,
    ghi := "武眞 Vũ Chân (眞 đọc là Chân; trước pack 0.1.1 ghi nhầm là Vũ Trinh), 順化憲察副使, quê 眞天祿平浪上社: TT18 dòng 374, năm 辛未 1631 (dòng 368). Chỉ có mặt năm 1631. Không có năm sinh/mất trong kho; theo quy ước của gói: hienTu = năm đầu có mặt trong nguồn (1631), hienDen = năm muộn nhất + 20 (1651); 「凡十八年」 cho thấy đã ở Thuận Hóa từ khoảng 1613 (suy, không đưa vào khoảng)",
    hienTu := some 1631, hienDen := some 1651 },
  { ai := .tranThuDo,       sinh := none,      mat := some 1264, coThat := true,
    ghi := "陳守度. Có mặt từ 甲申 1224, làm 殿前指揮使 (CM chính biên q.5 dòng 595); mất 甲子 1264 tháng giêng (CM q.7 dòng 69). Năm sinh không có trong kho nguồn; hienTu = năm đầu có mặt (quy ước của gói)",
    hienTu := some 1224 }
]

/-- Mọi người thật của kiểu `Person` (sinh từ `Person.ofNat`, nên người mới thêm vào kiểu tự có ở đây). -/
def Person.all : List Person := ((List.range 256).map Person.ofNat).eraseDups

/-- Luật: người thật nào của kiểu `Person` cũng phải có một dòng trong `persons` (không "sống mãi" vì quên khai). -/
def luatCoKhoangSong (ds : List (Life Person) := persons) : List Hrlwm.Loi :=
  Person.all.filterMap fun p =>
    if ds.any (·.ai == p) then none
    else some ⟨s!"thieuKhoangSong:{p}", s!"{p}: người thật chưa có dòng trong persons"⟩

example : (luatCoKhoangSong []).length = Person.all.length := by native_decide
example : luatCoKhoangSong = [] := by native_decide

end DaiViet
