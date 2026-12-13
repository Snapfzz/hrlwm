import DaiViet.Evidence
/-! Địa lý lịch sử. Từng ghi nhận có nguồn, không nội suy tuyến hoặc tọa độ.
Năm mục chép dùng để tra cứu. Lời tổng kết không cấp ngày cho chuyến tàu. -/
namespace DaiViet
open Hrlwm

inductive DiaDanh where
  | thuanHoa | quangNam | xaAiTu | vuXuong | traBat | songAiTu | cuaViet
  deriving Repr, DecidableEq

inductive SuViecDiaLy where
  | tranThu | dungDinh | thuocHuyen | doiDinh | kiemQuan | dungChan
  | thuongThuyen | neoThuyenCuop | veDuongBien
  deriving Repr, DecidableEq

structure GhiDiaLy where
  pb : String
  viec : SuViecDiaLy
  noi : List DiaDanh
  moc : Option String := none
  deriving Repr

open DiaDanh SuViecDiaLy in
def diaLy : List GhiDiaLy := [
  ⟨"pb.hoangVaoNam.tt", tranThu, [thuanHoa], some "hoangVaoNam"⟩,
  ⟨"dl.aiTu", dungDinh, [xaAiTu], some "hoangVaoNam"⟩,
  ⟨"dl.aiTu", thuocHuyen, [xaAiTu, vuXuong], none⟩,
  ⟨"dl.traBat", doiDinh, [traBat], none⟩,
  ⟨"dl.haiXu", kiemQuan, [thuanHoa, quangNam], none⟩,
  ⟨"dl.song", dungChan, [songAiTu], none⟩,
  ⟨"dl.buon.tt", thuongThuyen, [], none⟩,
  ⟨"dl.buon.dntl", thuongThuyen, [], none⟩,
  ⟨"dl.cua", neoThuyenCuop, [cuaViet], none⟩,
  ⟨"pb.phanNgan.dntl", veDuongBien, [thuanHoa], some "hoangVeNam1600"⟩
]

def GhiDiaLy.namSuKien (g : GhiDiaLy) : Option Nat := do
  let p ← traPB g.pb
  if g.viec == .thuongThuyen || p.tu != p.den then none else some p.tu

def traNoi (d : DiaDanh) (nam : Nat) : List GhiDiaLy :=
  diaLy.filter fun g => g.noi.contains d && g.namSuKien == some nam

def DiaDanh.chu : DiaDanh → String
  | .thuanHoa => "順化" | .quangNam => "廣南" | .xaAiTu => "愛子〈社名"
  | .vuXuong => "武昌縣" | .traBat => "茶鉢" | .songAiTu => "愛子江" | .cuaViet => "越海口"

def SuViecDiaLy.dau : SuViecDiaLy → String
  | .tranThu => "鎭守" | .dungDinh => "建營" | .thuocHuyen => "屬"
  | .doiDinh => "移營" | .kiemQuan => "兼領" | .dungChan => "次于"
  | .thuongThuyen => "商舶" | .neoThuyenCuop => "劫掠" | .veDuongBien => "由海道"

def GhiDiaLy.khoa (g : GhiDiaLy) := g.pb ++ "/" ++ g.viec.dau

/-- Các luật địa lý, mỗi luật có tên (để tự kiểm đủ). `gs` là danh sách ghi nhận cần kiểm. -/
def cacLuatDiaLy (gs : List GhiDiaLy) (ps : List PhatBieu) (ms : List MocSu) : List (String × List Loi) := [
  ("luatMaDiaLy", luatMa "diaLy" (gs.map (·.khoa))),
  ("dlThieu", diaLy.flatMap fun g => nhungB (gs.any (·.khoa == g.khoa))
    ⟨"dlThieu:" ++ g.khoa, "Mất ghi nhận địa lý"⟩),
  ("dlNguon", gs.flatMap fun g =>
    match ps.find? (·.ma == g.pb) with
    | none => [⟨"dlNguon:" ++ g.pb, "Không có phát biểu"⟩]
    | some _ => []),
  ("dlNoi", gs.flatMap fun g =>
    match ps.find? (·.ma == g.pb) with
    | none => []
    | some p =>
      let soNoi := match g.viec with
        | .thuongThuyen => 0
        | .thuocHuyen | .kiemQuan => 2
        | _ => 1
      nhungB ((p.trich.splitOn g.viec.dau).length > 1 && g.noi.length == soNoi &&
        (g.viec != .thuocHuyen || g.noi == [.xaAiTu, .vuXuong]) &&
        (g.viec != .dungDinh || g.noi == [.xaAiTu]) &&
        g.noi.eraseDups.length == soNoi && g.noi.all (fun d => (p.trich.splitOn d.chu).length > 1))
        ⟨"dlNoi:" ++ g.pb, "Sai địa danh, loại sự việc hoặc độ chi tiết của nguồn"⟩),
  ("dlMoc", gs.flatMap fun g =>
    match ps.find? (·.ma == g.pb) with
    | none => []
    | some p =>
      nhungB (match g.moc with
        | none => !(diaLy.any fun h => h.khoa == g.khoa && h.moc.isSome)
        | some k => ms.any fun m => m.ma == k && m.phatBieu.contains g.pb &&
            m.tu ≤ p.tu && p.den ≤ m.den)
        ⟨"dlMoc:" ++ g.pb, "Thiếu liên kết mốc, sai nguồn hoặc lệch năm"⟩)
]

def kiemDiaLy (gs : List GhiDiaLy) (ps : List PhatBieu) (ms : List MocSu) : List Loi :=
  (cacLuatDiaLy gs ps ms).flatMap (·.2)

def loiDiaLy : List Loi := kiemDiaLy diaLy phatBieu mocSu

example : loiDiaLy = [] := by native_decide
example : (traNoi .xaAiTu 1558).length = 2 := by native_decide
example : (traNoi .songAiTu 1558).isEmpty = true := by native_decide
example : (traNoi .songAiTu 1572).length = 1 := by native_decide
example : (traNoi .thuanHoa 1600).any (·.viec == .veDuongBien) = true := by native_decide
example : (diaLy.filter (·.viec == .thuongThuyen)).map (·.namSuKien) = [none, none] := by native_decide

private def saiDiaLy (pb : String) (f : GhiDiaLy → GhiDiaLy) (loi : String) : Bool :=
  (kiemDiaLy (diaLy.map fun g => if g.pb == pb then f g else g) phatBieu mocSu).any
    (·.ma == loi ++ ":" ++ pb)

example : saiDiaLy "dl.buon.tt" (fun g => { g with noi := [.cuaViet] }) "dlNoi" = true := by native_decide
example : saiDiaLy "dl.song" (fun g => { g with noi := [.xaAiTu] }) "dlNoi" = true := by native_decide
example : saiDiaLy "dl.aiTu" (fun g => { g with noi := g.noi.reverse }) "dlNoi" = true := by native_decide
example : saiDiaLy "dl.aiTu" (fun g => { g with moc := none }) "dlMoc" = true := by native_decide
example : saiDiaLy "dl.cua" (fun g => { g with moc := some "hoangVaoNam" }) "dlMoc" = true := by native_decide
example : (kiemDiaLy diaLy (phatBieu.map fun p => if p.ma == "dl.aiTu"
    then { p with tu := 1570, den := 1570 } else p) mocSu).any (·.ma == "dlMoc:dl.aiTu") = true := by native_decide
example : (kiemDiaLy diaLy (phatBieu.filter (·.ma != "dl.song")) mocSu).any
    (·.ma == "dlNguon:dl.song") = true := by native_decide
example : (kiemDiaLy [] phatBieu mocSu).length = 10 := by native_decide
example : (kiemDiaLy (diaLy ++ diaLy.take 1) phatBieu mocSu).any
    (·.ma == "maTrung:diaLy:pb.hoangVaoNam.tt/鎭守") = true := by native_decide

-- Giữ nguyên năm và định danh, chỉ rút căn cứ khỏi mốc.
example : (kiemDiaLy diaLy phatBieu (mocSu.map fun m =>
    { m with phatBieu := m.phatBieu.filter (· != "dl.aiTu") })).any
    (·.ma == "dlMoc:dl.aiTu") = true := by native_decide

-- Xã đặt dinh và huyện chứa xã xuất hiện trong cùng câu, nhưng khác vai trò.
example : saiDiaLy "dl.aiTu" (fun g =>
    if g.viec == .dungDinh then { g with noi := [.vuXuong] } else g) "dlNoi" = true := by native_decide

end DaiViet
