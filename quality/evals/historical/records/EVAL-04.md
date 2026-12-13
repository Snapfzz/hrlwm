# Vòng 4 · Địa lý và giao thương Thuận Quảng

Đầu vào c77b54f8d5c2b6f212cbb9a79b29ca3816b5dd13. Đọc lại 6d848497b47aeac7ff2fbab1919f0b2bb3575e9d. Chỉ World Model. Ngày đối chiếu 12-12-2026.

## Sổ đối chiếu

Năm vai đọc độc lập gồm địa lý lịch sử, thủy văn, kinh tế hàng hải, sử Đại Việt và kỹ sư Lean. Sau đó có phản biện, người đọc sử mới và kỹ sư mới. Điều phối viên mở lại 4/4 tài liệu dưới đây. Hai bộ sử dùng bản chép Wikisource, chưa so bản khắc. Không coi hai bộ là nhân chứng độc lập.

- [TT16 · Đại Việt sử ký toàn thư, Bản kỷ XVI](https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十六). Dòng 324, Mậu Ngọ tháng 11, “鎭守順化處” nói đến việc trấn thủ Thuận Hóa. Dòng 482, Nhâm Thân, “外國商舶皆來販賣” tổng kết việc thuyền ngoại quốc đến buôn bán.
- [DNTL · Đại Nam thực lục tiền biên I](https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01). Dòng 134, Mậu Ngọ tháng 10, “建營於愛子” đặt dinh tại xã Ái Tử thuộc Vũ Xương. Giữ cách ghi tháng riêng theo sự việc của từng nguồn, chưa suy ra ngày đến. Dòng 157, Canh Ngọ tháng giêng, “移營於茶鉢” dời dinh đến Trà Bát và kiêm quản hai xứ. Dòng 165–166, Nhâm Thân tháng 7 và 11, “愛子江” là sông, “諸國商舶湊集” là lời tổng kết. Dòng 194, Ất Dậu, “泊越海口” thuộc vụ cướp ven biển. Dòng 232, Canh Tý tháng 5, “由海道駛回順化” xác nhận đường biển năm 1600. Bỏ diễn giải xin phép sau khi đọc lại.
- [Bảo tàng Lịch sử quốc gia, 20-07-2016](https://baotanglichsu.vn/vi/Articles/3098/19375/chua-nguyen-hoang-1525-1613-nguoi-mo-mang-bo-coi.html), đoạn “Năm 1558” kể đoàn thuyền vào “cửa Việt Yên”. Đây là bài thuật lại.
- [Nguyễn Tiến Đông, 24-04-2018](https://baotanglichsu.vn/vi/Articles/3096/68499/cuoc-tim-kiem-ly-so-chua-tien-nguyen-hoang.html), đoạn “Vậy là năm 1558” nêu cả “vượt Hoành Sơn bằng đường bộ” và đường thuyền. Phần tổng kết hai thời kỳ phân biệt các địa điểm dinh. Không chọn một hành trình năm 1558 hay đưa tọa độ hiện đại vào dữ liệu.

## Kết quả và giới hạn

Bảy địa danh, mười ghi nhận địa lý. Hai lời tổng kết nằm dưới mục 1572 không định ngày từng chuyến, cảng hay quốc tịch. Chưa đủ bằng chứng dựng tuyến buôn cụ thể. Tra cứu trả các ghi nhận theo năm, không suy ra khoảng tồn tại liên tục. Thiếu kết quả không có nghĩa nơi đó chưa tồn tại.

Lean 4.36.0, lake build Tram qua 30 tác vụ. Không có lỗi địa lý hoặc bằng chứng. 45 phát biểu. Sổ cái tăng từ 1.933 lên 2.017, trong đó 33 giá trị ở phân hệ địa lý. Chưa kiểm toán toàn bộ.

Thay từng biểu thức trong bản sao DiaLy.lean rồi chạy lake env lean, chỉ tính lỗi native_decide. Lượt đầu 7/8, lọt kiểm tra liên kết phát biểu cùng năm. Bổ sung phản ví dụ rồi đạt 8/8. Reviewer mới phát hiện có thể đổi xã đặt dinh thành huyện cùng câu. Sau sửa đạt 9/9 trên mẫu gồm vai trò xã, năm giao thương, đảo xã huyện, năm mốc, dẫn chứng mốc, bỏ liên kết, mã trùng, mất bản ghi và tráo địa danh. Chưa đánh giá toàn mô hình. Kiểm tra từ khóa không chứng minh diễn giải đúng. Vòng sau cần ràng buộc niên đại của các ghi nhận chưa gắn mốc và khảo cứu thêm địa điểm giao dịch.
