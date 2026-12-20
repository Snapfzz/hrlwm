/-!
# SHA-1 thuần Lean, trên byte UTF-8

Lean core không có SHA-1. Hàm ở đây băm một `ByteArray` (FIPS 180-4), trả chuỗi hex thường.
Dùng để kiểm `sha1` của mỗi bản ghi tầng thô khớp với dòng gốc trong `packs/dai-viet-1516-1631/sources/`
(`packages/tools/historical/build-records.py` băm `line.encode("utf-8")`, dòng không có `\n`, không cắt khoảng trắng).
-/
namespace Hrlwm.Sha1

/-- Xoay trái `n` bit. -/
def rotl (x n : UInt32) : UInt32 := (x <<< n) ||| (x >>> (32 - n))

/-- Đệm FIPS 180-4: 0x80, các byte 0 đến khi độ dài ≡ 56 (mod 64), rồi độ dài bit 64-bit big-endian. -/
def dem (m : ByteArray) : ByteArray := Id.run do
  let len := m.size
  let bitLen : UInt64 := len.toUInt64 * 8
  let mut out := m.push 0x80
  for _ in [0:(119 - len % 64) % 64] do
    out := out.push 0
  for i in [0:8] do
    out := out.push (bitLen >>> (56 - 8 * i.toUInt64)).toUInt8
  return out

/-- Một khối 64 byte tại `off`, cộng vào trạng thái `h`. -/
def khoi (h : Array UInt32) (p : ByteArray) (off : Nat) : Array UInt32 := Id.run do
  let mut w : Array UInt32 := Array.replicate 80 0
  for t in [0:16] do
    let b := fun i => (p.get! (off + 4 * t + i)).toUInt32
    w := w.set! t ((b 0 <<< 24) ||| (b 1 <<< 16) ||| (b 2 <<< 8) ||| b 3)
  for t in [16:80] do
    w := w.set! t (rotl (w[t-3]! ^^^ w[t-8]! ^^^ w[t-14]! ^^^ w[t-16]!) 1)
  let mut a := h[0]!
  let mut b := h[1]!
  let mut c := h[2]!
  let mut d := h[3]!
  let mut e := h[4]!
  for t in [0:80] do
    let f : UInt32 :=
      if t < 20 then (b &&& c) ||| ((~~~b) &&& d)
      else if t < 40 then b ^^^ c ^^^ d
      else if t < 60 then (b &&& c) ||| (b &&& d) ||| (c &&& d)
      else b ^^^ c ^^^ d
    let k : UInt32 :=
      if t < 20 then 0x5A827999
      else if t < 40 then 0x6ED9EBA1
      else if t < 60 then 0x8F1BBCDC
      else 0xCA62C1D6
    let tmp := rotl a 5 + f + e + k + w[t]!
    e := d
    d := c
    c := rotl b 30
    b := a
    a := tmp
  return #[h[0]! + a, h[1]! + b, h[2]! + c, h[3]! + d, h[4]! + e]

def hexTu (x : UInt32) : String :=
  let s := String.ofList (Nat.toDigits 16 x.toNat)
  "".pushn '0' (8 - s.length) ++ s

/-- SHA-1 của `m`, dạng hex thường 40 ký tự. -/
def sha1 (m : ByteArray) : String := Id.run do
  let p := dem m
  let mut h : Array UInt32 := #[0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0]
  for i in [0:p.size / 64] do
    h := khoi h p (64 * i)
  return String.join (h.toList.map hexTu)

example : sha1 "".toUTF8 = "da39a3ee5e6b4b0d3255bfef95601890afd80709" := by native_decide
example : sha1 "abc".toUTF8 = "a9993e364706816aba3e25717850c26c9cd0d89d" := by native_decide
example : sha1 "安南國".toUTF8 = "06857e736d142cbde0740abf1419885de861c84d" := by native_decide
example : sha1 "大越史記全書".toUTF8 = "3b0e9b9faa9ec78e0f22c4a99a1a8734ab76ead9" := by native_decide
-- 55, 56, 64 byte: ranh giới đệm
example : sha1 (ByteArray.mk (Array.replicate 55 0x61)) = "c1c8bbdc22796e28c0e15163d20899b65621d65a" := by native_decide
example : sha1 (ByteArray.mk (Array.replicate 56 0x61)) = "c2db330f6083854c99d4b5bfb6e8f29f201be699" := by native_decide
example : sha1 (ByteArray.mk (Array.replicate 64 0x61)) = "0098ba824b5c16427bd7a1122a5a442a25ec644d" := by native_decide

end Hrlwm.Sha1
