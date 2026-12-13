# Địa lý phía Bắc và đường đi, 1516–1601

Thư mục này là đầu vào cho luật "không ở hai nơi" và cho họ G đường đi trong vòng 9 (`KE-HOACH-WM.md`, mục Địa lý). Phạm vi: trị sở, kinh đô, hành dinh, cảng, bến và các điểm có trong `instances/mortal-world/lean/MortalWorld/Events.lean`, `DiaLy.lean` và `DonVi.lean`. Không sửa `lean/`, `hoi-vi/` hay dàn ý.

## Đầu ra

| Tệp | Nội dung |
|---|---|
| `dia-diem.tsv` | 37 địa điểm. Cột: tên lúc đó, tên nay, loại, vĩ độ, kinh độ, trạng thái toạ độ, trấn/xứ, phe theo năm, nguồn, locator, trạng thái |
| `ngay-duong.tsv` | 69 cặp × phương thức. Cột `loai` là `nguon` (1 dòng) hoặc `suy` (68 dòng). Cột `nguon` và `locator` ghi cho dòng `nguon`; dòng `suy` ghi công thức và giả định trong `gia_dinh` |

Kết quả lượt một: 1 cặp có nguồn (Vạn Lại → Thăng Long, TT17). 68 cặp là suy.
Kết quả lượt hai: 4 dòng `nguon`, trong đó 3 có số ngày, 1 không định lượng được (xem mục "Lượt hai").

## Cách làm

**Nguồn trong kho** (`instances/mortal-world/research/sources/`):

- *Đại Việt sử ký toàn thư* bản kỷ quyển 16, 17, 18 (TT16–18). Dùng bản Wikisource: `https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十六`, `…十七`, `…十八`.
- *Đại Nam thực lục tiền biên* (ĐNTL): `https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編`. Chưa đọc quyển 1–2 để tìm ngày đường năm 1558. Đây là khoảng trống, xem dưới.
- *Đại Nam nhất thống chí* (DNNTC): quyển 1 (Kinh sư) và quyển 10 (Phú Yên, 富安). Dùng để tham khảo khoảng cách về kinh đô.
- *Tinh sà thắng lãm* (1436) và *Thù vực chu tư lục* (1574) để suy tốc độ thuyền thuận gió. Thù vực quyển 7 có dòng "順風半月程", nhưng chưa xác định được dòng này nói về vùng nào, nên không dùng.
- Borri, *Relatione… Cochin-China* (EEBO A04899) để tham khảo tốc độ voi và độ dài bờ biển Đàng Trong.
- Dữ liệu hành chính trong `instances/mortal-world/lean/MortalWorld/Units.lean` và `DiaLy.lean`.

**Web** (chỉ nguồn công khai, có URL):

- Vạn Lại–Yên Trường: thuộc Thuận Minh và Thọ Lập, Thọ Xuân, Thanh Hóa. Nguồn: `https://nhandan.vn/kinh-do-van-lai-yen-truong-trong-lich-su-vuong-trieu-le-post679862.html`; `https://vjol.info.vn/DHHD/article/view/102755`.
- Tây Đô (Thành nhà Hồ): xã Tây Giai, Vĩnh Lộc, Thanh Hóa, cách TP Thanh Hóa khoảng 45 km. Nguồn: `https://mia.vn/cam-nang-du-lich/thanh-nha-ho-thanh-luy-bang-da-hiem-hoi-con-sot-lai-11840`.
- Cửa Thần Phù: nay cách biển hơn 10 km. Nguồn: `https://daidoanket.vn/qua-cua-than-phu-10279605.html`; `https://baovanhoa.vn/van-hoa/cua-than-phu-dau-tich-mot-cua-bien-xua-274794.html`.
- Không tìm thấy: Cổ Lộng, cửa Đại An (Phan Ngạn 1600), Vân Đồn, Phố Hiến, Hội An (thời 16c), Lôi Dương, Bố Vệ, Đại Lại, Hoàng Giang.

**Toạ độ.** Phần lớn toạ độ là ước lượng từ hiểu biết chung về vị trí thị xã và huyện, không đối chiếu được với URL. Mọi toạ độ được ghi `xấp xỉ, chưa đối chiếu` hoặc `unverified`. Không dùng toạ độ này để kết luận thứ tự ngày khi khoảng cách dưới 20 km.

## Công thức và giả định của dòng `suy`

Khoảng cách `d` là đường chim bay giữa hai toạ độ (công thức haversine, R = 6371 km). Hệ số đường `k` và tốc độ `v` (km/ngày):

| Phương thức | k | v tối đa (ngày tối thiểu) | v thường | Căn cứ |
|---|---|---|---|---|
| đi bộ | 1,3 | 40 | 25 | Giả định, chưa có nguồn đo |
| ngựa | 1,3 | 70 | 45 | Giả định |
| hành quân (có voi, hậu cần) | 1,3 | 25 | 15 | Giả định. Xem phần bên dưới |
| thuyền sông | 1,15 | 60 | 35 | Giả định |
| thuyền biển | 1,05 | 150 | 80 | v tối đa suy từ *Tinh sà thắng lãm*: "福建五虎門開洋… 順風十晝夜到占城", khoảng 1.600 km / 10 ngày ≈ 160 km/ngày. v thường lấy bằng một nửa, giả định |

Ngày tối thiểu = `ceil(d·k / v_tối đa)`, ngày thường = `ceil(d·k / v_thường)`.

**Một điểm sai lệch cần biết.** Hành quân suy ra khoảng 11 ngày cho Vạn Lại → Thăng Long. TT17 ghi đoàn vua khởi hành từ Vạn Lại vào tháng 3 và tới Thăng Long ngày 16 tháng 4 (có dừng ở Thanh Uy). Thời gian đo được gấp ba đến bốn lần số suy. Vì vậy, với đoàn lớn, không dùng suy hành quân làm cận dưới. Các dòng hành quân đã được chú thích như vậy.

**Dòng `nguon` lượt một:** Vạn Lại → Thăng Long, hành quân, TT17 (năm 1592, theo mạch quyển 17): "帝自萬賴行在，三月起程，渡西都城，…一箇月至靑威縣駐軍… 四月十六日，帝登正殿". Ngày khởi hành chỉ ghi "tháng 3". Cận dưới 16 ngày (nếu khởi hành 31 tháng 3), thường 40 ngày. Chưa đối chiếu ngày dương lịch và chưa định vị Thanh Uy.

## Đề xuất luật cho model (viết dạng văn, không phải Lean)

**Luật 1: không ở hai nơi.** Nếu một người có mặt ở điểm A vào ngày `t_A` và ở điểm B vào ngày `t_B`, thì `|t_B − t_A|` phải không nhỏ hơn số ngày tối thiểu của phương thức nhanh nhất mà người đó có thể dùng giữa A và B. Chỉ áp dụng cứng với dòng `nguon`. Với dòng `suy`, chỉ cảnh báo, và chỉ cảnh báo khi vi phạm vượt quá gấp đôi số ngày tối thiểu, vì toạ độ và tốc độ còn giả định. Phải ghi cả phương thức đã dùng để biết cặp nào được phép.

Ví dụ thử áp dụng: Tây Đô và Thăng Long cách khoảng 114 km theo đường chim bay. Nếu một cảnh ghi nhân vật có mặt ở Tây Đô ngày 1 và ở Thăng Long ngày 2 mà không có phương thức nhanh hơn đi bộ, thì vi phạm. Ngày tối thiểu đi ngựa là 3 ngày, vì vậy cảnh này bị bắt.

**Luật 2: mùa gió với thuyền biển.** Thuyền biển từ Bắc vào Nam (Thần Phù, Linh Trường, Vân Đồn tới Cửa Việt, Hội An) chỉ đi được khi có gió đúng hướng, tức gió bấc về mùa đông, và đi ngược lại vào mùa hè với gió nam. Các mốc tháng cụ thể trong kho chưa có nguồn, phải đối chiếu trước khi đưa vào model. Ngoài mùa gió, ngày đường thuyền biển nhân với hệ số ít nhất là 2, hoặc cấm hẳn nếu cảnh nói rõ chờ gió. Nguồn tốt cho luật này là *Tinh sà thắng lãm* (ngày thuận gió) và Borri (biển Đàng Trong), chưa đủ để chốt.

**Luật 3: mùa lũ.** Nguồn ghi lũ ở vùng Thanh Hóa (清華) và Tây Đô: TT16, đoạn "八月，淸華，乂安洪水漲溢，堤路破潰…西都城中爲之陷沒" (năm chưa chốt trong bản ghi này), và TT17, đoạn "秋，七月二日，大水潦" cùng việc "西都城沒溺于水" (năm chưa chốt trong bản ghi này, cần đối chiếu). Đề xuất: trong các tháng 7–9, đường thủy nội địa Thanh Hóa được tính chậm đi hoặc đứt, và các cảnh hành quân ở vùng này cần ghi rõ mùa. Đây là luật chỉ nên áp dụng trong vùng đã có nguồn, không áp cho miền Bắc chưa có dữ liệu.

## Chỗ còn thiếu

1. **Chưa định vị:** Cổ Lộng, Bố Vệ, Đại Lại, Lôi Dương, Hoàng Giang, Thanh Uy (青威). Không có cặp đường nào cho Cổ Lộng, Bố Vệ, Lôi Dương và Đại An.
2. **Ngày đường có nguồn gần như không có.** Chỉ có một dòng. TT16–18 ghi chủ yếu là "nhiều ngày", "một tháng", "mười ngày", và tất cả gắn với tuyến chưa định vị.
3. **Đường thủy.** Chưa có nguồn nào cho sông nối Vạn Lại với Thăng Long, hay cửa Thần Phù với Thanh Hóa.
4. **ĐNTL quyển 1–2** (1558, Nguyễn Hoàng vào Thuận Hóa): chưa đọc để tìm ngày đường. Đây là việc nên làm tiếp.
5. **DNNTC** ghi khoảng cách về kinh đô bằng lý (Phú Yên, 富安: 731 lý về kinh). Chưa tìm được hệ đổi lý sang km đã kiểm, và con số không khớp đường chim bay. Không dùng cho ngày đường.
6. **Borri** ghi voi đi "12 leagues a day". Với league Bồ Đào Nha khoảng 5,5 km thì bằng khoảng 66 km/ngày, cao hơn mọi suy. Chưa đưa vào bảng, chỉ ghi lại để tham khảo.
7. **Phe theo năm.** Sơn Nam, Kinh Bắc, Lạng Sơn và Hải Dương biến đổi nhiều lần trong 1527–1592. Cột phe ghi "chưa chốt theo năm" thay vì đoán.
8. **Ba điểm vẫn trùng toạ độ** (Vạn Lại và Yên Trường, Cầu Dừa và Cầu Dền với Thăng Long). Đây là có chủ đích, và không tạo cặp đường.
9. **Chữ 安場** trong TT dùng cho cả Yên Trường lẫn một đơn vị khác ở biên. Khi dựng model, phải tách theo ngữ cảnh.
10. **Thuận Quảng.** Dữ liệu trong `DonVi.lean` mới chỉ đến 1570 và 1604, chưa có địa điểm cụ thể cho Ái Tử, Quảng Bình, Cửa Việt ngoài nguồn phụ.

## Ghi chú về phần không được làm

Không sửa `lean/`, `hoi-vi/`, dàn ý. Không ghi tên model vào tệp. Không commit, không push. Không đưa vào sổ tham số các số liệu chưa đối chiếu.

## Lượt hai: quét ĐNTL, Toàn thư, ký sự phương Tây

### Đã quét

- **ĐNTL tiền biên quyển 1–2** (`nguon/dntl-tien-bien/卷01.txt`, `卷02.txt`). Có nhiều mốc tháng (ví dụ 戊午元年冬十月, 上初鎮順化, 建營於愛子; 庚子四十三年夏五月, 上遷自東都, "由海道駛回順化"; 壬申十五年秋七月, 莫將立暴 đem 60 thuyền vào, 次于愛子江). **Không có chuyến nào ghi số ngày đi, hoặc cả ngày đi lẫn ngày đến.** Có thể dùng như khung tháng để kiểm bất đồng, không dùng để tính ngày đường.
- **Toàn thư bản kỷ 16–18** (`nguon/toan-thu/本紀卷之十六…十八.txt`). Các tệp `toan-thu-ban-ky-tuc-bien-*.txt` trùng cỡ với bản trong `toan-thu/` nên không quét lặp. Quét câu có 起程, 出兵, 進發, 至…營, 兼行, 日夜, 日至, 日到. Được 56 câu; hầu hết chỉ có một đầu (điểm đến hoặc ngày), không đủ hai đầu. Thử quy can chi ngày ra số ngày: chỉ tìm được một câu có can chi ngày (八月十四日戊午, nơi mất của 范篤), không có hành trình, nên hướng này không cho cặp nào.
- **Ký sự phương Tây:**
  - Borri (`eebo/A04899.txt`): "His ordinary trauell, is 12. leagues a day" nói về **voi**. Bờ biển Đàng Trong dài "aboue an hundred Leagues" từ Chiêm Thành tới khoảng 17°N. Không có ngày đi giữa hai điểm.
  - Cocks, *Diary* 1614–1617 (`van-ban/cocks-diary-1-*`, `-2-`): có ngày rời cảng nhưng không có ngày về. Ví dụ: "18th March, 1614" tàu thuyền buôn (junk) của Tempest Peacock đi Cochinchina, nơi Peacock bị giết, và Carwarden chết trên đường về. Chỉ có tháng, không có số ngày.
  - Morga (`van-ban/morga-*`): "to the kingdom of Cambodia, which is usually a voyage of eight days" (1596). Đây là Campuchia, ngoài danh sách điểm đã chọn, không đưa vào bảng.
  - González de Mendoza (`eebo/A01864.txt`) và Blair–Robertson (tập 9, 16): không có số ngày cho cảng Đại Việt.
  - **Không có trong kho:** Baron và Rhodes. Dòng đề xuất trong `instances/mortal-world/research/sources/browser-required.md` (Rhodes 1651, Đàng Ngoài) chưa tải, nên chưa tra được.

### Dòng mới trong `ngay-duong.tsv`

Cột `loai_doan` và `trich_nguyen_van` được thêm vào. Các dòng `suy` có `loai_doan` = "mô hình (suy)".

| Cặp | Loại đoàn | Ngày tối thiểu / thường | Nguồn |
|---|---|---|---|
| Vạn Lại → Thăng Long | quân lớn (đoàn vua) | 16 / 40 (dòng cũ) | TT17, 1592 |
| Vạn Lại → Thanh Uy | quân lớn (đoàn vua) | 28 / 30 | TT17, 1592, "一箇月至靑威縣駐軍" |
| Tây Đô → Mã Yên (馬鞍山 西界首) | quân lớn (đoàn quân) | 10 / 12 | TT17, 1592, "兼行十餘日" |
| Thần Phù → sông An Mô | cá nhân (bại binh) | không định lượng ("數日") | TT16, 1557 |

Thanh Uy và Mã Yên chưa định vị, nên các cặp này không tính được tốc độ km/ngày. Cặp Thần Phù → An Mô không đặt số. Trong TT16, 1557, Kính Điển "入山谷中，隱罟三日" (ẩn trong núi ba ngày), đó là thời gian ẩn, không phải thời gian đi.

### Tốc độ thường lệ theo loại đoàn

| Loại đoàn | Tốc độ | Nguồn | Ghi chú |
|---|---|---|---|
| quân lớn, đoàn vua | Vạn Lại → Thăng Long ≈ 124 km đường chim bay, 40 ngày thường, nên khoảng 3 km/ngày; 16 ngày tối thiểu, khoảng 8 km/ngày | TT17 | Gồm dừng chân và chờ làm điện. Toạ độ chưa đối chiếu. Không dùng làm tốc độ cho quân nhanh. |
| quân, hành trình dồn | "兼行十餘日" cho tuyến không tính được km | TT17 | Chưa tính được tốc độ |
| sứ | không có số liệu | — | Không tìm thấy trong TT16–18 hay ĐNTL 1–2 |
| thuyền buôn | không có số liệu | Cocks | Chỉ có ngày rời cảng |
| cá nhân (bại binh) | không định lượng | TT16 | "數日", "三日" là thời gian ẩn náu |
| thuyền biển (mô hình) | suy 80 km/ngày thường, 150 tối đa | *Tinh sà thắng lãm* (thuận gió 10 ngày, Phúc Kiến → Chiêm Thành) | Mô hình, không có nguồn trực tiếp cho Đại Việt |

### Số cặp có nguồn trước và sau

| | Trước (lượt một) | Sau (lượt hai) |
|---|---|---|
| Dòng `nguon` | 1 | 4 |
| Trong đó có số ngày | 1 | 3 |
| Dòng `suy` | 68 | 68 |
| Tổng dòng | 69 | 72 |

### Kết luận cho lượt hai

Số cặp có nguồn chỉ tăng từ 1 lên 3 có số ngày. Vẫn chưa đủ để làm luật cứng. Luật "không ở hai nơi" nên tiếp tục dùng dòng `suy` với ngưỡng gấp đôi, cho tới khi có thêm nguồn. Các nguồn còn có thể khai thác, đều đã có trong kho nhưng chưa quét: ĐNTL tiền biên quyển 3–12 (`nguon/dntl-tien-bien/`), Toàn thư 本紀卷之十九 trở đi (`nguon/toan-thu/`, 1601–1613), và Rhodes 1651 (Đàng Ngoài) nếu tải được.
