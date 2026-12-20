/-!
# HRLWM · Khoảng trống theo thời gian (`KhoangLich`)

Khoảng trống là chỗ sử không chép, và vì vậy chỗ hư cấu có thể đặt vào. Có bốn loại:

* `imLang`: sử im lặng. Việc không được chép, không có lý do đặc biệt.
* `matMat`: văn bản hoặc nhân chứng đã mất (gia phả, thư, bút ký thất truyền).
* `kiengHuy`: sử kiêng nên không chép. Phải có căn cứ cho thấy vì sao.
* `xungDot`: các nguồn chép khác nhau, và chưa rõ bản nào đúng.

Mỗi khoảng có khoảng năm (`tu`–`den`), phạm vi người (`pham`) và căn cứ (`canCu`, dẫn tệp:dòng).

Khoảng trống này là khoảng năm có loại và phạm vi, dùng cho thực tại riêng tư (luật nằm ở instance). Nó khác
khoảng trống "chỗ hư cấu chen giữa hai mốc của một sự kiện" mà instance có thể khai riêng.
Kiểu người `P` do instance cung cấp: `KhoangLich P`.
-/
namespace Hrlwm

inductive LoaiKhoang where
  | imLang | matMat | kiengHuy | xungDot
  deriving Repr, DecidableEq

structure KhoangLich (P : Type) where
  ma : String
  loai : LoaiKhoang
  tu : Nat
  den : Nat
  pham : List P
  canCu : String
  /-- Việc tác giả phải làm với khoảng này; rỗng nếu không cần. -/
  mucMo : String := ""
  deriving Repr

end Hrlwm
