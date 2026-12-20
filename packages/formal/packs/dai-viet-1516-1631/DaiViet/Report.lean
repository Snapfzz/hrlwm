import Hrlwm.Report
import Hrlwm.Gate
import Hrlwm.EraNames
import Hrlwm.Calendar
import Hrlwm.RawLayer
import Hrlwm.Citation
import DaiViet.Evidence
import DaiViet.Chronicles
import DaiViet.LeapMonths
/-!
# Đại Việt 1516–1631 · Báo cáo kiểm của gói

Các mục báo cáo chỉ chạy trên dữ liệu và luật của gói: đối chiếu câu trích, niên hiệu với nguồn, bảng tháng nhuận,
tầng lời chép và tự kiểm các luật đọc tệp. Chương trình `check` của gói (`Check.lean`) gọi chúng; một cuốn sách
(`MortalWorld`) gọi lại đúng các hàm này rồi thêm phần của truyện, nên dòng in giống hệt nhau.

Đường dẫn đi qua `Goc`: `data` là thư mục `packs/dai-viet-1516-1631/` (kết thúc bằng `/`), `pv` là thư mục
phản ví dụ `packages/formal/packs/dai-viet-1516-1631/counterexamples/` (kết thúc bằng `/`).
-/
namespace DaiViet
open Hrlwm
open Hrlwm.TangTho

/-- Hai thư mục mà báo cáo đọc. -/
structure Goc where
  data : String
  pv : String

/-- Thư mục nguồn nguyên văn. -/
def Goc.nguon (g : Goc) : String := g.data ++ "sources/"
def Goc.banGhi (g : Goc) : String := g.data ++ "records/records.tsv"
def Goc.lichThang (g : Goc) : String := g.data ++ "calendar/leap-months.tsv"

/-- Tầng lời chép: luật cấu trúc, đối chiếu với tầng thô, mốc và dị bản. Trả số lỗi. -/
def inLoiChep (rs : Array BanGhi) : IO Nat := do
  IO.println "== Tầng lời chép (Claim) =="
  let loi := luatLoiChepCauTruc loiChep ++ luatLoiChepTho loiChep rs ++ luatMocLC loiChep mocLC ++
    luatLoiChepTen loiChep ++ luatLoiChepDongDoi loiChep ++ luatDiBanBatBuoc loiChep ++
    luatNeoMocSu loiChep ++ luatNeoNguoi loiChep ++ luatNamBanGhi loiChep rs
  for d in dongGioiHan "  [LỖI] " inToiDa "lỗi" (loi.map (·.noiDung)) do IO.println d
  IO.println s!"  đã kiểm {loiChep.length} lời chép, {mocLC.length} mốc, {namSuaCount loiChep} lời chép có năm sửa tay"
  let (nNeo, nNam, nNguoiDu, nNguoi) := thongKeNeo loiChep
  IO.println s!"  neo năm người thật: {nNeo}/{nNam} năm có lời chép neo; {nNguoiDu}/{nNguoi} người có năm đều neo (còn lại: khóa chờ tác giả)"
  IO.println s!"  dị bản bắt buộc: {diBanBatBuoc.length} nhóm (5 cũ + 8 DB-01..08); chủ thể ẩn trong trích: {chuTheAn.length} ca"
  let dbs := dibanCua loiChep
  IO.println s!"  dị bản: {dbs.length}"
  for d in dbs do
    IO.println s!"    {d.khoa}:"
    for p in d.phuongAn do
      let ids := (loiChep.filter (·.menhDe == p)).map (·.ma)
      IO.println s!"      năm {p.nam} ← {ids}"
  return loi.length

/-- Niên hiệu với corpus: mỗi đầu mục có chữ Hán phải nằm đúng tệp, đúng năm. Trả (lỗi, đã kiểm, chưa có chữ Hán). -/
def inNienHieu (g : Goc) : IO (Nat × Nat × Nat) := do
  IO.println "== Niên hiệu với corpus (đầu mục đúng năm) =="
  let ds := nienHieuLe ++ nienHieuMac ++ nienHieuMing
  let mut loi := 0
  let mut daKiem := 0
  let mut chua := 0
  for nh in ds do
    if nh.cum == "" then
      chua := chua + 1
    else
      let duong := g.nguon ++ nh.tep
      let nd? : Option String ← try pure (some (← IO.FS.readFile duong)) catch _ => pure none
      match nd? with
      | none =>
        loi := loi + 1
        IO.println s!"  [LỖI] không đọc được {duong} (niên hiệu {nh.ten})"
      | some nd =>
        if kiemNienHieuDat nd nh then daKiem := daKiem + 1
        else
          loi := loi + 1
          IO.println s!"  [LỖI] niên hiệu {nh.ten} ({nh.han}): không thấy '{nh.cum}' dưới năm {nh.bat} trong {nh.tep}"
        match kiemThangBatNguon nd nh with
        | none => pure ()
        | some m =>
          loi := loi + 1
          IO.println s!"  [LỖI] {m}"
  IO.println s!"  đã kiểm {daKiem}/{ds.length} niên hiệu với nguồn; {chua} chưa có chữ Hán để kiểm"
  return (loi, daKiem, chua)

/-- Đối chiếu câu trích với nguyên văn. Trả (số lỗi, số câu trích đã đối chiếu). -/
def inDoiChieu (g : Goc) : IO (Nat × Nat) := do
  IO.println "== Đối chiếu câu trích với nguyên văn =="
  let mut doiChieu := 0
  let mut daDoi := 0
  for (p, tep, kieu) in canDoiChieu do
    let duong := s!"{g.nguon}{tep}"
    let loi ← try
        let nd ← docTep duong
        pure (doiChieuTrich tep nd kieu p)
      catch e => pure [⟨s!"thieuTep:{tep}", s!"không đọc được {duong}: {e}"⟩]
    for l in loi do IO.println s!"  [LỖI] {l.noiDung}"
    doiChieu := doiChieu + loi.length
    unless p.trich.trimAscii.isEmpty do daDoi := daDoi + 1
  IO.println s!"  đã đối chiếu {daDoi}/{canDoiChieu.length} câu trích"
  return (doiChieu, daDoi)

/-- Bảng tháng nhuận: khớp tệp `leap-months.tsv`, luật tệp và từng dòng nguồn. Lỗi in ra như mục `lịch tháng` của sách.
Trả (số lỗi, số năm có nguồn). -/
def inLichTsv (g : Goc) : IO (Nat × Nat) := do
  let mut lcTsv := 0
  let mut nNamNguon := 0
  let tsvLich? : Option String ← try pure (some (← IO.FS.readFile g.lichThang)) catch _ => pure none
  match tsvLich? with
  | none =>
    IO.println s!"  [LỖI] không đọc được {g.lichThang}"
    lcTsv := lcTsv + 1
  | some t =>
    let ds := lichTuTsv t
    for m in soSanhLichTsv t do IO.println s!"  [LỖI] {m}"
    for l in luatLichTsv ds do
      IO.println s!"  [LỖI] {l.noiDung}"
      lcTsv := lcTsv + 1
    lcTsv := lcTsv + (soSanhLichTsv t).length
    for r in thangNhuanTuTsv ds do
      nNamNguon := nNamNguon + 1
      let ndR? : Option String ← try pure (some (← IO.FS.readFile (g.nguon ++ r.tep))) catch _ => pure none
      match ndR? with
      | none =>
        IO.println s!"  [LỖI] không đọc được nguồn {r.tep} (năm {r.nam})"
        lcTsv := lcTsv + 1
      | some ndR =>
        match kiemDongThangNhuan r ndR with
        | none => pure ()
        | some m =>
          IO.println s!"  [LỖI] năm {r.nam} ({r.tep}:{r.dong}): {m}"
          lcTsv := lcTsv + 1
  return (lcTsv, nNamNguon)

/-- Tự kiểm các luật đọc tệp của gói: chạy từng luật trên mẫu sai trong `counterexamples/`.
Trả số luật không bắt được. -/
def tuKiem (g : Goc) : IO Nat := do
  IO.println "== Tự kiểm (phản ví dụ của luật đọc tệp) =="
  let mut loi := 0
  -- Tầng thô: sha1 sai phải bị bắt
  let kqM : Option KetQuaTho ← try pure (some (← chayTangTho (g.pv ++ "raw-layer/bad-sha1.tsv") g.nguon)) catch _ => pure none
  loi := loi + (← kiemBat "tầng thô (banGhiSha1)" (kqM.any fun kq => kq.loi.any (·.startsWith "banGhiSha1:")))
  -- Niên hiệu nguồn: cụm 明德元年 nằm dưới năm 1530 trong nguồn, phải bị bắt
  let ndN ← docPV (g.pv ++ "era-names/bad-source.txt")
  loi := loi + (← kiemBat "niên hiệu nguồn" (match ndN with
    | some nd => !kiemCumTrongNguon nd { ten := "m", han := "明", trieu := .mac, bat := 1530, soNam := 3, cum := "明德元年" }
    | none => false))
  -- Lịch tháng: dòng nguồn không chứa cụm tháng nhuận của bảng phải bị bắt
  let ndLich ← docPV (g.pv ++ "leap-month/bad-source.txt")
  let dongLich : ThangNhuanDong := { nam := 1557, thang := 7, tep := "toan-thu/本紀卷之十六.txt", dong := 2, hieu := "", khung := "[1557]", cum := "閏七月" }
  loi := loi + (← kiemBat "lịch tháng (dòng nguồn)" (match ndLich with
    | some nd => (kiemDongThangNhuan dongLich nd).isSome
    | none => false))
  -- Đối chiếu nguồn: trích không có trong nguyên văn phải bị bắt
  let ndD ← docPV (g.pv ++ "citation/bad-source.txt")
  let pbMau : PhatBieu := ⟨"x", "N", "", "甲乙丙丁戊己庚辛", "n", 1573, 1573⟩
  loi := loi + (← kiemBat "đối chiếu (trích)" (match ndD with
    | some nd => (doiChieuTrich "nguon-sai" nd .tt pbMau).any fun l => l.ma.startsWith "trichKhongCo:"
    | none => false))
  return loi

/-- Tầng thô: đọc bản ghi, kiểm cấu trúc, năm, sha1 với nguồn. Trả (số lỗi, kết quả nếu đọc được). -/
def inTangTho (tsv nguon : String) : IO (Nat × Option KetQuaTho) := do
  IO.println "== Tầng thô =="
  let kq? : Option KetQuaTho ← try pure (some (← chayTangTho tsv nguon)) catch e => do
      IO.println s!"  [LỖI] không đọc được {tsv}: {e}"
      pure none
  match kq? with
  | none => return (1, none)
  | some kq =>
    IO.println s!"  đọc {kq.soDoc} bản ghi từ {tsv}"
    IO.println s!"  sha1 khớp dòng gốc: {kq.daKiem.size}/{kq.soDoc}"
    for d in dongGioiHan "  [LỖI] " inToiDa "lỗi" kq.loi do IO.println d
    for d in dongGioiHan "  [CẢNH BÁO] " inToiDa "cảnh báo" kq.canhBao do IO.println d
    return (kq.loi.length, some kq)

/-- Sổ cái của tầng thô và tầng lời chép (các dòng không cộng chéo giữa các tầng). -/
def inSoCaiTho (kq : KetQuaTho) : IO Unit := do
  for t in [kq.loiViet, kq.khuVuc] do
    let dv := if t.tang == .khuVuc then s!", {t.dinhViet} dính Đại Việt" else ""
    IO.println s!"  tầng thô {t.tang.tenTang}: {t.banGhi} bản ghi đã khử trùng sha1 ({t.trungSha1} trùng bỏ), {t.thamSo} tham số, {t.coNam} có năm{dv}"
  let loc := soTangLoc .khuVuc kq.daKiem
  IO.println s!"  khu vực đã lọc (góc nhìn phụ, số chính là dòng trên): {loc.banGhi} bản ghi loai=noi_dung, {loc.thamSo} tham số (+2 chỉ khi nam_nguon=tu_co: {loc.coNamTuCo}), dính Đại Việt mạnh {loc.dinhVietManh}, yếu {loc.dinhVietYeu}"
  IO.println "  tham số = 3 mỗi bản ghi + 2 nếu có năm; xem packages/formal/core/Hrlwm/RawLayer.lean (Hrlwm.TangTho)"
  IO.println s!"  tầng lời chép: {loiChep.length} lời chép, {4 * loiChep.length} tham số (bản ghi, mệnh đề, năm, phía; không gộp vào tầng khác)"

end DaiViet
