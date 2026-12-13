import DaiViet.Chronicles
import DaiViet.Person
import DaiViet.Geography
/-!
# Phản ví dụ của luật tầng lời chép và người thật (`lake build` chạy khi build)

Các luật lời chép chưa có ví dụ ở `Chronicles.lean`: L-LC9 (năm khớp bản ghi), L-LC4 (tên Hán trong trích),
L-LC5 (xưng dòng), L-LC6 (dị bản bắt buộc), L-LC7 (neo mốc xác lập), L-LC8 (neo năm người thật), và luật
khoảng sống (`Hrlwm.Life.luatKhoangSong`) chạy trên `persons`. Mỗi luật có ví dụ phải bắt và ví dụ gần đúng
phải đi qua. Không đổi luật, không đổi dữ liệu.
-/
namespace DaiViet
open Hrlwm
open Person

private def lcX (menhDe : MenhDeCK) (tu den : Nat) (trich : String := "封弟益稷為昭國王") (banGhi := "bg1") : LoiChep :=
  lc "x" "toan-thu" banGhi trich menhDe tu den .viet

/-! ## L-LC9: năm lời chép khớp năm bản ghi nó trích -/

-- Bản ghi tt ghi năm 1300, lời chép khai 1267: phải bắt.
example : (luatNamBanGhi [lcX (.phong tranIchTac "Chiêu Quốc vương" 1267) 1267 1267]
    #[bgMau "bg1" "封弟益稷為昭國王" "tt" (some 1300)]).map (·.ma) = ["lcNamBanGhi:x"] := by native_decide
-- Gần đúng: bản ghi tt đúng năm 1267: không báo.
example : luatNamBanGhi [lcX (.phong tranIchTac "Chiêu Quốc vương" 1267) 1267 1267]
    #[bgMau "bg1" "封弟益稷為昭國王" "tt" (some 1267)] = [] := by native_decide
-- Gần đúng: bản ghi kiểu không tin được năm (nienHieu): luật này không đòi khớp năm.
example : luatNamBanGhi [lcX (.phong tranIchTac "Chiêu Quốc vương" 1267) 1267 1267]
    #[bgMau "bg1" "封弟益稷為昭國王" "nienHieu" (some 1300)] = [] := by native_decide
-- Có năm sửa tay 1300 nhưng lời chép khai đầu 1267: phải bắt (năm đầu khác năm sửa tay).
example : (luatNamBanGhi [{ lcX (.phong tranIchTac "Chiêu Quốc vương" 1267) 1267 1267 with
    namSua := some ⟨1300, "益稷", "thử"⟩ }] #[bgMau "bg1" "封弟益稷為昭國王" "tt" (some 1300)]).isEmpty = false := by native_decide

/-! ## L-LC4: mệnh đề và trích có tên Hán của người -/

-- Trích không có 陳暠 (tên Hán của Trần Cảo): phải bắt.
example : (luatLoiChepTen [lcX (.lenNgoi tranCao 1516) 1516 1516 "帝避於蔗田有僚等跪拜于田"] []).map (·.ma)
    = ["lcTenTrich:x"] := by native_decide
-- Gần đúng: trích có 陳暠.
example : luatLoiChepTen [lcX (.lenNgoi tranCao 1516) 1516 1516 "陳暠避於蔗田有僚等跪拜"] [] = [] := by native_decide
-- Ca chủ thể ẩn không còn lời chép: phải bắt (ca thừa).
example : (luatLoiChepTen [] [("x", "lý do")]).map (·.ma) = ["chuTheAnThua:x"] := by native_decide

/-! ## L-LC5: trích của xưng dòng có chữ khóa của loại xưng dòng -/

-- Xưng 外戚 (taiTongHuyen) nhưng trích không có chữ khóa: phải bắt.
example : (luatLoiChepDongDoi [lcX (.xungDong tranCao .taiTongHuyen 1516) 1516 1516 "帝避於蔗田"]).map (·.ma)
    = ["lcDongDoi:x"] := by native_decide
-- Gần đúng: trích có 外戚.
example : luatLoiChepDongDoi [lcX (.xungDong tranCao .taiTongHuyen 1516) 1516 1516 "上以外戚之子"] = [] := by native_decide

/-! ## L-LC6: dị bản bắt buộc -/

private def lcDB (ma : String) (m : MenhDeCK) : LoiChep := { lcX m 1500 1500 with ma }

-- Nhóm đòi hai lời chép a, b: chỉ có a thì thiếu b, và a không còn hai cách nói: phải bắt.
example : (luatDiBanBatBuoc [lcDB "a" (.sinh tranCao 1500)] [⟨"G", ["a", "b"], false, false, ""⟩]).map (·.ma)
    = ["dbThieuVe:G", "dbMotMenhDe:G"] := by native_decide
-- Gần đúng: a và b khác mệnh đề, đủ vế: không báo.
example : luatDiBanBatBuoc [lcDB "a" (.sinh tranCao 1500), lcDB "b" (.mat tranCao 1510)]
    [⟨"G", ["a", "b"], false, false, ""⟩] = [] := by native_decide
-- Không còn lời chép nào của nhóm: phải bắt.
example : (luatDiBanBatBuoc [] [⟨"G", ["a"], false, false, ""⟩]).map (·.ma) = ["dbThieu:G"] := by native_decide
-- Dữ liệu thật: mọi nhóm đều báo thiếu khi không có lời chép nào.
example : (luatDiBanBatBuoc []).length = diBanBatBuoc.length := by native_decide

/-! ## L-LC7: mốc xác lập phải có lời chép neo đã nạp và năm trong khoảng neo -/

private def mocX (tu : Nat) (tri : Tri := .xacLap) : MocSu :=
  ⟨"x", tu, tu, "n", tri, [], []⟩

-- Năm mốc 1600 ngoài khoảng neo 1550–1550: phải bắt.
example : (luatNeoMocSu [{ lcX (.sinh tranCao 1550) 1550 1550 with ma := "a" }] [mocX 1600] [("x", ["a"])]).map (·.ma)
    = ["neoMocNam:x"] := by native_decide
-- Gần đúng: năm mốc nằm trong khoảng neo.
example : luatNeoMocSu [{ lcX (.sinh tranCao 1550) 1550 1550 with ma := "a" }] [mocX 1550] [("x", ["a"])] = [] := by native_decide
-- Lời chép neo không còn trong danh sách: phải bắt (không còn lời chép nào).
example : (luatNeoMocSu [{ lcX (.sinh tranCao 1550) 1550 1550 with ma := "a" }] [mocX 1550] [("x", ["zz"])]).map (·.ma)
    = ["neoMocRong:x"] := by native_decide
-- Mốc xác lập không có trong bảng neo: phải bắt.
example : (luatNeoMocSu [] [mocX 1550] []).map (·.ma) = ["neoMocThieu:x"] := by native_decide
-- Gần đúng: giả thuyết thì không đòi neo.
example : luatNeoMocSu [] [mocX 1550 .giaThuyet] [] = [] := by native_decide

/-! ## L-LC8: năm sinh, năm mất của người thật có lời chép neo hoặc khóa chờ tác giả -/

private def nvLeTac (sinh : Option Nat) : List (Life Person) :=
  [{ ai := leTac, sinh, mat := none, coThat := true, hienDen := some 1320 }]

-- Năm sinh 1300 không có lời chép và không có khóa: phải bắt.
example : (luatNeoNguoi [] (nvLeTac (some 1300)) []).map (·.ma) = ["neoNamThieu:" ++ leTac.ten ++ ":sinh"] := by native_decide
-- Gần đúng: có khóa chờ tác giả cho năm 1300.
example : luatNeoNguoi [] (nvLeTac (some 1300)) [⟨leTac, true, 1300, "chờ tác giả"⟩] = [] := by native_decide
-- Năm sinh 1310 ngoài khoảng neo 1300–1300 của lời chép: phải bắt.
example : (luatNeoNguoi [lcX (.sinh leTac 1300) 1300 1300] (nvLeTac (some 1310)) []).map (·.ma)
    = ["neoNam:" ++ leTac.ten ++ ":sinh"] := by native_decide
-- Khóa thừa (năm 1305 không khớp người nào, lời chép neo 1300 đã khớp năm sinh): phải bắt.
example : (luatNeoNguoi [lcX (.sinh leTac 1300) 1300 1300] (nvLeTac (some 1300)) [⟨leTac, true, 1305, ""⟩]).map (·.ma)
    = ["neoKhoaThua:" ++ leTac.ten] := by native_decide

/-! ## Khoảng sống của người thật trên dữ liệu gói (`Hrlwm.Life.luatKhoangSong`) -/

-- Dữ liệu gói hiện tại: không báo lỗi khoảng sống.
example : Life.luatKhoangSong persons = [] := by native_decide
-- Xóa hienTu của Trần Cảo (thiếu năm sinh): phải bắt.
example : (Life.luatKhoangSong (persons.map fun v => if v.ai == tranCao then { v with hienTu := none } else v)).map (·.ma)
    = ["thieuHienTu:" ++ tranCao.ten] := by native_decide

/-! ## Địa lý: mất ghi nhận địa lý (`dlThieu`) -/

-- Bỏ ghi nhận đầu tiên của bảng địa lý: luật phải báo thiếu đúng một ghi nhận.
example : (kiemDiaLy diaLy.tail phatBieu mocSu).any (·.ma.startsWith "dlThieu:") = true := by native_decide
-- Gần đúng: bảng địa lý đủ thì không báo thiếu.
example : (kiemDiaLy diaLy phatBieu mocSu).any (·.ma.startsWith "dlThieu:") = false := by native_decide

end DaiViet
