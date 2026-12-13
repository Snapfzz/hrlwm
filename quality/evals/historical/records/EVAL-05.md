# Vòng 5 · Địa giới hành chính Thuận Quảng

Ngày đối chiếu 12-12-2026. Đầu vào 5a3c06c410b7ce2a6fb6eb102ba2b3d19acfd823. Bản đọc lại fedd7d6abf616032a6d76d7f4b3e8ece744e88cc. Phạm vi World Model.

## Kết quả đối chiếu

Hai người nghiên cứu địa lý Thuận Hóa và Quảng Nam, một người đọc niên đại và một kỹ sư đọc độc lập. Sau bốn báo cáo có một lượt phản biện và hai người mới đọc lại sử liệu và mã. Người điều phối mở lại các đoạn dưới đây. Các bản dịch cùng dựa trên một bộ sử nên không tính thành các chứng nhân độc lập.

| Mã | Dẫn chiếu | Nội dung và giới hạn |
|---|---|---|
| hc.tq | [Đại Nam thực lục tiền biên I](https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01), Canh Ngọ tháng giêng, dòng 157, chú “黎順化二府九縣三州” | Thuận Hóa có 2 phủ, 9 huyện và 3 châu. Quảng Nam có 3 phủ và 9 huyện. Chú hồi cố, chưa suy ra ranh giới hay thời điểm đổi các tên có chữ 古. |
| hc.db | [Cùng quyển](https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01), Giáp Thìn, dòng 247, “置為奠磐府，管五縣” | Đặt phủ Điện Bàn thuộc Quảng Nam, quản 5 huyện. Lô này chỉ bao gồm nhánh Điện Bàn. |
| TT16 | [Toàn thư XVI](https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十六), Chính Trị, Canh Ngọ tháng giêng, dòng 438 “順化，廣南等處” | Đối chiếu phạm vi hai xứ. Đoạn này không xác nhận riêng danh sách 32 quan hệ. |
| Tên đọc | [Bản dịch chép lại](https://dainamthucluc.wordpress.com/2024/08/11/thuc-luc-ve-thai-to-gia-du-hoang-de-nguyen-hoang/), dòng 61–62 “Phủ Tiên Bình”, “phủ Hoài Nhân”. [Báo Đà Nẵng](https://baodanang.vn/nhung-dau-moc-lich-su-ve-sap-nhap-thay-doi-hanh-chinh-tinh-quang-nam-3154293.html), mục Giáp Thìn, dòng 95 “Hòa Vang” | Dùng dạng đọc của bản dịch cho 1570 và cách gọi trong bài tổng hợp cho 1604. 和榮 ghi Hòa Vang. Không xác lập phát âm đương thời. |

Đã đối chiếu 32/32 quan hệ trực thuộc với bản chép Hán trực tuyến. Chưa so ván khắc. Giữ riêng xã Ái Tử và huyện Vũ Xương của lớp địa lý cũ. Không tự nối ghi nhận khác năm.

## Nhập và truy vấn

Trong lean/Tram/DonVi.lean, nhom nhận danh sách mã Hán chung cấp và chủ quản. nhap nhận danh sách lô Lean đã phiên nhập, từ chối toàn bộ nếu có lỗi. Mỗi lô có bộ đối chiếu cấu trúc riêng. Thêm nguồn mới cần bổ sung quy tắc đối chiếu. Chưa có trình tự trích xuất từ văn bản tùy ý. Thứ tự trong mỗi nhóm theo thứ tự nguồn.

| Truy vấn duongDan | Kết quả |
|---|---|
| 1570 奠磐 | Điện Bàn → Triệu Phong → Thuận Hóa |
| 1599 奠磐 | Chưa có dữ liệu |
| 1604 奠磐 | Điện Bàn → Quảng Nam |
| 1604 和榮 | Hòa Vang → Điện Bàn → Quảng Nam |

35 dòng trong hai lô, 33 tên đọc, 34 cặp tên chữ Hán và cấp, 32 quan hệ trực tiếp. Tăng 99 giá trị địa lý và 14 giá trị của hai phát biểu. Sổ cái từ 2.017 lên 2.130 theo công thức hiện tại, chưa kiểm toán toàn bộ. Không đếm quan hệ bắc cầu. Mã chữ Hán chỉ phù hợp mẫu này, cần tách định danh khi gặp hai địa danh đồng tự trong một lô.

## Kiểm thử

Lean 4.36.0, lake build Tram thành công với 32 tác vụ, 47 phát biểu, không có lỗi hành chính. Chạy từng bản sao thay một điều kiện bằng lake env lean, chỉ tính lỗi native_decide. Lần đầu 7/8, lọt thay đổi năm trong hồ sơ nguồn. Sau khi thêm phản ví dụ, reviewer còn chỉ ra nhãn sai nhưng không rỗng vẫn được chấp nhận. Tách bảng tên đọc, kiểm tra Lê Giang đến Quảng Nam. Lượt cuối 8/8 với tám điều kiện gồm cấp, tên đọc đúng bảng thay cho kiểm tra chỉ rỗng, mã lô, mã đơn vị, nguồn, cấu trúc văn bản, lọc theo năm và năm nguồn. Chưa kiểm toán mọi cách sửa bảng tên gốc hoặc toàn bộ model.
