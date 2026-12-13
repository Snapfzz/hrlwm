# Vòng 2 · Hồi 4 và chứng cứ về Nguyễn Uông

Ngày 12-12-2026. Đầu vào f9dd1a2afb96e9149fc71b38cf00b16d45e61f9c. Bản đọc lại 0fc5e26fa57be58f8bb68ea32c0f997e490ca423. Quy trình cập nhật tại 81d329b. Vòng chưa đạt nghiệm thu toàn bộ.

## Nhật ký đối chiếu

Ba đoạn đã mở và kiểm tra lại trên bản chép chữ Hán Wikisource ngày 12-12-2026. Chưa so ảnh ván khắc. Sử gia Đại Việt và sử gia khu vực tra cứu độc lập. Người điều phối và một người đọc sử mới kiểm tra lại. Hai bộ cùng thuộc truyền thống sử quan nhà Nguyễn, không suy ra hai nhân chứng độc lập.

| Mã | Nguồn và vị trí | Chữ gốc | Phạm vi chấp nhận |
|---|---|---|---|
| U1 | [Đại Nam liệt truyện tiền biên II](https://zh.wikisource.org/wiki/大南列傳前編/卷二), 皇長子汪 | 尋爲鄭檢所害，薨。〈年缺。〉 | Sách quy trách nhiệm cho Kiểm, khuyết năm mất. Ất Tỵ thuộc việc phong tước. Không xác định ai trực tiếp ra tay. |
| H1 | [Đại Nam thực lục tiền biên I](https://zh.wikisource.org/zh-hant/大南寔錄前編/卷一), đoạn trước lần đầu trấn Thuận Hóa | 與阮於己謀，遂稱病 | Hoàng bàn với Ư Dĩ rồi cáo bệnh. Riêng câu này không xác định giả dại. |
| H2 | [Đại Nam liệt truyện tiền biên III](https://zh.wikisource.org/zh/大南寔錄/大南列傳前編/卷3), 阮於己, đoạn gia thế và đoạn 鄭檢忌其功 | 勸太祖佯爲得心疾 | Ư Dĩ khuyên giả mắc tâm bệnh. Bỏ lời phủ định ở cuối hồi. Cảnh nhà Côn và cách diễn trước Kiểm là hư cấu. |

Bác bỏ việc dùng sự im lặng của TT16 như lời chứng thứ hai. Chưa kiểm kê toàn bộ dị thể tên trong TT16. Khoảng 1549–1556 là giới hạn sẵn có của truyện. Không có căn cứ ở ba đoạn này để xác lập năm 1550.

## Đọc độc lập và phản biện

- Sử Đại Việt, sử khu vực, kiểm tra khoảng trống, kỹ sư Lean và nhóm phản biện phát hiện lỗi nguồn, khả năng tráo lời chứng cùng thời và nguy cơ đếm hai bộ sử cùng truyền thống. Sửa B2 trong lean/Tram/BangChung.lean. Chưa mở rộng kiểm tra chủ đề cho toàn bộ mốc.
- Gia tộc, chính trị và tâm lý đọc cảnh từ bữa cơm đến lúc Hoàng về. Giữ khả năng vừa đau buồn vừa tự kiềm chế. Còn mở việc Hoàng trở lại nhà Côn khi bị theo dõi và hồ sơ quyết định thật.
- Nhân học nêu nghi vấn ước lượng số thúng theo đinh thuyền. Chưa xác minh tải trọng. Phê bình, biên tập và đạo diễn đề nghị giữ nhịp kết bằng hình ảnh. Tách ghi chú sử khỏi cảnh.
- Độc giả đầu đọc bản chữ tách từ Markdown, lượt sau đọc chương Markdown. Cả hai vướng đường đi của dây cứu người. Bổ sung đầu dây trên bờ và đầu dây từ thuyền. Chưa đánh giá bản xuất bản có tranh.
- Ba vai mới đọc lại bản 0fc5e26. Sau đó sửa thêm hai kiểm thử và câu trao dây. Chưa tính lượt này là một vòng nghiệm thu mới.

## Chạy kiểm tra

Lean 4.36.0 trên bản sao các tệp cần thiết của PR. lake build, lake exe kiemtra và lake build xuat thành công. Bốn hồi qua kiểm tra văn bản, ba ngoại lệ cũ còn nguyên. Sổ cái trả 1.908 giá trị theo công thức hiện có, chưa kiểm toán từng giá trị. Năm phản ví dụ riêng cho Uông bị chặn gồm đổi trạng thái, ép một năm, tráo chứng cứ, nới khoảng năm và cắt mất lời quy trách nhiệm. Chưa đo tỷ lệ đột biến toàn model. Không chấm tổng điểm hay tuyên bố đã xác minh toàn bộ lịch sử.
