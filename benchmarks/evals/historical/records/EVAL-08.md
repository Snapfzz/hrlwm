# EVAL-08 · World model vòng 8 → `tram-wm-v0.0.8`

Ngày 2026-12-12. Bản chấm đóng băng: `b216b7e` (Lean và dữ liệu giống hệt `c848ba3`, nơi chạy bench và đột biến). Bản phát hành chỉ đổi chuỗi phiên bản.

**Kết luận: CHƯA ĐẠT nghiệm thu vòng 8.** `v0.0.8` phát hành như **bản mốc đo**, không phải bản đạt: mọi vòng sau so với số ở đây.

## 1. Đã làm trong vòng 8

- Module `NgonNgu`: 385 từ vựng, 253 từ cấm (mức lỗi / cảnh báo), 1.205 tục ngữ, tước hiệu; gộp `tuSaiThoi` + văn hóa + từ cấm.
- Runner `packages/tools/bench.py`, bộ dev G0–G8 (1.784 ca), bộ sinh `packages/tools/dot-bien.py` (513 đột biến, 13 lớp, có nhóm hồi 12–18).
- Chấm độc lập (`danh-gia/cham-08-doc-lap.md`), red team (`danh-gia/bench/red-team/v0.0.8.{md,jsonl}`, 71 ca).
- Song song (chưa vào Lean): nghiên cứu vòng 9–11 ở `nghien-cuu/{loi-chep,dia-ly,ten-nguoi,cau-truc,nghe-vi,the-gioi}`; sửa tầng thô trên nhánh `wm-tang-tho`.

## 2. Số đo

**Cổng:** `lake build` 90 job, 0 `sorry`; `kiemtra` `TỔNG: 0 lỗi`, mã 0; tất định, ~4 giây, chạy không mạng.

**Benchmark dev** (`danh-gia/bench/ket-qua/tram-wm-v0.0.8-rc.2.md`, Wilson 95%, không có điểm tổng):

| Họ | Nhạy | Đặc hiệu | ≥ 0,95? |
|---|---|---|---|
| G0 | 11/11 = 100% [74,1–100] | 3/3 | đạt |
| G1 | 122/122 = 100% [96,9–100] | — | đạt |
| G2 | 9/15 = 60,0% [35,7–80,2] | 2/2 | chưa |
| G3 | 228/273 = 83,5% [78,7–87,4] | 699/699 | chưa |
| G4 | 204/305 = 66,9% [61,4–71,9] | 231/231 | chưa |
| G5 | 10/10 = 100% [72,2–100] | 6/6 | đạt |
| G6 | 7/15 = 46,7% [24,8–69,9] | 2/2 | chưa (hồi quy vòng 7: GA-01, 05, 06) |
| G7 | 60/60 = 100% [94,0–100] | 2/2 | đạt |
| G8 | 13/20 = 65,0% [43,3–81,9] | không mẫu | chưa |

Bộ giữ kín: chỉ G1, G3, G4 có (sha256 trong repo), **chưa chạy**; G0, G2, G5–G8 chưa dựng (lệnh sinh bị chặn quyền, chờ tác giả cho phép). Không tính PASS.

**Đột biến** (`danh-gia/bench/dot-bien/tram-wm-v0.0.8-rc.2.md`): diệt **302/513 = 58,9% [54,6–63,0]**. Con số "trừ tương đương nghi ngờ" 68,5% **không dùng**: người chấm chỉ ra phần lớn là luật không có ca dương. Lớp mạnh: D3 96,7%. Lớp yếu: W 3/22, G 6/20, D6 32,5%, T 37,1%, D8 40%.

**Checklist** (chấm độc lập): **54/146 ĐẠT (37%)**; 85 chưa đạt, 7 không kiểm được.

**Red team:** 57 đòn thật, **56 lọt**; 10 ca văn sạch, **7 báo nhầm**. Đây không phải độ nhạy (ca chọn để chui lỗ) nhưng xác nhận lỗ có thật.

## 3. Lỗ hổng chính (gộp chấm độc lập + red team)

1. **Văn chưa nối với model.** Soát văn không trích người, sự kiện, tuổi, đồ vật, tri thức từ văn; luật chỉ chạy trên bảng khai tay. 44/44 đòn văn lọt.
2. **Luật không có ca dương.** Gỡ luật khỏi `tatCaLoi` vẫn xanh (W 19/22 sống); cổng Main tương tự.
3. **Dữ liệu không neo.** Năm sinh/mất, hồi, người có mặt chưa trỏ lời chép; lệch 60 năm vẫn lọt (D1, D2, G8).
4. **Tri thức và đồ vật** (D6 27/40 sống; RT-042..049): "chứng kiến" không buộc có mặt; vật đã hủy vẫn hiện.
5. **Dị bản không ghim** (G2): xóa một vế vẫn xanh.
6. **Từ cấm:** chưa chuẩn hóa Unicode (NFD, U+00A0, U+200B), phân biệt hoa thường, bỏ cụm một âm tiết; nối token qua dấu câu gây báo nhầm.
7. **Thiếu tầng:** nơi chốn (hai nơi cùng lúc), tháng trong năm, tước theo năm phong, người cùng tên (黎寧, 陳暠).
8. **Module vòng 8 chưa có đột biến:** NgonNgu, ThucTai, VanHoa, TangTho, DoiChieu.
9. **Báo nhầm có hệ thống:** năm cảnh lấy theo năm đầu hồi.
10. **Mục mở thiếu** 3 việc chờ tác giả (cung Thất Nguyên, Vũ quận công, Ngọc Bảo xin cho Nguyễn Hoàng vào Thuận Hóa).

**Ca kỳ vọng sai cần sửa trong bộ thử** (không phải lỗi model): G6-B05, G6-GA-06 (lệch ca gốc), G3 vh-025 "áo dài" (thiết kế là cảnh báo), 12 ca G3 lệch mã vì dấu cách.

## 4. Việc vòng 9 (ưu tiên theo số đo)

| # | Việc | Module | Nâng |
|---|---|---|---|
| 1 | Mỗi luật một phản ví dụ cài sẵn (LE-02); đột biến cho mọi module vòng 8 | KiemTra, mọi module | W, G, L |
| 2 | Nạp 113 lời chép; mọi năm sinh/mất người thật, mốc, hồi trỏ lời chép | LoiChep, NhanVat, SuKien | D1, D2, D4, G2, G8 |
| 3 | Ghim dị bản bắt buộc; đối chiếu mệnh đề với chữ trích | LoiChep | G2 |
| 4 | Chuẩn hóa Unicode, hoa thường, ký tự ẩn; tách token theo dấu câu; cụm một âm tiết có ngữ cảnh | NgonNgu, VanBan | G3, G4, D8 |
| 5 | Trích khẳng định từ văn (người, tuổi, năm, đồ vật, tri thức) rồi đối chiếu model; năm theo cảnh | VanBan (L6) | red team C01–C16 |
| 6 | Tri thức buộc kênh–có mặt; vật hủy; danh sách vật sinh tự động | HieuBiet, DoVat | D6, G5 |
| 7 | Tên người, tước theo năm phong, người cùng tên | TenNguoi (mới) | G15, RT-005..013 |
| 8 | Nơi chốn, ngày đường (cảnh báo khi chỉ có số suy) | DiaLy | RT-001, 002, 055 |
| 9 | Tháng, tháng nhuận | LichPhap | RT-035..041 |
| 10 | Gộp nhánh tầng thô; bản ghi nối; bỏ cắt 300 ký tự | TangTho | T |
| 11 | Sửa ca kỳ vọng sai; đưa 71 ca red team vào bench; runner hỗ trợ `van_rieng` | bench | — |
| 12 | Canon, GieoGat, Motif bản đầu | mới | G9, G14, G16 |

## 5. Chờ tác giả (đã vào mục mở hoặc sẽ vào ở vòng 9)

- Cho phép sinh bộ giữ kín G0, G2, G7, G8.
- 3 việc mục 6 KE-HOACH chưa vào mục mở (trên).
- Từ cấm một âm tiết "chào" (hồi 3); 5 từ lệch năm giữa các bảng; quyết định mức "pho_bien".
- Nguyễn Hoàng ở doanh Nguyễn Kim (hồi 2): không thấy trong nguồn đã tải.
- Trăng "mọc muộn" rồi "đã lặn" cùng đêm (hồi 2); trầm thành trong một lần chém (hồi 1).
- Ngưỡng luật gieo–gặt N, k; 67 mục canon chưa xếp bậc; 14 chi tiết gieo chưa thấy gặt.
- Các mục cũ: Hoằng Định 1600/1601, "áo dài" hồi 4, 22 mục tri thức mặc định, 3 `choTacGia`.
