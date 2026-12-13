# Kinh tế và thương mại, Đại Việt 1525–1601 (lượt D4)

Thư mục này là đầu vào cho M5 (KinhTe). Chỉ dùng nguồn đã có trong `instances/mortal-world/research/sources/` và `instances/mortal-world/research/geography/`. Không tải thêm. Không suy ra số liệu từ tài liệu khác. Chỗ không có nguồn ghi `chưa có nguồn`.

## Tệp

| Tệp | Số dòng | Có nguồn | Chưa có nguồn | Nội dung |
|---|---|---|---|---|
| `hang-hoa.tsv` | 17 | 12 | 5 (H13–H17) | Hàng hóa: trầm, kỳ nam, muối, mắm, gạo, tơ lụa, vàng, bạc, ngà, voi, gỗ, rượu gạo; gốm, đồng, quế, hồ tiêu, sừng tê chưa có nguồn |
| `tuyen.tsv` | 12 | 12 | 0 | Tuyến từ/đến, đường đi, hàng; có liên kết `dia-ly/ngay-duong.tsv` ở cột `ngay_duong_ref` khi có |
| `thue-cong.tsv` | 32 | 31 | 1 (C32) | Thuế, cống (Minh và nội bộ), độc quyền, lao dịch; cột `so` chỉ điền khi chính dòng trích có số |

Mỗi dòng có nguồn đều có `nguon` (đường dẫn tương đối tới `nguon/`, kèm số dòng) và `trich` (chuỗi nguyên văn lấy từ đúng dòng đó).

## Kiểm tra

Bộ kiểm `check.py` (đặt trong `/tmp/claude-0/s/067761670493/scratchpad/d4/`, không nằm trong repo) mở từng tệp nguồn, kiểm dòng tồn tại và `trich` là chuỗi con đúng nguyên văn của dòng đó, kiểm số trong cột `so` có trong `trich` (kể cả số Hán như 四百, 二), và kiểm năm của dòng Toàn thư so với mốc `'''…[năm]'''` của chính tệp.

Kết quả lượt này: **0 lỗi trích** trên 55 dòng có nguồn (61 dòng tổng; 6 dòng `chưa có nguồn` không có trích). Có 3 cảnh báo năm (H01, T06, C14), đều là dòng 633 của Toàn thư quyển 17: năm 1597 lấy từ chính dòng ("萬曆二十五年四月過關"), còn mốc `'''…'''` của bảng niên là 1598 (năm sứ về, dòng có "初六日"). Đã ghi trong cột `ghi`.

Một lỗi do chính bộ kiểm bắt được và đã sửa: dòng 227 viết 爲, không phải 為.

## Mốc thời gian

- Toàn thư quyển 16–18: năm lấy từ tiêu đề `'''…[năm]'''`. Quyển 18 có 1600–1601 ở dòng 1–65 (tiêu đề 1602 ở dòng 66). Lượt này chỉ dùng dòng 34 của quyển 18.
- ĐNTL tiền biên quyển 01 (Nguyễn Hoàng): 戊午元年 = 1558, dùng để đổi sang năm dương lịch.
- Borri (EEBO A04899): năm 1618 lấy từ `nghe-vi/README.md`. Dòng Borri không ghi năm, nên các dòng Borri đều ngoài 1525–1601 và chỉ dùng để báo nguồn sớm nhất trong kho.
- Minh sử (`minh-su-an-nam`): năm lấy từ mốc `{{YL|…}}` gần nhất hoặc từ tiêu đề niên hiệu.

## Mâu thuẫn và chỗ cần tác giả quyết

1. **Vạn Lại → Thăng Long (T01).** `dia-ly/ngay-duong.tsv` ghi nguồn 1592. Dòng TT17:353 nằm trong mục 癸巳 (萬曆二十一年, 1593) của bảng niên. Kho chưa khớp. Không sửa `dia-ly/`. Lượt này dùng 1593 theo bảng niên.
2. **Sứ mang 沉香 sang Minh (H01, T06, C14).** Đoàn đi năm 1597 (萬曆二十五年), dòng 633 còn ghi lệnh tiếp sứ năm 1598. Lấy 1597.
3. **Năm Borri 1618.** Nguồn năm là `nghe-vi/README.md`. Dòng Borri không có năm. Các dòng Borri ghi trong `ghi` là suy từ nguồn đó.
4. **Khoai lang / 東西洋考 (không đưa vào hàng hóa lượt này).** Lời tựa 序（王起宗）ghi 萬曆戊午 = 1618, không phải 1617 như `danh-muc-van-hoa.tsv` vh-020 ghi. Đã ghi vào `nghe-vi/README.md`.
5. **Lệ nộp thay bạc và lụa (C20, C21).** Dòng ĐNTL quyển 01:73 nói "令貯粟寔邊，其羨餘錢歲代白金四百斤、帛五百疋". Không rõ ai nộp cho ai. Số 400 và 500 đúng nguyên văn; chủ thể là phỏng đoán chưa có trong dòng.
6. **"並重十斤" (C13).** Không rõ 10 cân là cả hai tượng hay mỗi tượng. Ghi nguyên văn trong `ghi`, không suy.
7. **Đồng nhất Aquila = trầm, Calamba = kỳ nam (H01, H02, C29).** Đây là quy ước đối chiếu của người viết, không có chữ Hán trong Borri. Cột `ten_han` ghi rõ "quy ước".
8. **顯廣 (C18).** Địa danh chưa định vị, nên không gán id.
9. **Thanh Hóa, Thái Nguyên, Lạng Sơn (ải Nam), Bắc Kinh, Đàng Trong.** `dia-ly/dia-diem.tsv` có `langSon`, `ngheAn`, `vanLai`, `thuanHoa`, `hoiAn`, `aiLao` nhưng không có Thanh Hóa (chung), Thái Nguyên, Bắc Kinh hay Đàng Trong. Các ô đó ghi bằng tên, có chú "chưa có id", không bịa mã.

## Chưa có nguồn (trong 1525–1601)

- **Gốm, sứ** (H13). Borri 223 nói mảnh sứ dùng làm dao lấy máu (1618), không nói sản xuất.
- **Đồng** (H14). Chỉ có 續編 (từ 1706 trở đi): `續編卷之二` dòng 190, 314.
- **Quế** (H15). Chỉ có 續編 dòng 165 (từ 1706 trở đi).
- **Hồ tiêu** (H16). Chỉ có 胡椒 trong Minh sử và Thù vực về nước khác. Borri không có từ tiêu.
- **Sừng tê** (H17). Minh sử ghi 金犀帶 là vật ban cho vua Đại Việt, không phải hàng xuất. Borri 'Abade' có một sừng nhưng chưa xác nhận là tê giác.
- **Thuế muối và thuế quan cảng trước 1600** (C32). Không có định ngạch trong kho. Lệnh cấm muối (H03, C27) là của quân nổi, năm 1600.
- **Định ngạch tô ruộng.** Dòng ĐNTL quyển 01:99 ghi "時顯廣二處田租未有定額" (chưa có định ngạch), nên đây là trường hợp chưa có số, không phải thiếu nguồn.

## Khoảng trống

- Đàng Ngoài (Mạc, Lê–Trịnh) gần như chỉ có cống, lệnh thu và quà tặng. Không có tên chợ, cảng hay tuyến buôn trong dòng nào của Toàn thư 16–18 (1533–1601).
- Đàng Trong có tư liệu tốt từ 1572 (ĐNTL 卷01:69, thương thuyền) nhưng phần lớn giá trị hàng hóa là Borri (1618), sau 1601.
- Minh sử 卷321 (`minh-su-an-nam`): lượt này chỉ rà các dòng có năm trong 1530–1601 (đã dùng dòng 112 cho C07). Các dòng khác chưa rà đầy đủ.
- ĐNTL quyển 02 (từ 甲寅元年 = 1614, theo chú trong dòng 11) có mỏ vàng ở Thuận Hóa và lệ thuế, nhưng sau 1601 nên không đưa vào. Có thể dùng cho lượt sau.
- Thù vực chu tư lục và Tinh sà thắng lãm mô tả Champa, Siam, Java, Malacca, không phải Đại Việt. Không dùng cho hàng hóa Đại Việt.
- Toàn thư quyển 18 từ dòng 66 (1602) trở đi, và 續編卷之二 (từ 1706): ngoài phạm vi.
