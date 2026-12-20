# Vòng 3 · World Model · 12-12-2026

Đầu vào c21861f1583d6d3e494497afb7758e58e72ce718. Bản kiểm tra lại ce0623a14f0ea36c3d6b9e6422fa8a019a2f211d. Chỉ kiểm tra vai trò và nguồn trong Tram. Không đánh giá bản thảo.

## Nhật ký nguồn

Ba đoạn đối chiếu độc lập ngày 12-12-2026. Các vai gồm sử gia Đại Việt, người đọc sử triều Nguyễn, kỹ sư Lean, phản biện, người đọc sử mới và kỹ sư mới. Người điều phối mở lại 3/3 nguồn dưới đây. Hai bản chép chữ Hán và một bản dịch, chưa đối chiếu ván khắc hay xác lập sự độc lập về truyền bản.

- TT16 · [Đại Việt sử ký toàn thư, Bản kỷ XVI](https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十六), Quý Mão và Ất Tỵ, dòng 207 và 218. “忠厚侯缺名” ghi tước, khuyết tên. Mục tháng 5 ngày 20 quy hành vi cho Trung Hậu hầu. Dẫn con em đến trước quân là chi tiết trực tiếp trong bản chép năm 1543. Ghi rõ nguồn cho cách hiểu đầu hàng sau lượt đọc lại.
- DNTL · [Đại Nam thực lục tiền biên I](https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01), phần Triệu Tổ, Ất Tỵ tháng 5 ngày Tân Tỵ, dòng 132. “名忠〈缺姓〉” ghi tên Trung, khuyết họ. Chưa đối chiếu quy đổi ngày.
- CM · [Khâm định Việt sử thông giám cương mục, Chính biên XXVII](https://cvdvn.net/wp-content/uploads/2018/03/khc3a2mc491e1bb8bnhvie1bb87tse1bbadthc3b4nggic3a1mcc6b0c6a1ngme1bba5c.pdf#page=638), bản dịch PDF trang 638, mục 1543 và tháng 5 năm 1545. “Trung hậu hầu Dương Chấp Nhất” gắn tên với tước, mục sau ghi người mời Nguyễn Kim đến doanh. Phản biện bổ sung chứng cứ này. Chưa xác minh Trung là tên khác của Dương Chấp Nhất.

## Kết quả

B5 trước đây chỉ đòi có mặt. Nay mốc có ràng buộc mất phải khớp danh sách người mất. Vai trực tiếp duy nhất áp dụng thí điểm cho nguyenKimMat theo TT16. Không mặc định mọi người có mặt đều hành động. Các vai tacNhan khác vẫn chỉ kiểm tra sự hiện diện.

Lean 4.36.0, lake build Tram thành công, 28 tác vụ. 8 nguồn, 38 phát biểu, 31 mốc, 21 phép chiếu. Không có lỗi loiBangChung. Sổ cái 1.933 giá trị theo công thức hiện tại, chưa kiểm toán toàn bộ.

Thay riêng từng biểu thức trong bản sao BangChung.lean, chạy lake env lean và kiểm tra lỗi native_decide. Sáu thay đổi gồm bỏ kiểm tra người trực tiếp, nới duy nhất thành có chứa, bỏ kiểm tra người mất, bỏ liên kết phát biểu, bỏ kiểm tra mã TT16, bỏ kiểm tra tên Trung khuyết họ. Lần đầu bắt 5/6. Thêm phản ví dụ cắt trích dẫn rồi bắt 6/6. Sau đó chỉ chỉnh diễn giải TT16 và build lại. Đây là mẫu kiểm thử cục bộ. Chưa đạt nghiệm thu toàn mô hình.

Tiếp theo cần kiểm tra các vai ngoài trường hợp thí điểm và sự phù hợp giữa trích dẫn với toàn văn. So khớp chuỗi không chứng minh tính đúng của diễn giải.
