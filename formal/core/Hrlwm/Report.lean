import Hrlwm.Rules
import Hrlwm.Citation
import Hrlwm.Gate
/-!
# HRLWM · In báo cáo

Hàm in dùng chung của chương trình kiểm: giới hạn số dòng (`inToiDa`), đọc một tệp hoặc nối mọi `*.txt` của
một thư mục (`docTep`), in phát hiện của soát văn (`inPhatHien`), và nhịp tự kiểm (`kiemBat`, `docPV`).
-/
namespace Hrlwm

def inToiDa : Nat := 50

/-- Nội dung một tệp nguyên văn, hoặc nối mọi `*.txt` của một thư mục (theo tên). -/
def docTep (duong : String) : IO String := do
  let fp : System.FilePath := duong
  if ← fp.isDir then
    let ten := ((← fp.readDir).map (·.fileName)).filter (·.endsWith ".txt") |>.qsort (· < ·)
    let mut ra := ""
    for t in ten do
      ra := ra ++ dauTep ++ "\n" ++ (← IO.FS.readFile (fp / t)) ++ "\n"
    return ra
  else
    IO.FS.readFile fp

/-- In các phát hiện của một văn, giới hạn số dòng. Trả (số lỗi, số cảnh báo). -/
def inPhatHien (ps : List PhatHien) : IO (Nat × Nat) := do
  let loi := ps.filter (·.err)
  let cb := ps.filter (!·.err)
  for d in dongGioiHan "  [LỖI] " inToiDa "lỗi" (loi.map (·.msg)) do IO.println d
  for d in dongGioiHan "  [CẢNH BÁO] " inToiDa "cảnh báo" (cb.map (·.msg)) do IO.println d
  return (loi.length, cb.length)

/-- Tự kiểm: mỗi luật đọc tệp phải bắt phản ví dụ trong `counterexamples/`. Trả 1 nếu luật không bắt. -/
def kiemBat (ten : String) (bat : Bool) : IO Nat := do
  if bat then return 0
  IO.println s!"  [LỖI] tự kiểm: luật {ten} không bắt phản ví dụ"
  return 1

/-- Đọc một tệp phản ví dụ; không đọc được thì `none` (tính là không bắt). -/
def docPV (duong : String) : IO (Option String) := do
  try pure (some (← IO.FS.readFile duong)) catch _ => pure none

end Hrlwm
