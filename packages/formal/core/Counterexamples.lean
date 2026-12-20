import Hrlwm.Life
import Hrlwm.Gate
import Hrlwm.Calendar
import Hrlwm.CanChi
/-!
# Phản ví dụ của luật core (`lake build` chạy khi build)

Mỗi luật Boolean của core chưa có ví dụ ở mô-đun của nó được thử ở đây: luật khoảng sống (`Life`),
cổng kiểm (`Gate`), tháng nhuận và niên hiệu đổi giữa năm (`Calendar`), can chi ngược (`CanChi`).
Một ví dụ "phải bắt" khẳng định luật báo đúng mã lỗi; một "gần đúng" khẳng định dữ liệu hợp lệ không bị báo.
-/
namespace HrlwmCounterexamples
open Hrlwm

/-- Kiểu người giả để thử `Life`. -/
inductive TP | a | b
  deriving DecidableEq

instance : ToString TP := ⟨fun | .a => "a" | .b => "b"⟩

private def vA (sinh mat : Option Nat) (coThat : Bool := true) (hienTu hienDen : Option Nat := none) : Life TP :=
  { ai := .a, sinh, mat, coThat, hienTu, hienDen }

/-! ## Khoảng sống (`Life.luatKhoangSong`) -/

-- Người thật thiếu năm sinh, chưa khai hienTu: phải bắt.
example : (Life.luatKhoangSong [vA none (some 1600)]).map (·.ma) = ["thieuHienTu:a"] := by native_decide
-- Gần đúng: khai hienTu thì không báo.
example : Life.luatKhoangSong [vA none (some 1600) true (some 1500)] = [] := by native_decide
-- Người thật thiếu năm mất, chưa khai hienDen: phải bắt.
example : (Life.luatKhoangSong [vA (some 1500) none]).map (·.ma) = ["thieuHienDen:a"] := by native_decide
-- Đã có năm sinh mà vẫn khai hienTu: phải bắt (khai thừa).
example : (Life.luatKhoangSong [vA (some 1500) (some 1600) true (some 1490)]).map (·.ma) = ["thuaHienTu:a"] := by native_decide
-- Đã có năm mất mà vẫn khai hienDen: phải bắt.
example : (Life.luatKhoangSong [vA (some 1500) (some 1600) true none (some 1620)]).map (·.ma) = ["thuaHienDen:a"] := by native_decide
-- Khoảng ngược (sinh sau mất): phải bắt.
example : (Life.luatKhoangSong [vA (some 1600) (some 1500)]).map (·.ma) = ["khoangNguoc:a"] := by native_decide
-- Khoảng ngược lấy từ hienTu/hienDen khi thiếu năm: phải bắt.
example : (Life.luatKhoangSong [vA none none false (some 1600) (some 1500)]).map (·.ma) = ["khoangNguoc:a"] := by native_decide
-- Gần đúng: không phải người thật, không có năm nào, không khai gì: không báo.
example : Life.luatKhoangSong [vA none none false] = [] := by native_decide
-- Gần đúng: năm sinh và năm mất đủ, không thừa, không ngược: không báo.
example : Life.luatKhoangSong [vA (some 1500) (some 1600)] = [] := by native_decide
-- Phép tra: năm mất vẫn tính là còn sống; năm sau năm mất thì không.
example : Life.songLuc TP.a 1600 [vA (some 1500) (some 1600)] = true := by native_decide
example : Life.songLuc TP.a 1601 [vA (some 1500) (some 1600)] = false := by native_decide
-- Phép tra khi thiếu năm: dùng khoảng khai hienTu/hienDen.
example : Life.songLuc TP.a 1510 [vA none none true (some 1500) (some 1520)] = true := by native_decide
example : Life.songLuc TP.a 1530 [vA none none true (some 1500) (some 1520)] = false := by native_decide
-- Tuổi: năm trừ năm sinh; thiếu năm sinh thì không có tuổi.
example : Life.tuoi TP.a 1527 [vA (some 1500) none] = some 27 := by native_decide
example : Life.tuoi TP.a 1527 [vA none none] = none := by native_decide

/-! ## Cổng kiểm (`Gate`) -/

-- Dòng dư: in tối đa 2 dòng, dòng cuối ghi số còn lại (phải bắt: báo đủ 3 mục).
example : dongGioiHan "" 2 "lỗi" ["a", "b", "c"] = ["a", "b", "... và 1 lỗi nữa"] := by native_decide
-- Gần đúng: đủ trong giới hạn thì không có dòng dư.
example : dongGioiHan "" 2 "lỗi" ["a", "b"] = ["a", "b"] := by native_decide
-- Mã thoát: có lỗi thì 1, không lỗi thì 0.
example : maThoatTong 3 = 1 := by native_decide
example : maThoatTong 0 = 0 := by native_decide
-- Nhãn kết thúc mục: có lỗi thì không được ghi "đạt mọi luật".
example : ketThucMuc [1] = "1 lỗi" := by native_decide
example : ketThucMuc ([] : List Nat) = "đạt mọi luật" := by native_decide
-- Niên hiệu bắt đầu 1530 nhưng nguồn đặt cụm dưới đầu mục 1527: phải bị bắt.
private def nhMinh (bat : Nat) : NienHieu :=
  { ten := "m", han := "明", trieu := .mac, bat, soNam := 3, cum := "明德元年" }
example : kiemNienHieuDat "'''丁亥，統元六年[1527]'''\nx 明德元年 y" (nhMinh 1530) = false := by native_decide
-- Gần đúng: cùng cụm dưới đầu mục đúng năm 1530.
example : kiemNienHieuDat "'''丁亥，統元六年[1530]'''\nx 明德元年 y" (nhMinh 1530) = true := by native_decide

/-! ## Tháng nhuận (`Calendar.kiemDongThangNhuan`) -/

private def ndThang : String := "'''丁巳，天祐元年[1557]'''\n閏七月，以太保廣郡公范篤爲太傅。"
private def rThang : ThangNhuanDong :=
  { nam := 1557, thang := 7, tep := "t.txt", dong := 2, hieu := "", khung := "[1557]", cum := "閏七月" }

-- Gần đúng: dòng đúng tháng, đúng khung năm: không báo.
example : kiemDongThangNhuan rThang ndThang = none := by native_decide
-- Tháng khai (8) khác cụm (閏七月): phải bắt.
example : (kiemDongThangNhuan { rThang with thang := 8 } ndThang).isSome = true := by native_decide
-- Dòng vượt quá số dòng của tệp: phải bắt.
example : (kiemDongThangNhuan { rThang with dong := 9 } ndThang).isSome = true := by native_decide
-- Khung năm sai (1558 không có trong tệp): phải bắt.
example : (kiemDongThangNhuan { rThang with khung := "[1558]" } ndThang).isSome = true := by native_decide

/-! ## Niên hiệu đổi giữa năm (`Calendar.kiemThangBatNguon`) -/

private def nhDoi : NienHieu :=
  { ten := "Quang Thiệu", han := "光紹", trieu := .mac, bat := 1527, soNam := 6, cum := "光紹元年", thangBat := 4 }

-- Gần đúng: nguồn ghi đổi sang 光紹 sau tháng 4 trên cùng dòng: không báo.
example : kiemThangBatNguon "光紹元年四月以後" nhDoi = none := by native_decide
-- Nguồn ghi tháng 5 thay vì tháng 4: phải bắt.
example : (kiemThangBatNguon "光紹元年五月以後" nhDoi).isSome = true := by native_decide
-- Niên hiệu không đổi giữa năm (thangBat = 0): không kiểm, không báo.
example : kiemThangBatNguon "bất kỳ" { nhDoi with thangBat := 0 } = none := by native_decide

/-! ## Can chi ngược (`CanChi.namCanChi`) -/

-- Đinh Hợi không rơi vào 1520–1526: phải trả rỗng (không tìm thấy năm nào).
example : namCanChi "Đinh Hợi" 1520 1526 = [] := by native_decide
-- Gần đúng: 1528 là Mậu Tý, không phải Đinh Hợi.
example : canChi 1528 = "Mậu Tý" := by native_decide
example : canChi 1527 = "Đinh Hợi" := by native_decide

end HrlwmCounterexamples
