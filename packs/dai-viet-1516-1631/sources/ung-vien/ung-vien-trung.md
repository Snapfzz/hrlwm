# Ghi chú nguồn ứng viên: văn bản Trung Quốc Minh (1400–1700) về Đại Việt, Nam Hải, Đông Nam Á

Ngày lập: 2026-12-12. TSV đi kèm: `/tmp/claude-0/s/067761670493/scratchpad/kho/ung-vien-trung.tsv`

## 1. Tình trạng lần tra cứu này (quan trọng)

- Lượt đầu gọi MediaWiki API thành công, liệt kê được tiểu mục của các sách gốc (xem mục 2).
- Sau đó, tôi gửi quá nhiều yêu cầu liên tiếp (vòng thử lại khi gặp lỗi), nên zh.wikisource trả HTTP 429 cho mọi truy vấn, kể cả `list=search` và `list=allpages`. Đây là lỗi của chính tôi trong lúc viết script, không phải giới hạn của nguồn.
- Đã chờ tổng cộng khoảng 40 phút và thử lại; vẫn 429 ở lần thử cuối (`apprefix=越嶠`).
- Hệ quả: **chưa kiểm được** các sách tìm kiếm riêng (xem mục 4). Không ghi bất kỳ URL nào mà tôi chưa mở hoặc chưa thấy trong danh sách API.

## 2. Cấu trúc đã kiểm (qua API `list=allpages`, không tải nội dung)

- **明實錄** (gốc): `明實錄/<tên đế>實錄/卷...`. Tổng 102 tiểu mục kể cả bìa, phần mở đầu.
  - 世宗肅皇帝實錄 (嘉靖, 1521–1566): có 卷001–卷020 (20 trang), cộng 序, 進實錄表, 修纂凡例, 修纂官. Chỉ 20 quyển, trong khi bộ gốc dài hơn nhiều: cần đối chiếu số quyển thực tế.
  - 大明穆宗莊皇帝實錄 (隆慶, 1567–1572): chỉ có 卷之1–卷之3.
  - 神宗顯皇帝實錄 (萬曆, 1573–1620): chỉ có 卷一 và 序. **Thiếu gần như toàn bộ** giai đoạn quan trọng nhất cho 1516–1631.
  - 光宗貞皇帝實錄 (泰昌, 1620): 卷一–卷八.
  - 武宗毅皇帝實錄 (正德, 1506–1521): chỉ có 序 và 修纂凡例, **không thấy trang 卷**.
  - 大明孝宗敬皇帝實錄 (弘治, 1488–1505): có nhiều trang 卷之一–九 (ngoài phạm vi, nhưng là nền cho 1516).
  - Không có tiểu mục nào cho 熹宗 hay 思宗 (1621–1644) trong danh sách này.
  - Các đế khác (成祖, 宣宗, 英宗, 太宗, 太祖, ...) không thuộc 1516–1631, không ghi chi tiết.
- **明世宗實錄** (gốc riêng): 卷一–卷四. Có thể trùng với 世宗肅皇帝實錄, cần đối chiếu trước khi tải.
- **東西洋考**: 卷一–卷十二, 凡例, 小引, 序 (周起宗, 王起宗). Có thêm nhánh 四庫全書本: 全覽, 卷01–卷12. Đây là bản đã đối chiếu tốt nhất cho chủ đề Nam Hải.
- **殊域周咨錄**: 序, 卷一–卷二十五 (25 quyển đều có trang).
- **星槎勝覽**: 卷1, 卷2, 前集目錄, 後集目錄, 序.
- **西洋朝貢典錄**: 自序, 卷上, 卷中, 卷下.
- **瀛涯勝覽, 皇明經世文編, 華夷變態, 真臘風土記**: chỉ thấy trang gốc, không thấy tiểu mục (真臘風土記 có thêm nhánh 四庫全書本).
- **武備志**: trang gốc và 序; chưa thấy các quyển.
- **明史**: có tiểu mục `明史/卷N` (danh sách đầy đủ hơn 300 trang, bị cắt ngắn khi liệt kê). **Chưa xác nhận** tiêu đề 卷315 và 卷320–324 cụ thể; cần gọi lại `prefix=明史/卷31` và `明史/卷32`.

## 3. Việc cần làm để hoàn thiện khi API khôi phục

1. Gọi `list=allpages` (không dùng `list=search` quá nhiều), tối đa 1 yêu cầu/1.5 giây, dừng ngay khi gặp 429 và chờ lâu hơn (≥ 30 phút). Không thử lại dồn dập.
2. Kiểm tra các tên chưa có kết quả: 越嶠書, 安南圖志, 皇明象胥錄, 籌海圖編, 鄭開陽雜著, 海語, 粵大記, 蒼梧總督軍門志, 天下郡國利病書, 明會典, 國榷, 萬曆野獲編, 安南棄守本末, 南越筆記. Dùng tiền tố (`apprefix`) như 越嶠, 安南, 交阯, 海語, 籌海, 皇明象胥, 粵大記, 國榷, 野獲, 棄守, 南越, 明會典, 天下郡國.
3. Với 明實錄, cần xác định **神宗 (萬曆) và 武宗 (正德) có nguồn chính thức khác** (ví dụ trang nào đó của 中央研究院 hoặc 國立故宮 hoặc ctext/archive.org) vì zh.wikisource hiện không có đủ.
4. Mở và đếm quyển của 殊域周咨錄 (các quyển liên quan 安南, 占城, 暹羅, 真臘, 日本, 朝鮮) và 西洋朝貢典錄; đánh dấu quyển có 安南/交阯.
5. Ghi nguồn bản quyền: nội dung gốc thuộc công cộng; bản chuyển tự và chấm câu trên 維基文庫 theo CC BY-SA (kiểm lại điều khoản ở chân trang từng trang trước khi tái sử dụng).

## 4. Chưa kiểm được (không đưa vào TSV như ứng viên đã xác nhận)

- 越嶠書, 安南圖志, 皇明象胥錄, 籌海圖編, 鄭開陽雜著, 海語, 粵大記, 蒼梧總督軍門志, 天下郡國利病書, 明會典, 國榷, 萬曆野獲編, 安南棄守本末, 南越筆記: **chưa có kết quả tìm kiếm** do 429.
- ctext.org và archive.org: chưa truy cập (không nằm trong lượt API này).

## 5. Lưu ý về cột năm soạn và tác giả

- Năm soạn và tên tác giả trong TSV là kiến thức nền, đánh dấu "(待核)". Cần đối chiếu trang đầu từng sách trước khi trích dẫn.
- 真臘風土記 (周達觀, 1297) và 華夷變態 (Nhật Bản, thế kỷ 17) không phải văn bản Minh; giữ lại làm nền, ưu tiên thấp.
- 明史 là sách soạn đời Thanh (1739). Dùng để đối chiếu, không coi là nguồn chính Minh.
