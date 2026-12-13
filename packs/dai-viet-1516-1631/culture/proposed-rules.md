# Luật đề xuất cho Lean (vòng 9)

Dựa trên `danh-muc-van-hoa.tsv`. Mỗi luật đọc cột của một dòng. Chỉ luật số 1 và 2 là lỗi cứng; còn lại là cảnh báo.

## 1. Anachronism (thời điểm)

- **Điều kiện:** vật/tập tục X xuất hiện trong cảnh có năm `Y` và có `nam_som_nhat` = `N` là số.
- **Khi `Y < N`:** lỗi cứng. Ví dụ: `vh-020` (khoai lang, `N=1617`) dùng ở Đại Việt năm 1590 là lỗi.
- **Khi `nam_som_nhat` = `?`:** không kiểm, chỉ ghi chú vì chưa có nguồn.
- **Khi `nam_som_nhat` = `<1400`:** coi như đã có trước 1400, không bao giờ là lỗi.

Các bẫy đã thấy (ví dụ, chưa đầy đủ):

| Mục | Năm sớm nhất trong kho | Bẫy |
|---|---|---|
| Hỏa súng cầm tay (火銃) | 1390 | Không phải súng hỏa mai Âu. Súng Âu (Musket) chỉ thấy trong Borri 1618 |
| Súng lớn bách tử (大銃) | 1592 | Dùng được từ 1592 |
| Tiền giấy thông bảo hội sao | 1396 | Trước 1396 là lỗi |
| Chữ quốc ngữ | 1651 (hoc_thuat, ngoài kho) | Chưa có tệp nguồn, tạm để cảnh báo |
| Khoai lang | 1617 (Trung Hoa, không phải ĐV) | Chưa có nguồn Việt |
| Ngô, ớt, thuốc lá, lạc, phở, cà phê, áo dài | `?` hoặc 1744 (pho_bien) | Chỉ cảnh báo |
| Hoa 花生 trong thơ (tinh-sa-thang-lam) | — | Không phải lạc. Đừng đối chiếu với lạc |

## 2. Giai cấp và phục sắc (sumptuary)

- **Quy định màu theo phẩm (1396, vh-030):** một phẩm tím; hai phẩm đỏ thẫm; ba phẩm hồng đào; bốn phẩm lục; năm đến bảy phẩm biếc; tám, chín phẩm xanh (Toàn thư, `toan-thu/本紀卷之八.txt:249`). Lean kiểm: nhân vật có phẩm `p`, mặc màu `m`; nếu `m` không đúng bảng thì cảnh báo.
- **Quy định năm 975 và 939 (vh-028, vh-029):** chỉ có định màu hoặc mũ áo, chưa có bảng chi tiết. Không kiểm bảng màu cho các năm này.
- **Lê code (Hồng Đức) về nhà và phục sắc:** chưa tải; xem `README.md` mục gap. Khi có, thêm luật nhà ở theo bậc.
- **Đàng Trong (Borri 1618, vh-026):** thường dân mặc lụa hằng ngày. Đây là khác biệt với quy định của Lê. Luật: nếu cảnh là Đàng Trong và nhân vật là thường dân, **không** cảnh báo về lụa.

## 3. Vùng

- Mỗi dòng có cột `vung` (`dai-viet`, `dang-trong`, `trung-quoc`, `dong-a`, `dong-nam-a`).
- Khi cảnh ở Đàng Trong và vật có `vung` = `dai-viet` mà không có `dang-trong`, cảnh báo. Ví dụ: quy định phục sắc của Lê (`dai-viet`) không áp dụng ở Đàng Trong theo mặc định.
- `vung` = `trung-quoc` hoặc `dong-a` chỉ là bối cảnh. Không dùng để kết luận Đại Việt đã có vật đó, trừ khi có dòng `dai-viet` riêng.

## 4. Mức tin cậy

- `nguon_goc` (có trích và đã kiểm bằng `kiem-trich.py`): được phép báo lỗi cứng khi có `nam_som_nhat`.
- `hoc_thuat`: chỉ cảnh báo.
- `pho_bien`: chỉ ghi chú, không bao giờ báo lỗi.

## 5. Chưa kiểm được bằng máy

- Khác nhau giữa niên hiệu và dương lịch (ví dụ 元和 = 1533–1548). Lean cần bảng niên hiệu riêng.
- Thời điểm sáng tác và thời điểm chép của sách (ví dụ Đông Tây dương khảo 1617 có chú thích trước đó).
- Vật có tồn tại mà không được ghi lại (chung và bảo tàng).
- Nội dung đoạn văn Hán có OCR sai (archive.org Phủ biên tạp lục, Vũ trung tùy bút, Lịch triều hiến chương): không thể kiểm trích bằng máy.
- Quốc ngữ, ớt, ngô, thuốc lá, lạc: không có nguồn trong kho, không kiểm được.
