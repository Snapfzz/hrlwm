# Văn hóa vật chất và phi vật thể, 1400–1650

Mục đích: danh mục có nguồn và có năm để mô hình Lean kiểm anachronism, giai cấp và vùng. Trọng tâm 1500–1620. Chưa đạt mục tiêu 150 dòng; xem phần gap.

## Tệp

- `danh-muc-van-hoa.tsv`: 157 dòng. Cột như yêu cầu.
- `kiem-trich.py`: kiểm mọi cột `trich` có thật ở dòng `nguon` (`python3 -I instances/mortal-world/research/culture/check-citations.py`). Hiện trả về `ok`.
- `tranh-va-di-vat.md`: danh sách hiện vật cần kiểm. Chưa có mục đã xác nhận.
- `luat-de-xuat.md`: luật đề xuất cho Lean.

## Phương pháp

1. Tra kho có sẵn (`instances/mortal-world/research/sources/`) bằng `grep` cho các từ khóa Hán tương ứng: 火銃, 通寶, 冠服, 定服色, 會試, 西洋, 花郎, 國音, 檳榔, 茶, 甘薯, 番薯, 玉蜀黍, 煙草, 花生, v.v.
2. Với mỗi dòng Toàn thư hoặc Cương mục, xác định năm bằng tiêu đề gần nhất có dạng `[YYYY]` hoặc `（明…）`. Khi không có tiêu đề, dùng chú thích `{{annotate|…}}` trong cùng dòng.
3. Đối với Borri 1633 (`eebo/A04899.txt`), đọc nguyên văn các đoạn liên quan đến hàng hóa, trang phục, rượu, in ấn, kiến trúc. Năm 1618 là ước lượng dựa trên thời gian Borri ở Đàng Trong; chưa kiểm tiểu sử.
4. Trích dẫn được đưa vào cột `trich` và được `kiem-trich.py` kiểm lại. Không có trích nào được dựng từ trí nhớ.
5. Mục không có trong kho được đánh `pho_bien`, năm là `?` (không biết) hoặc là claim đã nêu trong ghi chú nhiệm vụ (1744 cho áo dài). Không dùng cho báo lỗi.

## Số liệu

Theo `loai`: vu_khi 6, cay_trong 6, trang_phuc 6, tien_te 3, chu_viet 3, kien_truc 3, chua_dinh_den 2, tin_nguong 2, do_uong 2, le_tuc 2, nguyen_lieu 1, dieu_khac 1, mon_an 1, do_dung 1, lich_phap 1.

Theo `do_tin`: nguon_goc 34, hoc_thuat 1, pho_bien 5.

Theo `vung`: dai-viet 26, dang-trong 11, dong-a 1, dong-nam-a 1, trung-quoc 1.

Chưa có dòng `loai` nào cho: gom_su, tranh_tuong, thu_phap, am_nhac, ca_hat, san_khau, tro_choi, nghe_thu_cong, cho_bua, xung_ho, y_duoc, thanh_quach, lang_tam.

## Nguồn mới tải (vòng 9)

Thêm bốn dòng vào `nguon/danh-muc.tsv` (không ghi đè dòng `#` cũ):

| Mã | Tác phẩm | Kích thước | Ghi chú |
|---|---|---|---|
| `phu-bien-tap-luc-q1` | Phủ biên tạp lục q.1 (Lê Quý Đôn), archive.org | 92 KB | OCR sai nhiều: có chữ Hán nhưng không đọc được. Không trích |
| `lich-trieu-hien-chuong-loai-chi` | Lịch triều hiến chương loại chí q.1–12 (Phan Huy Chú), archive.org | 307 KB | OCR hỏng hoàn toàn: không có chữ Hán. Không dùng |
| `vu-trung-tuy-but` | Vũ trung tùy bút (Phạm Đình Hổ), archive.org | 131 KB | OCR sai nhiều. Không trích |
| `kien-van-tieu-luc-zh` | 見聞小錄 (Lê Quý Đôn), zh.wikisource | 2 KB | Chỉ có lời tựa. Toàn văn không có trang con |

Tệp đã tải được ghi trong `MANIFEST.tsv` của từng thư mục. Nguồn đã dùng cho trích dẫn: `toan-thu/`, `cuong-muc/`, `dong-tay-duong-khao/`, `thu-vuc-chu-tu-luc/`, `chi-phong-loai-thuyet/`, `tinh-sa-thang-lam/`, `eebo/A04899.txt`.

Gặp giới hạn tốc độ của Wikisource (429) khi thử tải các trang Hán khác. Lần thử lại có chờ đã thành công một phần.

## Gap cho vòng 9

Ưu tiên theo thứ tự:

1. **Quốc triều hình luật (Lê code, Hồng Đức).** Cần cho luật phục sắc và nhà ở theo bậc. Không có trên zh.wikisource với tên 國朝刑律. Chưa thử vi.wikisource thành công (lỗi máy chủ). Thử lại hoặc tìm bản PD khác.
2. **歷朝憲章類誌 (Phan Huy Chú), phần 禮儀志, 刑律志, 官職志.** Không có trên zh.wikisource. Bản archive.org không dùng được. Cần bản chữ Hán sạch.
3. **見聞小錄 toàn văn.** Chỉ có lời tựa.
4. **Cương mục và Toàn thư, đoạn chưa quét:** đình, chùa, lăng, cống phẩm, trò diễn. Tìm bằng từ khóa 寺, 陵, 戲, 優, 瓷, 鹽.
5. **Cocks diary (Tonkin, 1617–1620s)** và **Blair & Robertson**: đã có trong kho nhưng chưa tra hàng hóa Đại Việt.
6. **Chưa có nguồn trong kho:** ngô, ớt, thuốc lá, lạc, phở, cà phê, bánh chưng, nước mắm, quốc ngữ (chỉ có năm 1651 từ ngoài kho), gốm Chu Đậu và Bát Tràng, tranh Đông Hồ, bản đồ Hồng Đức.
7. **Thơ Hồng Đức quốc âm, Thiên Nam ngữ lục, Lam Sơn thực lục (archive):** tải đã bị bỏ ở dòng `#`. Chỉ dùng sau khi xác nhận niên đại.
8. **Ghi chép Minh và Triều Tiên** (`nguon/minh-su-*`, `chi-phong-loai-thuyet`): cần thêm để đối chiếu hàng hóa từ Đông Á vào Đại Việt.

Mục tiêu 150 dòng đã đạt: hiện có 157 dòng (kiểm trích khớp toàn bộ).
