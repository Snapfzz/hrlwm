# Tầng thô (ban-ghi)

Tầng thô là danh sách có niên đại của mọi dòng không trống trong `instances/mortal-world/research/sources/`. Mỗi dòng là một bản ghi, kèm sha1 của dòng gốc để Lean kiểm được bản ghi khớp với tệp. Tầng thô chỉ ghi văn bản và năm suy được; mọi diễn giải nằm ở tầng trên.

Chạy lại (xác định, cùng kết quả mỗi lần): `python3 packages/hrlwm/core/tools/build-records.py`. Mã thoát 1 nếu một mốc kiểm tra sai, năm ngoài [-300, 1950], hoặc năm không đơn điệu.

## Tệp

- `ban-ghi.tsv`: bản ghi, một dòng cho mỗi dòng không trống của nguồn (không lọc bỏ dòng nào). Cột: `ma nguon tep dong nam_tu nam_den kieu_muc tang van sha1 dinh_viet nam_nguon loai`. Hai cột cuối là nhãn, không dùng để loại dòng.
  - `ma` = `<nguon>:<tep trong nguon>:<dòng>`; `tep` = đường dẫn từ `nguon/`.
  - `dong` là số dòng từ 1, tách bằng `\n`. `van` là dòng đã bỏ ký tự điều khiển, không cắt (từ vòng 9; trước đó cắt 300 ký tự, làm mất trích nằm sau 300 ký tự). `sha1` là hash của dòng gốc (không có `\n`).
  - Với `sillok`, `dong` là dòng trong tệp TSV, `van` là cột `nguyen_van`, còn `sha1` hash cả dòng TSV.
  - `nam_tu = nam_den` (mốc là năm đơn). Ô trống nghĩa là không suy được năm.
  - `tep` của ba tệp đặt ngay dưới `nguon/` (`toan-thu-ban-ky-tuc-bien-{16,17,18}.txt`) dùng nguồn `goc`. Đây là bản sao đúng từng byte của `toan-thu/本紀卷之{十六,…}.txt`; khi đếm nên dedupe theo `sha1`.
- `ten-xuat-hien.tsv`: mỗi tên trong `danh-muc-ten.tsv` có số bản ghi chứa tên (`so_ban_ghi`), số bản ghi có năm (`so_co_nam`), số bản ghi có năm chỉ suy từ niên hiệu trong thân bài (`so_nienHieu`), năm đầu và cuối trong các bản ghi có năm.
- `danh-muc-ten.tsv`: đầu vào tay (không do script ghi). Tên lấy từ `instances/mortal-world/lean/MortalWorld/People.lean` (enum `Nguoi`, chỉ đọc) và từ đề bài.
- `canh-bao.tsv`: mọi chỗ nguồn mâu thuẫn hoặc script phải chọn. Đây là danh sách để người rà soát đọc trước khi tin năm.

## Tầng và từ khóa Đại Việt

- `tang`: `loiViet` cho sử Việt (Toàn thư, Cương mục, DNTL, Việt sử lược, v.v.); `khuVuc` cho nguồn ngoài (Minh sử, Kanripo, Triều Tiên, EEBO, v.v.).
- `dinh_viet` ba mức: `2` (mạnh) khi dòng có 安南, 交趾, 交阯, 大越, 順化, 廣南, 占城, hoặc Latin Annam, Cochinchina, Cochin-china, Tonkin, Tonquin, Champa, Quinam (ranh giới từ, không phân biệt hoa thường; Quinam viết hoa); `1` (yếu) khi chỉ có 黎, 莫, 鄭, 阮; `0` không. Trước khi đếm, loại trừ các cụm đã biết nhầm: 莫不, 莫敢, 莫能, 莫如, 莫之, 莫非, 莫若, 莫過 (莫 là chớ) và 鄭天益 (người Tống); 安南州/安南縣 chỉ được loại khi cùng dòng có 普安 hoặc 貴州 (huyện Thanh ở Quý Châu). Số liệu: tầng `khuVuc` có 6.624 dòng mạnh và 1.754 dòng yếu trên toàn bộ bản ghi (chưa khử trùng sha1).
- `nam_nguon`: `tu_co` khi năm có nguồn trực tiếp (chính dòng có niên hiệu + N年 trong tệp văn tự do; hoặc đầu mục khớp niên hiệu/can-chi của chính nó trong tệp có đầu mục; hoặc cột năm của sillok). `thua_ke` khi năm lấy từ một mốc ở dòng khác (dòng sau niên hiệu trong văn tự do, hoặc đầu mục suy theo can-chi). `rong` khi không có năm. Cột `nam_tu` vẫn ghi cả năm `thua_ke` để tương thích; sổ cái chỉ tính +2 tham số cho năm `tu_co` ở góc nhìn đã lọc.
- `loai`: `markup` (tiêu đề `===`, `==`, `{{`, `|`, `<`, `'''`, `#`, dấu `[` đánh dấu nguồn), `ngan` (dưới 6 ký tự, không phải markup), `noi_dung` còn lại. Chỉ là nhãn; dòng `markup` và `ngan` vẫn ở trong tệp và vẫn được kiểm sha1.

## Kiểu năm (`kieu_muc`)

- `tt`: đầu mục can-chi của Toàn thư và Việt sử lược. Dạng `'''癸巳，…[1533]'''`, `乙酉七年{{annotate…}}`, `戊子二年{{annotate…`, `戊戌<sub>…`, `癸巳天應政平二年…`. Năm lấy từ mốc khớp can-chi, ưu tiên `[yyyy]` và niên hiệu trong dòng đầu mục.
- `dntl`: đầu mục `甲寅元年…`, `庚午十七年…` (DNTL). Năm lấy từ niên hiệu trong chú `{{注|…明萬曆…}}` hoặc suy theo can-chi.
- `cm`: đầu mục `{{annotate|庚辰}}…`, `{{annotate|甲辰，…}}…` (Cương mục). Cùng cách như `tt`.
- `minhYL`: `=={{YL|嘉靖二十年}}==`. Năm = khởi đầu niên hiệu + N − 1; không cần can-chi.
- `nienHieu`: năm lấy từ `明<niên hiệu>N年` (hoặc tên niên hiệu đứng riêng, chỉ với Minh) trong dòng. Dòng này và các dòng sau đến khi có mốc mới đều nhận năm đó.
- `bangNam`: năm lấy từ cột `nam_duong_lich` của bảng Triều Tiên (sillok).
- `khong`: không suy năm (tiểu sử DNLT, EEBO, văn bản tiếng Anh, Tục ngữ).
- `chuaRo`: có nội dung nhưng chưa suy được năm (trước mốc đầu tiên, hoặc đầu mục không khớp can-chi và không có mốc).

Niên hiệu: Minh đầy đủ (洪武…崇禎); Thanh, Nguyên, Tống và các niên hiệu Lương/Tấn/Đường đã thấy trong nguồn, chỉ nhận khi có tên triều đại đứng ngay trước (ví dụ 宋, 元, 清). Điều này tránh nhầm với niên hiệu Việt trùng tên như 嘉慶 (彰聖嘉慶 của nhà Lý). Chữ 寳, 寕, 淸 được chuẩn hóa trước khi khớp. Trong nguồn khuVuc (không phải Việt), niên hiệu Thanh được nhận khi viết trần, ví dụ 乾隆三十五年 (trừ 嘉慶, vì trùng niên hiệu Lý).

## Quy tắc chọn năm khi can-chi và niên hiệu lệch nhau

1. Đầu mục có niên hiệu khớp can-chi: dùng niên hiệu.
2. Đầu mục có niên hiệu lệch can-chi: dùng niên hiệu nếu nằm giữa mốc cố định trước và sau; ngược lại để trống. Mọi trường hợp đều vào `canh-bao.tsv`.
3. Đầu mục chỉ có can-chi: lấy năm nhỏ nhất ≥ năm trước có can-chi đó (tiến), và không được vượt mốc cố định kế tiếp; nếu vượt thì để trống. Các mục đứng trước mốc cố định đầu tiên được lùi từ mốc đó.
4. Can-chi không có thật (thiên can và địa chi khác tính chẵn lẻ, như 庚未) bị bỏ, niên hiệu nếu có vẫn giữ.

Mỗi tệp được xử lý độc lập; không có mốc chéo giữa các tệp.

## Giới hạn đã biết

- Can-chi chỉ xác định năm sau mỗi 60 năm. Đã buộc chuỗi đơn điệu và chặn bằng mốc cố định, nhưng một mục can-chi không có mốc trong cùng tệp vẫn không suy được (ví dụ 外紀 của Toàn thư và phần lớn Việt sử lược).
- Nguồn tự mâu thuẫn ở 28 chỗ (`canh-bao.tsv`). Ví dụ `乙酉八年{{annotate|宋度宗咸淳元年…}}` trong Toàn thư quyển 5: can-chi cho 1285, niên hiệu cho 1265. Toàn thư bản Wikisource `續編卷之一` ghi `丙辰…[1675]`, nhưng 康熙十五年 và 丙辰 đều là 1676.
- `nienHieu` lan xa: dòng không có mốc nhận năm của mốc gần nhất trước nó, đúng theo quy tắc "đến mốc tiếp theo". Trong Kanripo, một niên hiệu được nhắc một lần có thể kéo năm cho hàng nghìn dòng sau. Vì vậy `so_nienHieu` và năm đầu/cuối của tên nên đọc cùng nhau; `nienHieu` là bằng chứng yếu hơn `tt`, `cm`, `dntl`, `minhYL`. Với `nam_nguon`, năm lan này được ghi là `thua_ke`, không tính vào tham số đã lọc.
- Nguồn không niên đại: EEBO, văn bản tiếng Anh, Tục ngữ, DNLT (khong). Không có mốc Minh/Thanh/Tống/Nguyên: Đại Nam nhất thống chí, Lam Sơn thực lục, Linh Nam chích quái, Minh sử 322 (Nhật Bản), Việt sử lược (0.6%), Chân Lạp (không có mốc triều đại).
- Toàn thư 外紀 không có năm; Toàn thư 本紀 và Cương mục thì phần lớn đã có.
- Sillok lấy năm từ cột `nam_duong_lich` của bảng, không dùng can-chi và không suy từ dòng văn.
- Các tệp `ung-vien/*.md|tsv`, `danh-muc.tsv`, `MANIFEST.tsv` và `README.md` không phải nguồn, nên không vào tầng thô.
- `阮汪` (Nguyễn Uông) không có trong nguồn đã tải; cần kiểm dị bản chữ Hán.


## Kiểm mẫu 100 dòng khuVuc

`instances/mortal-world/eval/bench/raw-layer/sample-100.tsv` (mẫu ngẫu nhiên 100 dòng từ 49.483 dòng khuVuc, seed 20261212) có nhãn tay về năm và về dính Đại Việt, kèm lý do. Kết quả và phương pháp: `instances/mortal-world/eval/bench/raw-layer/results.md`. Nhãn do người gán đọc dòng kèm vài dòng trên, không chạy thuật toán; đây là mẫu nhỏ, không phải chuẩn vàng.

## Số đếm (số chính là số dòng; góc nhìn đã lọc in bên cạnh)

- `check` in: tầng khuVuc có 48.696 bản ghi đã khử trùng sha1, `35.406` có năm, `216.900` tham số (trước đổi: 34.273 có năm, 214.634 tham số).
- Góc nhìn đã lọc (chỉ `loai=noi_dung`, +2 chỉ khi `nam_nguon=tu_co`): 41.375 bản ghi, 127.057 tham số, 1.466 có năm tu_co, dính Đại Việt mạnh 6.449, yếu 1.715.
- Bản ghi nối cho câu gãy qua hai dòng chưa làm (xem phần báo cáo của lần đổi này).
