# Ngôn ngữ lịch sử: từ vựng, từ cấm, tục ngữ

Thư mục này phục vụ mô hình thế giới của *Mỹ vị nhân gian* (Trần Côn, 1525–1601; Lê–Mạc, Trịnh–Nguyễn). Mục tiêu: biết từ nào được dùng thời đó, từ nào không được dùng, và tục ngữ nào có thể trích.

## Tệp

| Tệp | Số dòng | Nội dung |
|---|---|---|
| `tu-vung.tsv` | 386 | Từ vựng thời Lê–Mạc–Trịnh–Nguyễn, mỗi từ có mốc chứng cứ và mức tin cậy (`do_tin`) |
| `tu-cam.tsv` | 203 | Từ cấm (anachronism) với `muc_do` `loi` (108) hoặc `canh_bao` (95) |
| `ca-dao-tuc-ngu.tsv` | 1205 | Tục ngữ tách từ bản Huỳnh Tịnh Của 1897, có cờ lịch sử |
| `luat-de-xuat.md` | — | Đề xuất luật kiểm tra (chưa thêm vào `lean/`) |
| `van-ban/` | 3 tệp + `MANIFEST.tsv` | Văn bản PD đã tải. 11 dòng trong MANIFEST là liên kết hoặc tham chiếu, không có tệp |

## Phương pháp

1. **Nguồn PD tải được.** Chỉ tải bản OCR đọc được và có giấy phép công cộng theo năm xuất bản hoặc tác giả. Bản OCR hỏng bị bỏ, chỉ giữ liên kết.
2. **Kiểm từ vựng bằng tra khớp.** Mỗi từ trong danh sách ứng viên được tìm:
   - Trong mục từ (đầu dòng) của Génibrel 1898 và Trương Vĩnh Ký 1874. Khớp không dấu vì OCR làm mất dấu. Kết quả là "mục từ (OCR, không dấu)", chưa phải xác nhận đầy đủ.
   - Trong *Truyện Kiều* bản Nôm (`van-phong/van-ban/`), khớp có dấu, theo ranh giới từ. Đây chỉ là khớp dạng từ, chưa xét nghĩa. Mốc ghi "≤1820".
   - Trong tục ngữ HTC 1897 (`nguon/tuc-ngu-huynh-tinh-cua/`), khớp có dấu.
3. **Không bịa mốc.** Từ không khớp nguồn nào: `chung_som_nhat` = "chưa kiểm", `do_tin` = `pho_bien`. Mốc ghi "≤X" là giới hạn trên, không phải mốc sớm nhất.
4. **Tu-cam dựa trên kiến thức tổng hợp** về từ vựng lịch sử và vay mượn (Hán-Việt hiện đại qua tiếng Nhật, vay Pháp, du nhập từ châu Mỹ). Không đối chiếu nguyên bản trong vòng này. Mốc năm là ước lượng (`nam_uoc_chung`). Từ không có trong Génibrel 1898 hay Trương Vĩnh Ký 1874 được ghi `vang`, nhưng vắng mặt không phải bằng chứng.
5. **Tục ngữ.** Tách tự động: dòng đầu kết thúc bằng dấu câu, dòng sau là lời giải thích. Có 1205 mục. Loại: `tuc_ngu` 745, `thanh_ngu` 444, `cau_do` 16. Cờ lịch sử chỉ bắt được 3 mục (súng). Chủ đề gán bằng từ khóa, nên 597 mục ở nhóm `khac` và còn thô.

**Ghi nhận về năm:** `nam_ghi` (1897) là năm ghi chép, không phải năm ra đời. Tục ngữ có thể xưa hơn nhiều.

## Nguồn đã tải (`van-ban/`)

| Tệp | Cỡ (byte) | Nguồn | Giấy phép |
|---|---|---|---|
| `genibrel-dictionnaire-1898-ia.txt` | 4 705 593 | archive.org, Génibrel *Dictionnaire annamite-français* (1898), OCR | Công cộng theo năm (1898); tác giả chưa xác minh chính xác |
| `truong-vinh-ky-dict-1874-ia.txt` | 655 995 | archive.org, *Dictionnaire élémentaire annamite-français* (1874), OCR | Công cộng (ghi trên item); tác giả theo siêu dữ liệu là Le Grand de La Liraÿe, chưa xác minh |
| `chinh-phu-ngam-dang-tran-con-wikisource.txt` | 28 425 | Wikisource vi, bản Hán của Đặng Trần Côn (1741) | Tác giả mất trước 1955; bản chép CC BY-SA 4.0 |

Ghi chú: tệp Génibrel và Trương Vĩnh Ký là OCR, dấu thanh hỏng nhiều. Dùng để tra cứu, không trích làm chính văn.

**Tục ngữ 1897** đã có sẵn ở `nguon/tuc-ngu-huynh-tinh-cua/`, không sao chép vào đây.

## Link, không tải

- **de Rhodes 1651**, *Dictionarium Annamiticum Lusitanum et Latinum*: archive.org `bub_gb_2pgVF_I2b-0C` và `bub_gb_h7rptrzb91sC` (công cộng). OCR hỏng nặng, chữ bị thay bằng ký tự Cyrillic. Cathechismus 1651 (`bub_gb_p8UC5ZZ21Q8C`) cũng hỏng ở đoạn kiểm.
- **Chỉ nam ngọc âm giải nghĩa** (1641 theo archive.org): `chi-nam-ngoc-am-giai-nghia-hia`. OCR không có chữ Hán/Nôm đọc được.
- **Pigneaux 1772**, *Dictionarium Anamitico-Latinum*: `DictionariumAnamiticoLatinumPigneaux`. Chữ viết tay, OCR hỏng. Đây là nguồn thế kỷ 18 quan trọng nhất còn lại, nên đáng xử lý thủ công hoặc đối chiếu bản số hóa khác (Gallica, BnF).
- **Cung oán ngâm khúc, bản Nordemann 1905**: Wikisource vi chỉ nhúng trang PDF, không có chữ trong wikitext.
- **Taberd 1838** và **Huỳnh Tịnh Của, Đại Nam quốc âm tự vị** (1895–96): không tìm thấy bản số hóa dùng được trong lần tìm này.
- **Rhodes 1991** và *Từ điển Việt–Bồ–La* (CC BY-NC-ND): hiện đại, bị loại khỏi kho.

## Không tìm thấy trên Wikisource vi

Các tiêu đề sau trả về "không có trang" khi tra trực tiếp: *Quốc âm thi tập*, *Bạch Vân quốc ngữ thi tập*, *Hồng Đức quốc âm thi tập*, *Thiên Nam ngữ lục*, *Nhật dụng thường đàm*, *Đại Nam quốc âm tự vị*, *Việt Nam phong sử*, *Nam phong giải trào*, *Thanh Hóa quan phong*, *Tục ngữ phong dao* (Nguyễn Văn Ngọc). Chưa biết có tên khác. Chức năng tìm kiếm của Wikisource bị quá tải (`cirrussearch-too-busy`) nên không dò được.

Nguồn đã tải theo giới hạn tốc độ: ≥3 giây giữa các yêu cầu, lùi dần khi gặp 429. Gặp 429 liên tục ngay từ đầu, nên một số tra cứu trễ.

## Khoảng trống cho vòng 9

1. **Không có văn bản thế kỷ 16–17 đọc được.** Không có Nôm thế kỷ 16 (*Quốc âm thi tập*, *Bạch Vân quốc ngữ thi tập*), không có bản Rhodes dùng được. Mốc sớm nhất hiện là 1741 (Hán) và ≤1820 (Kiều). Mọi mốc sớm hơn đều là ước đoán chưa kiểm. Hướng: tìm bản số hóa *Quốc âm thi tập* qua Hán-Nôm (Viện Hán Nôm, thư viện Đại học Harvard/Paris). Nếu không có văn bản OCR sạch, cần nhập tay từ hình ảnh.
2. **Pigneaux 1772 và Chỉ nam ngọc âm** là nguồn quan trọng nhưng OCR không dùng được. Cần bản đã phiên âm sạch.
3. **Ca dao** (dạng bốn chữ, lục bát) không có trong kho. Chỉ có tục ngữ. Cần một tệp ca dao PD (ví dụ bản Nguyễn Văn Ngọc 1928 nếu có số hóa; tác giả mất 1942, công cộng theo cả luật Mỹ và Việt Nam).
4. **Tu-cam chưa kiểm bằng nguyên bản.** Mốc năm là ước lượng. Cần chuyên gia ngôn ngữ lịch sử đối chiếu, đặc biệt các mục `canh_bao` về ớt, thuốc lá, súng, tiêu, ngô.
5. **Bảng xưng hô và chức tước theo triều** (đề xuất trong `luat-de-xuat.md`) chưa lập. Cần sử liệu (TT16–18, Khâm định) để điền.
6. **Cờ vùng.** Chỉ bắt được một lần nhắc Trịnh trong tục ngữ. Thuận Hóa và Quảng Nam hầu như không có trong tục ngữ HTC.
7. **Chủ đề tục ngữ** gán bằng từ khóa. Cần duyệt tay, đặc biệt các mục `khac` (597).
