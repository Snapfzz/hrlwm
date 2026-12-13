# Lời chép đề xuất, vòng 9

Tệp dữ liệu: `de-xuat-v9.tsv` (88 dòng, có header). Đây là đề xuất: chưa sửa `instances/mortal-world/lean/MortalWorld/Chronicles.lean`, chưa đưa vào `BangChung.lean`. Tác giả hoặc người chịu trách nhiệm model quyết định bước tiếp theo.

## Kết quả

- 88 lời chép mới. Cộng 25 lời chép có sẵn trong `LoiChep.lean`, tổng 113 (đạt ≥ 100).
- Độ phủ mốc xác lập: 34/34. Gồm 28 mốc trong `BangChung.lean` (`mocSu`, trạng thái `xacLap`) và 6 mốc trong `LoiChep.lean` (`mocLC`). Hai mốc `mocSu` (`macDangDungMat`, `tranIchTacMat`) và 6 mốc `mocLC` dùng lời chép có sẵn; 26 mốc `mocSu` có lời chép mới.
- 17 mốc xác lập chỉ có một nguồn: `tranCaoDayBinh`, `trungHauTron`, `vanLai`, `trangTongMat`, `thanPhu1555`, `anhTongLen`, `kinhDienMat`, `coiMat`, `layThangLong`, `binhAnVuong`, `phanNganMat`, `hoangMat`, `tungMat` (chỉ TT); `hoangVeNam1600`, `luyThay`, `duyTuMat` (chỉ DNTL); `ngocBaoMat` (chỉ DNLT). Các mốc này cần tác giả biết là căn cứ một chính sử.
- Dị bản: 8 nhóm mới, 22 dòng (DB-01 đến DB-08). Trong bộ này không gặp dị bản về năm; dị bản năm có sẵn là Mạc Đăng Dung mất (1541 và 1543), đã nằm trong `LoiChep.lean`. Dị bản về số lượng chưa tra có hệ thống, nên không tuyên bố là không có.
- Nguyễn Hoàng ở doanh Nguyễn Kim trong 1540s: không thấy trong các nguồn đã tải. Chi tiết ở mục riêng bên dưới.

## Cách làm

1. Nguồn đọc: `instances/mortal-world/research/sources/`.
   - `toan-thu/本紀卷之十五…十八.txt` là bản chuẩn. Các tệp `toan-thu-ban-ky-tuc-bien-16/17/18.txt` là bản sao đúng từng byte, không dùng để đếm lại.
   - `cuong-muc/`, `dntl-tien-bien/`, `dnlt-tien-bien/`, `minh-su-an-nam/`.
   - `kanripo/`: chỉ một trường hợp, không đưa vào (xem mục "không đưa vào").
2. Dòng: dòng thứ n tách bằng `\n`, đếm từ 1, như `ban-ghi/README.md`.
3. sha1: hash của byte dòng gốc, không kể `\n`. Đây là cách `core/tools/build-records.py` tính (đã kiểm: sha1 của dòng có `\n` cuối sẽ không khớp).
4. Kiểm tự động, cho từng dòng:
   - trích có trong đúng dòng ghi, kiểm bằng `grep -F -n` lại một lần độc lập sau khi dựng: 88/88 đạt;
   - sha1 khớp dòng `ma` tương ứng trong `ban-ghi.tsv`: 88/88 đạt;
   - trích ≥ 6 chữ Hán: 88/88 đạt;
   - năm: nếu `kieu_muc` ∈ {tt, dntl, cm, minhYL, bangNam} thì năm bản ghi phải nằm trong khoảng `nam_tu`–`nam_den`. Nếu không (`nienHieu`, `chuaRo`) thì phải có năm sửa tay (`nam_sua_cum`) có trong dòng và trong khoảng. Có 4 dòng dùng năm sửa tay: `lc.v9.023` (DNTL, can chi 乙巳 trong dòng), `lc.v9.059` (DNLT, 丙戌秋), `lc.v9.060` và `lc.v9.061` (Minh, 萬曆十九年 và 明年冬).
5. Cột `nam_nguon` lấy từ đầu mục gần nhất trước dòng (`'''…'''` ở TT, `{{annotate|…}}` hoặc niên hiệu ở CM và DNTL, `=={{YL|…}}==` ở Minh). Với dòng sửa tay, đó là chữ đối chiếu.
6. Mệnh đề (`menh_de`) dùng `MenhDeCK` hiện có khi được (`lenNgoi`, `mat`, `hang`, `phong`, `gayLoan`). Các hàm khác đánh dấu `menh_de_ctor_moi = Y`: 50 dòng. Đề xuất gom về nhóm: đánh/chỉ huy (`xuatQuan`, `thamChien`, `chiHuy`, `danhDep`, `tienDanh`, `tanCong`, `xamLan`, `tienQuan`); di chuyển (`troVe`, `tronVe`, `tron`, `roiDoThanh`, `nhapTrieu`, `trieu`, `guiThu`); bắt và giết (`sat`, `biBat`, `truyBat`); lập và tôn (`timThay`, `hanhDien`, `moiVaoDoanh`, `khuyen`); xây (`xayLuy`, `botThanh`, `doiDinh`, `chuyenDinh`).
7. Tên người không có trong enum `Nguoi` (`CoBan.lean`): `leTrangTong`, `leDuyTan` (維潭, nhận dạng theo cách gọi thông dụng), `thuongDe_NguyenPhucNguyen` (chủ thể "上" trong DNTL quyển 2, đọc là Nguyễn Phúc Nguyên, chưa đối chiếu thêm), `vuTrinh` (武眞), `vuaLe` (vua sai bắt Trần Thăng 陳昇 trong TT15 dòng 405), `nguoiKhac` (chủ thể trong CM dòng 221). Các tên này cần thêm vào enum nếu luật dùng chúng.

## Không đưa vào

- Trích không grep được: 0 dòng (đã kiểm).
- Hồi cố không có năm trong bản ghi (`chuaRo` hoặc không có đầu mục): TT16 dòng 13 (阮淦 避居清華); DNTL 卷01 dòng 31 (Hoàng hai tuổi, để ở nhà 阮於己; không có năm); DNLT 卷2 dòng 13 (汪 bị 檢 hại, `〈年缺。〉`).
- `kanripo/KR2k0037.txt` dòng 1773 (陳暠 作亂 弒瀅, 正徳十一年): cách đọc câu chưa chắc (chủ thể của 弒 có thể là 黎瀅). Chưa đưa vào. Không đọc nó như dị bản với TT15 dòng 224 (鄭惟㦃弑帝) cho đến khi người có chuyên môn xác nhận.
- `ung-vien/`: không phải nguồn theo `ban-ghi/README.md`, dù có chứa 阮潢.
- Dòng TT15 dòng 224 (鄭惟㦃弑帝): ngoài các mốc xác lập, không đưa vào.

## Giới hạn cần biết

- Hai dòng có trích nằm sau 300 ký tự đầu của văn bản bản ghi, nên `luatLoiChepTho` (chỉ đọc `van`, cắt 300 ký tự) sẽ báo lỗi dù trích có thật trong tệp: `lc.v9.066` (TT17, 遂棄昇龍城，渡珥河至菩提) và `lc.v9.083` (TT18, 護王至靑威縣靑春館). Hai cách sửa: tầng thô lưu dòng đầy đủ, hoặc luật đọc dòng gốc. Dữ liệu không bị đổi.
- Năm của các dòng DNTL và CM lấy từ đầu mục trong bản ghi (`tt`, `dntl`, `cm`) nên tin được. Các dòng DNLT và Minh dùng năm sửa tay hoặc khoảng.
- Tên và cách gọi của Trịnh Tùng (鄭松 trong TT và CM, 平安王 trong TT18) và Mạc Mậu Hợp (莫茂洽 trong TT17 và Minh) được đối chiếu thủ công.

## Danh sách dị bản

| Nhóm | Năm | Lệch ở đâu | Các dòng |
|---|---|---|---|
| DB-01 tên Trung Hậu hầu | 1543 | TT16 ghi 忠厚侯缺名; CM ghi 忠厚侯楊執一 (tên) | lc.v9.021, lc.v9.022 |
| DB-02 người hạ độc Nguyễn Kim | 1545 | TT16 忠厚侯 (mời vào doanh); CM 楊執一 (mời); DNTL 名忠 (hạ độc, khuyết họ) | lc.v9.023, lc.v9.024, lc.v9.028 |
| DB-03 người kế nghiệp Trịnh Kiểm | 1570 | TT16 dòng 385: 長子 鄭檜 nối quyền; CM dòng 207: 子檜 代領其軍; DNTL dòng 59: 次子松 (Trịnh Tùng) nối | lc.v9.047, lc.v9.048, lc.v9.049 |
| DB-04 chủ thể đầu hàng Mạc | 1570 | TT16 dòng 402: 鄭檜 cùng mẹ và gia quyến đầu hàng; CM dòng 221: 布政人立郡公立 đầu hàng, không phải 鄭檜 | lc.v9.046, lc.v9.050 |
| DB-05 tác nhân và cách Mạc Mậu Hợp mất | 1592 | TT17 dòng 334 và CM dòng 311: bắt rồi chém/bêu ở Bồ Đề (TT17 dòng 334 kèm 武郡公 chở về); Minh An Nam truyện dòng 126: 鄭松 襲殺 (nội ứng là thổ nhân), không nêu nơi | lc.v9.061, lc.v9.063, lc.v9.064, lc.v9.065 |
| DB-06 tước Nguyễn Hoàng ra Bắc | 1593 | TT17 dòng 355: 太傅端郡公; CM quyển 30 dòng 29: 太尉端國公 | lc.v9.067, lc.v9.068 |
| DB-07 tác nhân và cách trở về, Phan Ngạn | 1600 | TT18 dòng 18: 阮潢 陰使 潘彥 làm phản rồi 潛回順化 (lén về); DNTL dòng 139: 黎將 潘彥 phản, 上 (Hoàng) 進討 rồi 由海道駛回順化 | lc.v9.074, lc.v9.077, lc.v9.080, lc.v9.081 |
| DB-08 tên người trấn Thuận Hóa | 1558 | TT16 dòng 247: 次子端郡公阮演; DNTL quyển 1 dòng 9 ghi 諱潢, TT17 dòng 355 ghi 阮潢 (tên Hoàng). Cùng năm 1558; tháng 11 (TT16) và 冬十月 (DNTL dòng 33) | lc.v9.040, lc.v9.042 |

Không tính là dị bản (hai giai đoạn của cùng một việc hoặc không lệch thật):
- TT18 dòng 20: 彥 射殺 裴文奎 trước, rồi 文奎妻 兵 射殺 彥 sau. Đây là hai giai đoạn, không phải hai cách kể.
- Minh An Nam truyện dòng 126 (萬曆十九年, 1591): 維潭 cử binh đánh 茂洽. Đây là giai đoạn trước của chuỗi 1591–1592.
- CM quyển 29 dòng 23: CM ghi 帝避于蔗田 nhưng không chép việc bức như TT17 dòng 19. CM không nói tới, nên không phải dị bản.
- 鄭松 và 平安王 là cùng một người (Trịnh Tùng); 阮凱康 (太尉端國公, TT16 dòng 159 và 182) là người phía Mạc, không phải Nguyễn Hoàng.

Dị bản có sẵn trong `LoiChep.lean` (không tính lại): 1285/1286 (An Nam quốc vương), 1541/1543 (Mạc Đăng Dung mất), 1540/1537 (Minh, Mạc hàng), 1516 (tên dòng dõi Trần Cảo).

## Nguyễn Hoàng ở doanh/quân Nguyễn Kim (khoảng 1540s): không thấy

Kết luận: không thấy trong các nguồn đã tải. Đây không phải bằng chứng phủ định: thiếu bản ghi không chứng minh việc không xảy ra.

Đã kiểm:
- DNTL quyển 1 dòng 9 (chính Hoàng): 姓阮氏，諱潢，…聖誕乙酉年 (嘉靖四年 = 1525), 肇祖靖皇帝第二子. Đây là nguồn sinh năm 1525, khớp `NhanVat.lean`.
- DNTL quyển 1 dòng 15: Nguyễn Kim 避于哀牢國 (không nêu Hoàng).
- DNTL quyển 1 dòng 31: 肇祖避莫，赴哀牢時，上年甫二歲，留養於太傅阮於己家. Hoàng ở nhà 阮於己, không theo cha vào Ai Lao. Tuổi hai, suy từ năm sinh 1525, tương ứng khoảng 1527; đây là suy luận, không phải năm chép.
- TT16 dòng 110 (1543): 太師興國公阮淦 猶在哀牢, không nêu Hoàng. TT16 dòng 124 (1545): Nguyễn Kim bị đầu độc, không nêu Hoàng.
- TT16 dòng 159 (1549) và 182 (1552): 太尉端國公阮凱康 là tướng phía Mạc, trùng tước 端國公 với Hoàng nhưng là người khác.
- DNTL quyển 1 dòng 9 nêu Hoàng là con thứ hai của Nguyễn Kim, không nêu năm hay việc quân. Mục đầu tiên ghi Hoàng làm việc là TT16 dòng 247 và DNTL quyển 1 dòng 33 (cùng năm 1558: trấn Thuận Hóa). CM quyển 28 dòng 101 (sau 順平元年 = 1549) hồi cố 進封端郡公 và không nêu việc ở doanh.
- Minh sử An Nam truyện và Kanripo: không có 阮潢 gắn với Nguyễn Kim.
- DNLT: không có 潢 (Hoàng).
- `ung-vien/` có 阮潢 nhưng không phải nguồn.

Gợi ý cho tác giả: nếu muốn khẳng định 1540s, cần nguồn ngoài corpus hiện tại (ví dụ Lịch triều hiến chương loại chí hoặc Hoàng Lê nhất thống chí, đều không có trong `nguon/`). Nếu không có, nên giữ Hoàng ở Ai Lao chỉ như trẻ được nuôi ở nhà 阮於己 (DNTL dòng 31) và ghi việc tham gia quân Nguyễn từ 1558 (TT16 dòng 247).

## Việc tiếp theo, không làm trong vòng này

- Quyết định về tên (DB-01, DB-02, DB-08) và kế nghiệp (DB-03) là việc tác giả. Lean chỉ đánh dấu, không chọn.
- Thêm các hàm mệnh đề mới vào `MenhDeCK` và các tên người vào `Nguoi`, nếu muốn các lời chép này được luật kiểm.
- Sửa tầng thô hoặc luật để đọc dòng gốc (lc.v9.066, lc.v9.083).
- Chưa làm: giả thuyết `macChemTranCung`, `nbkVeAm`, `nbkMat`, `nguyenUongMat` (chỉ có một dòng cho giả thuyết; có thể bổ sung sau).
