# Luật đề xuất cho kiểm tra ngôn ngữ (vòng 9)

Tệp này là đề xuất. Chưa thêm vào `lean/` và chưa sửa `tram-lean`. Tác giả quyết định mức nghiêm (lỗi hay cảnh báo) và phạm vi áp dụng.

Nguồn dữ liệu: `tu-cam.tsv` (anachronism), `tu-vung.tsv` (từ thời kỳ), `ca-dao-tuc-ngu.tsv` (tục ngữ, có cột `noi_dung_lich_su_moc`).

## 1. Từ cấm (`tu-cam.tsv`)

| Mức | Hành động | Áp dụng khi |
|---|---|---|
| `loi` | Báo lỗi, chặn | Từ xuất hiện trong lời kể hoặc lời thoại của hồi lấy bối cảnh trước `nam_uoc_chung` |
| `canh_bao` | Cảnh báo, tác giả xem lại | Cùng điều kiện, nhưng nghĩa có thể là nghĩa cổ (ví dụ "nhà nước" = triều đình) |

Quy tắc chung:
- Kiểm tra theo từ đầy đủ, có ranh giới từ, không kiểm theo chuỗi con (ví dụ "phút" không khớp "phút chốc" hay "ngày mai" không khớp "ngày mai đây").
- Đối chiếu `thay_the_1601` để gợi ý từ thay thế.
- Ngoài thoại và lời kể: ghi chú của tác giả, chú thích, và trích dẫn tư liệu được đánh dấu là văn bản hiện đại. Không báo lỗi các phần này.
- Mốc `nam_uoc_chung` là ước lượng (cột `do_tin`). Không dùng để báo lỗi chắc chắn khi `do_tin` là `pho_bien`; khi đó chỉ cảnh báo.

## 2. Tục ngữ và ca dao trong văn

1. Tìm câu trích trong văn (khớp không dấu, bỏ dấu câu) với cột `van` của `ca-dao-tuc-ngu.tsv`.
2. Nếu `noi_dung_lich_su_moc` có mức `loi` thì báo lỗi nếu bối cảnh trước năm đó. Nếu chỉ có mức `canh_bao` thì cảnh báo.
3. Không báo lỗi chỉ vì `nam_ghi` (1897). Năm ghi chép không phải năm ra đời: tục ngữ thường được ghi lại muộn hơn nhiều so với lúc lưu hành. Chỉ nội dung trong câu mới quyết định tính anachronism.
4. Câu không có trong tệp: báo "chưa kiểm", không báo lỗi.

## 3. Hô xưng theo bậc và quan hệ

Chưa có bảng đầy đủ. Đề xuất bảng `xung-ho.tsv` gồm: `nguoi_noi`, `nguoi_nghe`, `quan_he`, `bac_tuong_quan` (trên/dưới/ngang), `tu_xung`, `tu_goi`, `nguon`. Lấy dữ liệu gốc từ `tu-vung.tsv` (loại `xung_ho`, `chuc_tuoc`) và từ sử liệu, không tự suy.

Quy tắc kiểm đề xuất:
- Bề tôi nói với vua phải dùng tự xưng hạ thấp (thần, tôi) và gọi vua bằng danh xưng triều đình, không dùng ta–mày ngang hàng.
- Ngôi thứ hai "mày", "mi" chỉ dùng khi người nói ở vai trên hoặc thân mật. Cảnh báo khi người dưới gọi người trên như vậy.
- Vợ tự xưng "thiếp" trong văn cổ; "tôi" dùng cho người không rõ bậc trong lời kể.
- Cảnh báo khi xưng hô đảo bậc trong cùng một cảnh.

## 4. Chức tước theo triều đại

Đề xuất tách bảng theo triều: nhà Mạc (sau 1527), Lê trung hưng (sau 1533), Trịnh (Đàng Ngoài), Nguyễn (Đàng Trong). Mỗi dòng có chức, triều, năm xuất hiện, nguồn (Toàn thư TT16–18 hoặc Khâm định cương mục). Lệnh kiểm:
- Chức có trong từ điển chung nhưng chưa có mốc sử: "chưa kiểm", cảnh báo.
- Chức thuộc triều Nguyễn sau 1802 (tổng đốc, tuần phủ, án sát, bố chánh; xem `tu-cam.tsv`): báo lỗi trong bối cảnh Mạc–Lê–Trịnh–Nguyễn trước 1600.
- Không tự thêm chức sử liệu chưa có. Phần này còn trống trong vòng 9.

## 5. Lời kể và lời thoại

Đề xuất hai mức, tác giả quyết định:
- Lời thoại: áp dụng đầy đủ mục 1 (lỗi và cảnh báo). Đây là phần nhân vật "nói", nên phải đúng thời.
- Lời kể: áp dụng đầy đủ với các mục thuộc đồ vật, món ăn, chức tước, thời gian đo đếm (`loai` = `do_vat`, `mon_an`, `chuc_tuoc`, `don_vi`, `thoi_gian`). Với mục khái niệm trừu tượng (`tan_ngu_han_viet` như "xã hội", "văn hóa") chỉ cảnh báo, vì người kể có thể dùng giọng hiện đại có chủ đích.

Lý do: lời kể thường là giọng người viết sau này. Dù vậy, vật và chức tước sai thời là lỗi nhìn thấy được ngay, không thể biện minh bằng giọng kể.

## 6. Ghi chú vận hành

- Không ghép các kiểm tra này thành một lệnh duy nhất trước khi tác giả chọn mức. Chạy ở chế độ báo cáo trước.
- Mỗi kết quả nên ghi câu, dòng, từ, mục trong tệp, và mức. Ví dụ: `loi: "phút" (tu-cam.tsv, thoi_gian, 1800) tại hồi X dòng Y`.
- Danh sách còn thiếu: bảng xưng hô, bảng chức theo triều, ca dao (chỉ có tục ngữ). Xem README.md mục "Khoảng trống".
