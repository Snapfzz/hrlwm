import DaiViet
/-!
# `lake exe check` của gói Đại Việt 1516–1631

Chạy các luật của gói trên dữ liệu của gói (`packs/dai-viet-1516-1631/`): tầng thô, đối chiếu câu trích,
niên hiệu với nguồn, bảng tháng nhuận, tầng lời chép, khoảng sống người thật, tự kiểm các luật đọc tệp.
Mã thoát 1 khi `TỔNG` lớn hơn 0.

Đường dẫn mặc định tính từ thư mục `packages/formal/packs/dai-viet-1516-1631/` (chạy `lake exe check` ở đó).
`--data <thư mục>` đổi thư mục dữ liệu của gói (kết thúc bằng `/`).
-/
open DaiViet
open Hrlwm
open Hrlwm.TangTho

def main (args : List String) : IO UInt32 :=
  chayKiemGoi args { data := "../../../../packs/dai-viet-1516-1631/", pv := "counterexamples/" }
