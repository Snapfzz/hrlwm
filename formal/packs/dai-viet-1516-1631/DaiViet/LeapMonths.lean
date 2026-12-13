import Hrlwm.Rules
import Hrlwm.Calendar
/-!
# Đại Việt 1516–1631 · Tháng nhuận có nguồn

Bảng năm có tháng nhuận đã có nguồn (`thangNhuanBang`), phải bằng `calendar/leap-months.tsv`; tệp phủ đúng
77 năm 1525–1601, năm chưa có nguồn là "chưa biết" và không suy bằng lịch Trung Hoa. Máy lịch dùng chung nằm ở
`Hrlwm.EraNames` và `Hrlwm.Calendar`.
-/
namespace DaiViet
open Hrlwm

/-- Bảng năm có tháng nhuận đã có nguồn. Phải bằng `thang-nhuan.tsv` (dòng không phải `chưa biết`). -/
def thangNhuanBang : List ThangNhuanDong := [
  { nam := 1539, thang := 7, tep := "minh-su-ban-ky-17/_goc.txt", dong := 10, hieu := "嘉靖", khung := "嘉靖十八年", cum := "閏七月" },
  { nam := 1540, thang := 3, tep := "kanripo/KR2a0038.txt", dong := 1079, hieu := "嘉靖", khung := "十九年春正月", cum := "閏三月" },
  { nam := 1557, thang := 7, tep := "toan-thu/本紀卷之十六.txt", dong := 225, hieu := "", khung := "[1557]", cum := "閏七月" },
  { nam := 1591, thang := 3, tep := "toan-thu/本紀卷之十七.txt", dong := 297, hieu := "", khung := "[1591]", cum := "閏三月" },
  { nam := 1593, thang := 11, tep := "toan-thu/本紀卷之十七.txt", dong := 363, hieu := "", khung := "[1593]", cum := "閏十一月" }
]

/-- Bảng `thangNhuanBang` phải bằng `thang-nhuan.tsv` đã đọc lúc chạy. Trả dòng báo lỗi (rỗng nếu khớp). -/
def soSanhLichTsv (t : String) : List String :=
  let doc := thangNhuanTuTsv (lichTuTsv t)
  if doc == thangNhuanBang then [] else
  [s!"bảng thangNhuanBang lệch thang-nhuan.tsv: {doc.length} năm có nguồn trong tệp, {thangNhuanBang.length} trong bảng"]

/-- Tệp phủ đúng 77 năm 1525–1601, mỗi năm đúng một dòng; tháng có nguồn trong 1–12; dòng có nguồn có tệp và dòng;
dòng `chưa biết` (không có tháng) không mang nguồn nào (tệp, dòng, khung, cụm để trống hoặc 0). -/
def luatLichTsv (ds : List DongLichTsv) : List Loi :=
  let phu := (List.range 77).all fun i => (ds.filter (·.nam == 1525 + i)).length == 1
  (if ds.length == 77 && phu then [] else
    [⟨"lichTsv:phu", s!"thang-nhuan.tsv phải có đúng một dòng mỗi năm 1525–1601 (có {ds.length} dòng)"⟩]) ++
  ds.flatMap fun d => match d.thang with
    | none =>
      if d.tep == "" && d.dong == 0 && d.khung == "" && d.cum == "" then []
      else [⟨s!"lichTsv:{d.nam}", s!"năm {d.nam} chưa biết tháng nhuận nhưng dòng có nguồn (tệp, dòng, khung hoặc cụm)"⟩]
    | some t =>
      if 1 ≤ t && t ≤ 12 && d.tep != "" && d.dong > 0 then []
      else [⟨s!"lichTsv:{d.nam}", s!"năm {d.nam}: tháng nhuận {t} ngoài 1–12, hoặc thiếu tệp, dòng"⟩]

end DaiViet
