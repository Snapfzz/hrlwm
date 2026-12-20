# EVAL-09 · World model vòng 9 → `tram-wm-v0.0.9`

Ngày 2026-12-13. Bản chấm đóng băng là `f1ec504` (`tram-wm-v0.0.9-rc.1`). Bench, đột biến, chấm độc lập và red team đều chạy trên bản này. Bản phát hành chỉ đổi chuỗi phiên bản.

**Kết luận: CHƯA ĐẠT nghiệm thu vòng 9.** `v0.0.9` là bản mốc đo. Số đo tăng rõ so với v0.0.8, nhưng không tiêu chí nghiệm thu nào của vòng 9 đạt.

## 1. Đã làm trong vòng 9

Các module mới và mở rộng:

| Module | Nội dung |
|---|---|
| `LoiChep` | Lời chép đã nạp vào Lean; dị bản bắt buộc có 13 nhóm; mốc xác lập trỏ về lời chép |
| `TenNguoi` (mới) | 27 người, 63 tên; tước theo năm phong; xử lý đồng danh và chữ húy; đối chiếu với `NhanVat` và tsv |
| `DiaLyBang` (mới), sinh bằng `packages/tools/sinh-dia-ly.py` | 37 địa điểm, 72 ngày đường (4 có nguồn); luật "không ở hai nơi" và luật khoảng cách trong văn |
| `LichPhap` | Tháng và tháng nhuận; `nghien-cuu/lich-phap/thang-nhuan.tsv` có 77 năm, 5 năm có nguồn; tháng của sự kiện |
| `Canon` (mới) | 94 mục |
| `GieoGat` (mới) | 45 mục; GG015 hạ xuống `choTacGiaGieo` và in ra công khai |
| `Motif` (mới) | 20 mô-típ, 455 lần xuất hiện |

Đo lường:

- `bench.py`: thêm kiểu `van_rieng`, họ RT, loại `neo_hong` ra khỏi mẫu số, `dump_loi` in mã lỗi khi build đỏ, chặn chạy khi `lean/` còn thay đổi chưa commit.
- Cổng `congTenKhop`: gỡ một nhóm khỏi TỔNG thì kiemtra thoát 1.
- `dot-bien.py`: thêm 11 lớp (67 đột biến); kế hoạch có 580 đột biến, 0 đột biến không áp dụng được; lớp G có lượt `--van`.
- Sửa ca kỳ vọng sai ở G5 và G6.

Tầng thô: thêm cột `nam_nguon`, cờ `dinh_viet` ba mức, cột `loai`, bản ghi nối, dòng "đã lọc" trong sổ cái, mẫu 100 dòng nhãn tay. **Giữ lại toàn bộ bản ghi**, đúng quyết định của tác giả.

## 2. Số đo

**Cổng:** `lake build` 129 job, 0 `sorry`. `kiemtra` in `TỔNG: 0 lỗi`, thoát 0. Chạy tất định và không cần mạng.

**Benchmark dev** (`danh-gia/bench/ket-qua/tram-wm-v0.0.9-rc.1.md`, Wilson 95%, không có điểm tổng):

| Họ | Nhạy v0.0.9 | Nhạy v0.0.8 | Đặc hiệu v0.0.9 | ≥ 0,95? |
|---|---|---|---|---|
| G0 | 10/11 = 90,9% [62,3–98,4] | 11/11 | 3/3 | chưa |
| G1 | 122/122 = 100% [96,9–100] | 122/122 | — | đạt |
| G2 | 14/14 = 100% [78,5–100] | 9/15 | 2/2 | đạt |
| G3 | 243/270 = 90,0% [85,8–93,0] | 83,5% | 702/702 | chưa |
| G4 | 272/305 = 89,2% [85,2–92,2] | 66,9% | 231/231 | chưa |
| G5 | 14/14 = 100% [78,5–100] | 10/10 | 5/6 = 83,3% | chưa (đặc hiệu) |
| G6 | 8/15 = 53,3% [30,1–75,2] | 46,7% | 2/2 | chưa |
| G7 | 60/60 = 100% [94,0–100] | 60/60 | 2/2 | đạt |
| G8 | 13/20 = 65,0% [43,3–81,9] | 65,0% | chưa có mẫu | chưa |
| RT (71 ca red team v0.0.8, chỉ dev) | 32/57 = 56,1% [43,3–68,2] | 1/57 | 6/10 = 60,0% | chưa |

Một số điểm cần đọc kèm bảng:

- **Neo hỏng:** G2-A04 và RT-012, 046, 063, 067 bị loại khỏi mẫu số vì neo của ca thử không còn khớp với văn. Đây là chỗ có thể làm số đẹp hơn thực tế; phải sửa ca ở vòng 10.
- **G0 giảm một ca** so với v0.0.8.
- **G5-N12** báo nhầm là phát hiện của model, không phải lỗi ca thử: tri thức gắn vào một cảnh chứng kiến có năm cố định.

**Bộ giữ kín:** vẫn chưa chạy. G0, G2, G7, G8 chưa dựng, vì lệnh sinh đang chờ tác giả cho phép. Không tính là PASS.

**Họ G9, G14, G16 chưa có.** Vì vậy tiêu chí nghiệm thu đầu tiên của vòng 9 chưa đo được.

**Đột biến** (`danh-gia/bench/dot-bien/tram-wm-v0.0.9-rc.1.md`, 580 đột biến):

| Cách tính | Kết quả |
|---|---|
| Diệt thô | **426/580 = 73,5% [69,7–76,9]** |
| Chặt: không tính diệt chỉ vì đầu ra khác (`diet-dau-ra` 8, `diet-van` 2) | 416/580 = 71,7% [67,9–75,2] |
| Bỏ hai lớp W, G (diệt do cách dựng) | 391/538 = 72,7% [68,8–76,3] |
| **So cùng 466 đột biến có ở cả hai vòng** | v0.0.8 288/466 = 61,8% [57,3–66,1] → v0.0.9 333/466 = **71,5% [67,2–75,4]** |
| "Trừ tương đương nghi ngờ" | 81,5%. **Không dùng**, cùng lý do như EVAL-08 |

Theo lớp:

- **Lớp mạnh:** D3 96,7%; W 22/22; TT, DL, GG 100%.
- **Lớp yếu:**
  - D8 (chất liệu, từ cấm) 44%.
  - D9 (nhân quả) 45%.
  - T (tầng thô lúc chạy) 51,4%.
  - D5 (khoảng trống) 53,3%.
  - MT 2/6.
  - LP 3/7.
  - G 13/20; tính chặt (chỉ đếm khi mã thoát hoặc TỔNG đổi) còn 5/20.
- **D1 sống 14:** đổi năm `hienTu`/`hienDen`, `sinh`, `coThat` của nhân vật phụ mà không luật nào chạm tới.
- **D2 sống 17:** phần lớn là thêm hoặc bớt `coMat`. Luật có mặt chưa đối chiếu với lời chép hay văn.

Lớp mới tổng cộng 48/67 = 71,6% [59,9–81,0]. Đột biến còn sống:

| Lớp | Đột biến sống |
|---|---|
| NN | NN-004, 007 |
| VH | VH-002, 005 |
| TR | TR-004, 005 |
| DC | DC-005 |
| TN | TN-003, 004 |
| LP | LP-002, 003, 004, 007 |
| CN | CN-001, 002 |
| MT | MT-001..004 |
| G | G-003, 004, 008, 011, 013, 017, 020 |

Các đột biến G sống là lỗ thật trong bộ thử. Ví dụ: chưa có phép thử nào chạy kiemtra khi TỔNG > 0, khi thiếu tệp văn hóa, hoặc khi danh sách lỗi dài hơn 50 mục.

**Checklist** (chấm độc lập `danh-gia/cham-09-doc-lap.md`): khoảng **62/146 ĐẠT** (vòng 8: 54). Đây là số ước lượng; không mục nào bị tụt.

**Red team v0.0.9** (`danh-gia/bench/red-team/v0.0.9.{md,jsonl}`, 90 ca):

- **63 ca có lỗi cài vào:**
  - 12 ca đối chứng, đều bị bắt.
  - Chỉ 2 đòn thật bị bắt (RT9-081, 089).
  - 1 đòn bị bắt nhưng sai lý do (RT9-086).
  - **48 ca lọt.**
- **27 ca văn sạch:** 10 ca đúng là sạch, **17 ca bị báo nhầm**.

Các ca này được chọn để chui vào lỗ, nên kết quả không phải độ nhạy. Chúng xác nhận các lỗ ở mục 3 là có thật.

## 3. Lỗ hổng chính (gộp chấm độc lập và red team)

1. **Lách khóa tri thức** (RT9-090): đặt `tacGiaQuyet := true` là qua cả `luatKhoaBiet` lẫn K5. Lỗ nặng nhất, vá trước tiên.
2. **Canon tin nguồn bịa** (RT9-082/083): chưa kiểm nguồn của mục T0. `mo_ta` chưa được đối chiếu với `SuKien.chet`. Chưa có luật cho bậc T1, T2, T4.
3. **Lịch tháng** (RT9-086/087/088): đổi năm nhuận hoặc tháng của sự kiện đều lọt. 72/77 năm chưa biết tháng.
4. **GieoGat và Motif:**
   - GieoGat chỉ có một luật và chấp nhận người biết đã chết (RT9-084).
   - Motif chấp nhận nội dung rỗng (`noi.isEmpty ||`, RT9-085).
   - GG015 nên sửa ở dữ liệu, không nên đọc lại văn tự do.
5. **Unicode lạ** (RT9-059..066): khoảng trắng hẹp, ký tự vô hình, chữ Cyrillic giống chữ Latin đều né được từ cấm.
6. **Văn người chết báo nhầm** (RT9-016..026):
   - Danh sách từ chỉ cái chết còn hẹp: "tạ thế", "nhắm mắt" lọt.
   - Báo nhầm cái chết của người khác hay con vật thành Côn chết.
   - Báo nhầm khi lời người đã chết được nhắc lại.
7. **Địa lý:**
   - Luật rỗng trên dữ liệu thật: 62/68 cảnh chưa có nơi chốn, không cảnh nào có tháng hay ngày.
   - Thiếu tên gọi khác: Kẻ Chợ, Đông Đô, Yên Trường, cửa Cầu Dừa.
   - Báo nhầm "một khắc sau khi nghe tin" thành khoảng cách đường đi.
8. **Khóa che logic:**
   - `chungKienCoMat` chỉ kiểm 1/22 mục tri thức mặc định.
   - `LoiChep.lean:832` có 11 mục `khoaChoTacGia`.
   - `khoangTrongChuaKhai` (`BangChung.lean:524`) chưa được gọi ở đâu.
9. **G6 nhân quả:**
   - GA-01, GA-05, GA-06, F11 vẫn lọt.
   - Model chưa có tầng "nguyên nhân cái chết".
10. **Tầng còn thiếu:**
    - Minh sử chưa chuyển thành lời chép.
    - Tầng thô Đại Việt: độ chính xác 82%, độ phủ 35%.
    - Văn hóa 40/150 mục; G4 còn lọt từ hiện đại ("chiến lược", "hệ thống", "thông tin").
    - Chưa có NgheVi, PhePhai, TinNguong, CungNhanVat, KinhTe.
11. **Rủi ro thổi số:**
    - Loại `neo_hong` khỏi mẫu số.
    - Ca bắt được mà không có mã lỗi vẫn tính là bắt.
    - W diệt do cách dựng.
    - G diệt chỉ vì đầu ra khác.
    - Lỗi biên dịch tính là diệt.

    EVAL này in cả số thô và số chặt. Vòng 10 phải có cách đo khử những điểm này.
12. **Báo nhầm khác:**
    - Dực quận công: TT16:61,63 ghi năm phong 1539, bảng tước dùng 1545 (RT9-009/010, đã vào mục mở).
    - Một số năm và tháng (RT9-047..051).
    - Hòa/Hoà khác dấu (RT9-075/076).

## 4. Tiêu chí nghiệm thu vòng 9

| Tiêu chí | Kết quả |
|---|---|
| G9, G14, G16 bắt 100%, 0 báo nhầm hồi 1–4 | **không đo được** (chưa có họ) |
| Đột biến toàn model ≥ 0,95 | **chưa**: 73,5% thô, 71,7% chặt |
| Văn hóa ≥ 150 mục | **chưa**: 40 |
| G4 nhạy ≥ 0,95 | **chưa**: 89,2% [85,2–92,2] |

## 5. Việc vòng 10 (ưu tiên theo số đo)

Vòng 10 **trước hết vá nền**, sau đó mới tới "Vị và trầm" (xem `KE-HOACH-WM.md`).

| # | Việc | Nâng |
|---|---|---|
| 1 | Bỏ đường lách `tacGiaQuyet`: chỉ khóa có chữ ký tác giả mới được miễn | RT9-090 |
| 2 | Canon: nguồn T0 phải trỏ về lời chép; `mo_ta` đối chiếu với `SuKien`; thêm luật T1, T2, T4 | RT9-082/083, CN |
| 3 | Chuẩn hóa Unicode đầy đủ: mọi loại khoảng trắng, ký tự vô hình, chữ giống nhau khác bảng mã | RT9-059..066, D8 |
| 4 | Văn người chết: mở rộng từ chỉ cái chết, xác định ai chết, trừ lời người chết được nhắc lại; địa lý: thêm tên gọi khác, "khắc" theo ngữ cảnh | RT9-016..040 |
| 5 | Luật tháng: kiểm tháng của sự kiện và năm nhuận theo nguồn | RT9-086..088, LP |
| 6 | Gọi `khoangTrongChuaKhai`; `chungKienCoMat` phủ đủ 22 mục; tầng nguyên nhân cái chết | D5, D6, G6 |
| 7 | GieoGat: luật người biết còn sống; Motif không nhận nội dung rỗng | RT9-084/085, MT |
| 8 | Ca thử cho cổng Main: TỔNG > 0, thiếu tệp, hơn 50 lỗi; luật cho D1 năm hiện diện, D2 có mặt | G, D1, D2 |
| 9 | `bench.py` nhận tệp red team làm đối số; dựng G9, G14, G16; sửa 5 neo hỏng; đo chặt mặc định | đo lường |
| 10 | Văn hóa lên 150; từ hiện đại cho G4; Minh sử thành lời chép | G4, VH |
| 11 | Sau đó: NgheVi, PhePhai, TinNguong, CungNhanVat, rồi tới v0.1.0 | — |

## 6. Chờ tác giả (đã vào mục mở)

- Cho phép sinh bộ giữ kín G0, G2, G7, G8.
- GG015: sửa dữ liệu hay giữ nguyên.
- Năm và tước:
  - Dực quận công 1539/1545; Lượng quốc công 1545/1551; Đoan quốc công 1593/1600.
  - Hạ Khê hầu và Trình Tuyền hầu; 維潭; Bình An vương; 忠厚侯; 阮演/阮潢.
- Thứ tự Trịnh Cối và Trịnh Tùng; Trần Cảo "đi tu".
- Lịch:
  - Năm nhuận 1539/1540 (chỉ có Minh sử); giá trị `thangBat`.
  - Gia Thái chuyển Quang Hưng năm 1578.
- Địa lý:
  - Nơi chốn cho 62 cảnh; 9 địa điểm chưa có vị trí.
  - Phe nào kiểm soát vùng nào theo từng năm.
- Ngưỡng N, k của luật gieo–gặt.
- Canon: 67 mục chưa xếp bậc; 5 mục `moChotCung`.
- 14 chi tiết gieo chưa thấy gặt.
- Các mục cũ: Hoằng Định 1600/1601, "áo dài" hồi 4, 22 mục tri thức mặc định, 3 `choTacGia`.
