import DaiViet.Report
/-!
# `check` của gói Đại Việt 1516–1631 (thân chương trình)

Tách khỏi `Check.lean` để một package khác (bản đo của hrlwm) dựng được cùng chương trình mà không chép luật.
Tùy chọn: `--data <thư mục>` đổi thư mục dữ liệu của gói (kết thúc bằng `/`); `--ban-ghi <tệp>` thay tệp tầng thô.
-/
namespace DaiViet
open Hrlwm
open Hrlwm.TangTho

/-- Tùy chọn dòng lệnh của `check`: thư mục dữ liệu (`--data`) và tệp tầng thô thay thế (`--ban-ghi`, thử lỗi trên bản sao). -/
def phanTichTuyChon : List String → Goc → Option String → Goc × Option String
  | "--data" :: p :: r, g, b => phanTichTuyChon r { g with data := p } b
  | "--ban-ghi" :: p :: r, g, _ => phanTichTuyChon r g (some p)
  | _ :: r, g, b => phanTichTuyChon r g b
  | [], g, b => (g, b)

/-- Chương trình `check` của gói, cho một `Goc` mặc định. Chương trình của gói (`Check.lean`) và của bản đo
(`benchmarks/evals/historical/pack-world`) gọi đúng hàm này. -/
def chayKiemGoi (args : List String) (macDinh : Goc) : IO UInt32 := do
  let (g, banGhi?) := phanTichTuyChon args macDinh none
  let (tho, kq?) ← inTangTho (banGhi?.getD g.banGhi) g.nguon
  if let some kq := kq? then
    IO.println "== Sổ cái theo tầng (không cộng chéo giữa các tầng) =="
    inSoCaiTho kq
  let (doiChieu, _) ← inDoiChieu g
  let (niLoi, _, _) ← inNienHieu g
  IO.println "== Lịch tháng (bảng tháng nhuận, dòng nguồn) =="
  let (lichLoi, nNamNguon) ← inLichTsv g
  IO.println s!"  bảng tháng nhuận: 77 năm 1525–1601, {nNamNguon} năm có nguồn, {77 - nNamNguon} chưa biết (không suy bằng lịch Trung Hoa)"
  let rs : Array BanGhi := match kq? with
    | some kq => kq.daKiem
    | none => #[]
  let loChep ← inLoiChep rs
  let tuKiemLoi ← tuKiem g
  IO.println "== Khoảng sống người thật (Hrlwm.Life.luatKhoangSong trên persons) =="
  let ksLoi := Hrlwm.Life.luatKhoangSong persons ++ luatCoKhoangSong ++ luatMatCoMoc persons mocSu
  for l in ksLoi do IO.println s!"  [LỖI] {l.ma}: {l.noiDung}"
  IO.println s!"  {persons.length} người, {ksLoi.length} lỗi"
  let nhom : List (String × Nat) := [("tầng thô", tho), ("đối chiếu", doiChieu), ("niên hiệu nguồn", niLoi),
    ("lịch tháng", lichLoi), ("lời chép", loChep), ("khoảng sống", ksLoi.length), ("tự kiểm", tuKiemLoi)]
  let tong := tongNhom nhom
  IO.println s!"TỔNG: {tong} lỗi (tầng thô {tho}, đối chiếu {doiChieu}, niên hiệu nguồn {niLoi}, lịch tháng {lichLoi}, lời chép {loChep}, khoảng sống {ksLoi.length}, tự kiểm {tuKiemLoi})"
  -- Tổng tham số sổ cái: tầng loiViet + khuVuc (đã khử trùng) + 4 tham số mỗi lời chép (như Report.lean)
  let thamSoSoCai := match kq? with
    | some kq => kq.loiViet.thamSo + kq.khuVuc.thamSo + 4 * loiChep.length
    | none => 0
  IO.println s!"Ledger total: {thamSoSoCai} parameters"
  return maThoatTong tong

end DaiViet
