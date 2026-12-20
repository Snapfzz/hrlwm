import Hrlwm.EraNames
/-!
# HRLWM · Cổng kiểm (N9)

Các quyết định của cổng `kiemtra` (`Main.lean`) gom về đây để có định lý phản ví dụ, thay vì nằm
trong thân `IO`. Mỗi hàm trả quyết định mà Main in hoặc dùng làm mã thoát:

* `dongGioiHan`: in tối đa `gioiHan` dòng, dòng cuối ghi số còn lại (ngưỡng 50 lỗi, 50 cảnh báo);
* `loiVanHoaSo`: thiếu tệp văn hóa thì cộng một lỗi (không đọc được thì không im lặng);
* `maThoatTong`: mã thoát 1 khi TỔNG khác 0, 0 khi bằng 0;
* `ketThucMuc`: nhãn "đạt mọi luật" chỉ khi không có lỗi;
* `kiemNienHieuDat`: niên hiệu đạt khi cụm có trong nguồn dưới năm bắt đầu.
-/
namespace Hrlwm

/-- In tối đa `gioiHan` dòng, mỗi dòng có tiền tố `tien`. Nếu còn dòng dư, thêm dòng "... và N `loai` nữa". -/
def dongGioiHan (tien : String) (gioiHan : Nat) (loai : String) (xs : List String) : List String :=
  (xs.take gioiHan).map (tien ++ ·) ++
    (if xs.length > gioiHan then [s!"{tien}... và {xs.length - gioiHan} {loai} nữa"] else [])

/-- Thiếu tệp văn hóa (có thông báo lỗi đọc) thì cộng một lỗi. -/
def loiVanHoaSo {α : Type} (loiDoc : Option α) : Nat := if loiDoc.isSome then 1 else 0

/-- Mã thoát của `kiemtra`: 0 khi TỔNG bằng 0, 1 khi có lỗi. -/
def maThoatTong (tong : Nat) : UInt32 := if tong == 0 then 0 else 1

/-- Nhãn kết thúc một mục: "đạt mọi luật" khi không có lỗi, không thì số lỗi. -/
def ketThucMuc {α : Type} (loi : List α) : String :=
  if loi.isEmpty then "đạt mọi luật" else s!"{loi.length} lỗi"

/-- Niên hiệu đạt khi cụm của nó có trong nguồn dưới năm bắt đầu. -/
def kiemNienHieuDat (nd : String) (nh : NienHieu) : Bool := kiemCumTrongNguon nd nh


/-- Tổng số lỗi của các nhóm. -/
def tongNhom (nhom : List (String × Nat)) : Nat := nhom.foldl (fun a p => a + p.2) 0

/-- Mã thoát của chương trình kiểm: 0 khi tổng bằng 0, 1 khi có lỗi. -/
def maThoat (nhom : List (String × Nat)) : UInt32 := if tongNhom nhom == 0 then 0 else 1

/-- Tên nhóm mà chương trình phải đưa vào TỔNG đúng bằng danh sách `mong` (đủ, đúng thứ tự). -/
def congTenKhopVoi (mong ten : List String) : Bool := ten == mong

end Hrlwm
