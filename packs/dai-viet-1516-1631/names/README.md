# Hợp nhất tên người

Thư mục này lập bảng tên cho các nhân vật thật trong `instances/mortal-world/lean/MortalWorld/People.lean` (20 người) và các nhân vật lịch sử trong `instances/mortal-world/research/records/name-catalog.tsv` thuộc khoảng 1500–1610 (6 người thêm). Tổng 26 người, kèm một mục đồng danh chưa gộp.

## Tệp

- `ten-nguoi.tsv`: mỗi dòng là một tên. Cột:
  - `nguoi`: id. Trùng id trong NhanVat.lean khi người đó đã có (ví dụ `nguoi-macDangDung`). Người không có trong NhanVat (`nguoi-tranThang`, `nguoi-macDangDoanh`, `nguoi-macPhucHai`, `nguoi-macPhucNguyen`, `nguoi-leNinh`, `nguoi-duongChapNhat`) dùng id của danh-muc-ten.tsv. `nguoi-baY` lấy từ NhanVat nhưng không có trong danh-muc. `nguoi-leNinh-thiSinh` là mục đồng danh, tách khỏi `nguoi-leNinh` và không gộp.
  - `ten`: chuỗi tên, Hán nếu nguồn có, Latin nếu chỉ là phiên âm hiện đại.
  - `ten_viet`: cách đọc Việt của chữ Hán, hoặc tên Latin.
  - `loai_ten`: húy, tên gọi, tước, miếu hiệu, thụy hiệu, tôn hiệu, tên Minh sử, tên sách, tên Việt hiện đại, và các loại ghi chú khác.
  - `nam_tu`, `nam_den`: năm lấy từ đầu mục can-chi hoặc niên hiệu đã đọc. Ô trống nghĩa là đoạn đã đọc không chép năm, không phải là không có năm.
  - `nguon`: thư mục nguồn của dòng trích.
  - `locator`: đường dẫn tương đối từ `instances/mortal-world/research/sources/`, rồi `:` và số dòng.
  - `trang_thai`: `verified` hoặc `unverified`.
  - `ghi`: ghi chú. Đây là chỗ nêu mâu thuẫn giữa nguồn và NhanVat.
- `README.md`: tệp này.
- `de-xuat-luat.md`: đề xuất luật cho model, viết bằng văn.

## Phương pháp

1. Nguồn văn là `instances/mortal-world/research/sources/` (Toàn thư, Cương mục, DNTL, DNLT, Minh sử, Kanripo, v.v.). Loại trừ:
   - `ung-vien/` (không phải nguồn);
   - `danh-muc.tsv`, `MANIFEST.tsv`, `README.md`, `can-trinh-duyet.md` (mục lục và kế hoạch, không phải văn bản nguồn);
   - ba bản sao `toan-thu-ban-ky-tuc-bien-*.txt`, vì đã có bản đầy đủ trong `toan-thu/`.
2. Tên Hán được kiểm bằng máy: dòng trích trong `locator` phải chứa đúng chuỗi tên. Script `build.py` (không nằm trong repo) dừng nếu có dòng không khớp. Tên Hán không có dòng nào trong nguồn là `unverified`.
3. Tên Latin (ví dụ "Mạc Đăng Dung") là phiên âm hiện đại. Sử Hán không chép dạng này, nên grep 0 kết quả là bình thường và được ghi `unverified`. Đây không phải bằng chứng rằng người đó không tồn tại.
4. Năm lấy từ đầu mục được đọc trực tiếp (`'''…[năm]'''`, `{{annotate|…}}`, `===…===`). Tệp `ban-ghi/ban-ghi.tsv` chỉ dùng để tra chéo vì cột `nienHieu` có thể lan xa, và các khoảng năm trong `ban-ghi` (ví dụ `ten-xuat-hien.tsv`) không đáng tin làm bằng chứng chính.
5. Không có bản ghi thì không kết luận phủ định. Ví dụ `阮汪` không xuất hiện trong nguồn đã tải; điều đó chỉ có nghĩa là nguồn đã tải chưa có, không phải nhân vật này không tồn tại. Cương mục 28 có `朗郡公汪` ở vị trí tương ứng (`cuong-muc/正編_卷之二十八.txt:101`), nên danh tính chưa chốt.

## Số liệu

- 26 người, 92 dòng tên (một mục đồng danh tính riêng: `nguoi-leNinh-thiSinh`).
- 63 dòng `verified`, 29 dòng `unverified`.
- Trong 29 dòng `unverified`: 28 là tên Latin (phiên âm hiện đại, không có trong sử Hán) và 1 là tên Hán `阮汪`.

## Giới hạn đã biết

- Nhiều ô `nam_tu`/`nam_den` còn trống vì các đoạn đã đọc không chép năm. Không điền năm suy vào cột này.
- Không đọc đầy đủ mọi dòng của mọi nguồn. Phạm vi là những dòng được grep theo chữ Hán của từng tên.
- Chưa đối chiếu: năm mất của Trịnh Tùng (NhanVat ghi 1623), năm mất của Nguyễn Bỉnh Khiêm (NhanVat ghi 1585; nguồn đã tải không có), năm sinh của Trần Ích Tắc (NhanVat ghi 1254 là suy từ tuổi mụ 76).
- `Tống Đức Vị` không có chữ Hán trong nguồn đã tải (đã thử 宋德, 德味, 德位, 德魏). Không đặt chữ Hán cho tên này.
- Chưa gộp `忠厚侯` (Toàn thư) với `楊執一` (Cương mục) và với `Trung Hậu hầu` (NhanVat). Xem `de-xuat-luat.md`.
- Những chỗ NhanVat.lean và nguồn mâu thuẫn được ghi trong cột `ghi` và tóm tắt trong `de-xuat-luat.md`. Không sửa NhanVat.lean.
