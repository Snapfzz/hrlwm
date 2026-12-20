/-!
# HRLWM · Khung luật: lỗi và phát hiện

Kiểu `Loi` (mã `ma` + nội dung) mà mọi luật trả về, `nhung` để dựng một lỗi có điều kiện, và `PhatHien`
(phát hiện của soát văn: lỗi hay cảnh báo). Không phụ thuộc dữ liệu của cuốn sách nào.
-/
namespace Hrlwm

/-- Một lỗi logic. `ma` dùng để đối chiếu với danh sách chờ tác giả quyết. -/
structure Loi where
  ma : String
  noiDung : String
  deriving Repr, BEq

/-- Trả `[]` khi `b` đúng, ngược lại `[l]` (dựng danh sách lỗi cho một luật một dòng). -/
def nhung (b : Bool) (l : Loi) : List Loi := if b then [] else [l]

/-- Một phát hiện của soát văn: loại (`van` hoặc `vanHoa`), là lỗi hay cảnh báo, và thông điệp. -/
structure PhatHien where
  loai : String
  err : Bool
  msg : String

end Hrlwm
