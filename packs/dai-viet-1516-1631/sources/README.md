# Nguồn gốc

*Đại Việt sử ký toàn thư*, Bản kỷ tục biên, quyển 16, 17, 18 (chữ Hán), lấy nguyên dạng wikitext từ Wikisource tiếng Trung:

- https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十六
- https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十七
- https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十八

Nội dung sử là của người xưa (phạm vi công cộng). Bản chép trên Wikisource theo giấy phép CC BY-SA. Dùng để đối chiếu mốc sử và câu chữ; trích dẫn trong `02-the-gioi.md` ghi số quyển là TT16, TT17, TT18.

Quyển 16: 1533–1572 (Trang Tông, Trung Tông, Anh Tông). Quyển 17: 1573–1599 (Thế Tông). Quyển 18: 1600 trở đi (Kính Tông).

## Kho nguồn mở rộng (vòng 7)

`catalog.tsv` liệt kê các tác phẩm cần tải; `python3 packages/hrlwm/core/tools/fetch-sources.py [ma ...]` tải wikitext thô từ Wikisource về `nguon/<ma>/`, mỗi trang một tệp, và ghi `MANIFEST.tsv` (trang, revid, thời điểm sửa, số byte, sha256, ngày tải, URL `oldid`). Chạy lại chỉ ghi đè trang có revid mới. Cột `loc` (từ khóa cách nhau bằng `|`) dùng cho bộ biên niên lớn: chỉ giữ dòng chứa từ khóa kèm tiêu đề gần nhất.

Chỉ tải bản nguyên văn tiền hiện đại hoặc bản dịch đã thuộc phạm vi công cộng. Bản dịch hiện đại còn bản quyền không đưa vào repo. Kho nguồn không phải tham số mô hình: chỉ phát biểu đã trích và đối chiếu mới vào sổ tham số.

Ba tệp `toan-thu-ban-ky-tuc-bien-{16,17,18}.txt` giữ nguyên vì `instances/mortal-world/lean/MortalWorld/Evidence.lean` trỏ tới; bản đầy đủ của Toàn thư nằm ở `toan-thu/`.

## Kho ngoài Wikisource (vòng 8)

Mỗi thư mục có `danh-muc.tsv` (đầu vào), `MANIFEST.tsv` (sha256, ngày tải, URL hoặc commit) và một script trong `tools/`. Chạy lại thì chỉ ghi tệp đã đổi.

| Thư mục | Nguồn | Giấy phép | Script | Cách giữ |
|---|---|---|---|---|
| `eebo/` | EEBO-TCP, sách in tiếng Anh tới năm 1700 (và vài sách ECCO/Evans sau 1700), XML từ `github.com/textcreationpartnership/<mã>` | CC0 1.0 (Text Creation Partnership) | `core/tools/fetch-eebo.py` | Borri 1633 *Cochin-China* (A04899) giữ toàn văn; sách khác chỉ giữ đoạn có Cochin-China, Tonquin, Camboya, Champa… |
| `kanripo/` | Kanseki Repository, chữ Hán bản Tứ khố, từ `github.com/kanripo/<mã>` | CC BY-SA 4.0 (ghi ở tổ chức GitHub kanripo) | `core/tools/fetch-kanripo.py` | *An Nam chí lược* (KR2i0020) toàn văn; sách khác chỉ giữ cửa sổ ±3 dòng quanh 安南, 交阯, 莫登庸, 黎維…, có mốc trang `<pb:…>` |
| `van-ban/` | Tệp chữ thuần: Project Gutenberg, OCR archive.org | Công cộng, ghi theo từng dòng | `core/tools/fetch-texts.py` | Chỉ giữ đoạn có từ khóa; tệp gốc không lưu |
| `sillok/` | *Triều Tiên vương triều thực lục*, nguyên văn chữ Hán, sillok.history.go.kr | Nguyên văn tiền hiện đại; không lấy bản dịch tiếng Hàn hiện đại | Lấy bằng tay qua Claude in Chrome (xem dưới) | 40 bài có 安南, đời Trung Tông–Nhân Tổ (1512–1638) |

**Bẫy từ khóa.** Trong sách Latin, `quinam` là đại từ (ai, cái nào) và `odia` là "những mối thù", không phải địa danh. `champa` khớp nhầm với champagne. Mọi từ khóa phải có ranh giới từ `\b`. Lượt đầu chưa có ranh giới từ đã kéo về 86 sách nhiễu, và chúng đã được loại.

**Thực lục Triều Tiên.** Mã bài có dạng `w<triều>_1YYMMLDD_NNN`: YY là năm trị vì, MM là tháng, L là cờ tháng nhuận, DD là ngày. Trung Tông và Nhân Tổ lên ngôi bằng phế lập nên năm lên ngôi là năm 1 (1506, 1623). Minh Tông, Tuyên Tổ và Quang Hải Quân tính năm 1 từ năm sau năm lên ngôi (1546, 1568, 1609). Đã kiểm một mốc: Tuyên Tổ năm 37 có tháng 9 nhuận, khớp năm 1604. Cách lấy: tìm `安南` → tab 원문 → lọc theo triều → `fetch('/id/<mã>')` trong trang, giữ khối `.view-text` của nguyên văn. Đuôi 【태백산사고본】… là chỗ trong bản gốc, nên giữ lại.

**Wikisource dùng `<pages index=…>`.** Một số trang (ví dụ bộ tục ngữ của Huỳnh Tịnh Của) chỉ ghép chữ từ không gian `Page:`, nên wikitext thô không có chữ. `fetch-sources.py` nay tự dựng lại các trang này bằng `action=parse`. Nếu ai đó sửa trang `Page:`, revid của trang chính không đổi, nên lần chạy lại không biết; muốn tải lại thì xóa tệp.
