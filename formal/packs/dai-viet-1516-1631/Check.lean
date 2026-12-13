import DaiViet
/-!
# `lake exe check` của gói Đại Việt 1516–1631

Chạy các luật của gói trên dữ liệu của gói (`packs/dai-viet-1516-1631/`): tầng thô, đối chiếu câu trích,
niên hiệu với nguồn, bảng tháng nhuận, tầng lời chép, khoảng sống người thật, tự kiểm các luật đọc tệp.
Mã thoát 1 khi `TỔNG` lớn hơn 0.

Đường dẫn mặc định tính từ thư mục `formal/packs/dai-viet-1516-1631/` (chạy `lake exe check` ở đó).
`--data <thư mục>` đổi thư mục dữ liệu của gói (kết thúc bằng `/`).
-/
open DaiViet
open Hrlwm
open Hrlwm.TangTho

def phanTichDuong : List String → String → String
  | "--data" :: p :: r, _ => phanTichDuong r p
  | _ :: r, d => phanTichDuong r d
  | [], d => d

def main (args : List String) : IO UInt32 := do
  let data := phanTichDuong args "../../../packs/dai-viet-1516-1631/"
  let g : Goc := { data := data, pv := "counterexamples/" }
  let (tho, kq?) ← inTangTho g.banGhi g.nguon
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
