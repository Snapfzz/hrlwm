import Hrlwm.Sha1
/-!
# HRLWM · Vân tay dữ liệu

Vân tay dữ liệu (checklist K-16): sha1 của tệp tầng thô (nội dung nguyên văn), và sha1 của mọi
`MANIFEST.tsv` dưới thư mục nguồn nối tiếp theo thứ tự đường dẫn. Dữ liệu đổi mà vân tay không đổi là lỗi
quy trình. Chuỗi phiên bản là của instance.
-/
namespace Hrlwm

/-- Các tệp `MANIFEST.tsv` dưới `thuMuc`, theo thứ tự đường dẫn tăng dần. -/
def cacManifest (thuMuc : String) : IO (Array System.FilePath) := do
  let tat ← System.FilePath.walkDir thuMuc
  return (tat.filter (·.fileName == some "MANIFEST.tsv")).qsort (fun a b => a.toString < b.toString)

structure VanTay where
  banGhi : String
  manifest : String
  soManifest : Nat
  deriving Repr

/-- Vân tay dữ liệu: sha1 của tệp tầng thô, và sha1 của các MANIFEST nối nhau. -/
def vanTay (tsv thuMuc : String) : IO VanTay := do
  let bg ← IO.FS.readBinFile tsv
  let ms ← cacManifest thuMuc
  let mut buf := ByteArray.empty
  for p in ms do
    buf := buf ++ (← IO.FS.readBinFile p)
  return { banGhi := Sha1.sha1 bg, manifest := Sha1.sha1 buf, soManifest := ms.size }

end Hrlwm
