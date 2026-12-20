# Vòng 7 · Đánh giá World Model và kế hoạch, trọng tâm Đại Việt

Ngày 12-12-2026. Đầu vào đóng băng dc36f8c3f0e847e8d8a2008b032b977e84aaf457 (worktree riêng, build cache sẵn). Phạm vi World Model; không đọc, không chấm văn các hồi.

## Chỉ đạo của tác giả cho vòng này

Model phải làm giàu dữ liệu **bối cảnh Việt Nam**, vì truyện viết về Việt Nam. Không lan man sang vùng khác. Nguồn nước ngoài (Minh sử, Minh thực lục, ghi chép phương Tây) chỉ giữ phần chạm tới Đại Việt: An Nam, Mạc, Lê, biên giới, sứ bộ, cống, buôn bán với Đại Việt. Dữ liệu nước ngoài không chạm Việt Nam không được tính vào sổ tham số.

## Cách chạy

Lượt đầu, năm vai độc lập, không thấy báo cáo của nhau và đều được tự tra mạng:
- researcher (mô hình nhỏ): sử Đại Việt, sử khu vực (Minh sử), kiểm toán khoảng trống, địa lý lịch sử;
- reviewer (mô hình trung): kỹ sư Lean.

Sau đó red team (mô hình trung) đọc năm báo cáo, thử bác bỏ và soát độ lệch trọng tâm. Điều phối viên tự mở lại các chỗ nặng nhất (dưới đây). Các vai là vai mô phỏng, không phải chuyên gia có chứng chỉ. Lượt đọc lại độc lập trên SHA mới thuộc kế hoạch, chưa chạy.

## Kết quả đo

| Hạng mục | Kết quả | Cổng |
|---|---|---|
| `lake build`, `kiemtra`, `xuat` | qua; 0 lỗi, 3 chỗ chờ tác giả | qua |
| Câu trích Toàn thư đối chiếu máy | 25/25 khớp; nhưng chỉ 25/47 phát biểu được máy đối chiếu | chưa đạt |
| Kiểm thử đột biến (kỹ sư Lean tự chọn, nặng về chỗ yếu) | 112/194 = 57,7%; 82 sống: 3 tương đương, 3 dư, 76 lỗ thật. Riêng nhóm lỗi tác giả dễ mắc: 99/140 | **chưa đạt** (≥95%) |
| Đột biến do người viết luật chọn (vòng trước) | 52/52 | không tính là độc lập |
| Sổ tham số | 3.270 / 1.000.000; Minh sử chiếm 1.137 (34,8%), trong đó phần chạm An Nam chỉ khoảng 13 | **chưa đạt**, và lệch trọng tâm |
| Phát biểu đã người kiểm | sử Đại Việt 34/47; địa lý 11/12 phát biểu, 35/35 đơn vị Hán tự; Minh sử 505/505 tự động, 58 bằng tay | |

## Điều phối viên mở lại

- **DV-02 · xác nhận.** 大南列傳前編 卷二, 公主列傳: 「皇女玉寶，太祖皇帝姊也，適鄭檢。…丙戌秋，鄭宮災，薨」. Con là Trịnh Tùng (sinh 1550) nên 丙戌 là 1586. Mô hình ghi "chưa có nguồn chép riêng", `hienDen` 1590: sai.
- **DV-01 · hạ từ blocker xuống major.** 大南寔錄前編 卷01 dừng ở 癸丑 1613, không có lũy. 卷02 mục 庚午十七年 (1630): 「築長育…壘」, đề xuất của 陶維慈 (Đào Duy Từ); mục 辛未十八年 (1631): 「日麗壘…成」. Năm đúng, chỉ sai quyển. Con số 1627 của en.wikipedia là sai.
- **LE-03 · xác nhận bằng thí nghiệm.** Xóa dòng 5 của `minh.tsv`: `lake build` "Build completed successfully", `kiemtra` thoát 0. Lake không theo dõi tệp `include_str`.
- **GA-01 · hạ xuống major, chuyển tác giả.** `dungPhanNgan` (HieuBiet.lean:16) là bí mật trong truyện: "Côn đứng sau cuộc nổi dậy năm Canh Tý". TT18 gán việc ngầm sai Phan Ngạn cho Nguyễn Hoàng. Đây là lựa chọn cốt truyện, thuộc Causal Model, ngoài phạm vi World Model. Việc của mô hình chỉ là khai một khoảng trống cho nó: vì sao sử để trống chỗ cho người thứ ba, và người thật vẫn giữ việc của mình.

## Phát hiện đã gộp theo nguyên nhân gốc

Mức nghiêm trọng sau red team. Mã gốc ghi trong ngoặc; chi tiết, URL và đoạn trích nằm trong báo cáo từng vai.

### A. Bằng chứng Việt chưa đủ hoặc sai chỗ
1. **Mốc xác lập chỉ dựa Wikipedia** (DV-03, DV-04, GA-10, RT-01, major): `tranCaoDayBinh`, `macChemTranCung`, `macLenNgoi`, `nbkVeAm`, `nbkMat`, `duyTuMat`. Toàn thư quyển 15 chỉ chép vợ con Trần Thăng bị giết; chữ "giết" chỉ có ở en.wikipedia (RT-01). Trần Cảo là 1516 theo TT15, không phải 1515, và việc đi tu chép ở TT15 chứ không phải TT16 (DV-05).
2. **Ghi sai quyển, ghi quá nguồn** (DV-01, DV-06, DL-05, GA-08):
   - lũy ghi quyển 1 thay cho quyển 2;
   - "dẹp" Phan Ngạn trong khi nguồn không ghi kết quả;
   - chủ thể 表奏 năm 1558 là Trịnh Kiểm;
   - `soanLeBinhAnVuong` ghi TT18 cho năm 1599, đúng ra là TT17.
3. **Người thật thiếu năm mất hay vai trò** (DV-02, GA-04, GA-05, GA-06, GA-07, GA-12):
   - Ngọc Bảo mất 1586;
   - Tống Đức Vị và Trịnh Tùng trong cái chết của Anh Tông;
   - 武郡公 ở việc bắt Mạc Mậu Hợp 1592;
   - thí nghiệm cho thấy có thể thêm người giết Anh Tông hay Trịnh Kiểm mà kiểm tra vẫn xanh.
4. **Dị danh, dị niên chưa ghi** (DV-08, DV-09, DV-10, GA-11): 阮潢 và 阮演; Mạc Mậu Hợp 1592/1593; tuổi thọ Nguyễn Bỉnh Khiêm. Đào Duy Từ mất 1634 đã được red team giải quyết bằng ĐNTL quyển 2.
5. **Địa lý** (DL-01..09):
   - đọc 越海口 thành "cửa Việt";
   - quan hệ thuộc Vũ Xương gắn năm 1558 dựa trên chú của người biên soạn năm 1844;
   - không có dinh nào sau 1570, dù Phước Yên 1626 có trong ĐNTL quyển 2 (DL-03);
   - bỏ vế 「市無二價，人不為盜」 (DL-08);
   - hai bản ghi tách ra từ cùng một câu nguồn (DL-06).

### B. Fiction và việc của người thật
6. **Chỗ trộn thật–hư chưa khai** (GA-02, GA-03, LE-11, major):
   - 6 sự kiện không chiếu lên mốc, cũng không khai khoảng trống;
   - 9 sự kiện có sử mà vẫn trộn hư cấu;
   - `khoangTrongChuaKhai` chỉ quét hồi đã viết, nên hiện trả rỗng.
7. **GA-01** (major, chờ tác giả): như trên.

### C. Kiểm tra máy còn hở
8. **Sổ tham số** (LE-01, blocker cổng): 3.270, không in ở đâu. Có giá trị mặc định, `den = tu` lặp và can chi suy ra bị đếm (khoảng 6,5%). Minh sử chiếm 34,8% mà gần như không chạm Việt Nam.
9. **Luật có thể gỡ mà vẫn xanh** (LE-02): 17 luật trong `tatCaLoi`, 14 đột biến logic sống.
10. **Mốc bỏ hoặc hạ trạng thái được** (LE-04): 10/31 mốc không có sự kiện chiếu.
11. **Đối chiếu corpus lừa được** (LE-05, LE-06, RT-02): không có độ dài trích tối thiểu (`卒` gặp 32 lần dưới 16 mục); khoảng năm nới được ra cả tệp; `tep := ""` tắt kiểm; DNTL, DNLT, CM chưa có tệp nên 22/47 phát biểu không được máy kiểm.
12. **Tri thức "không thể biết"** (LE-07): `dungBiet` dùng tên cảnh tự do và số hồi gõ tay.
13. **`minh.tsv` không theo dõi** (LE-03, LE-21).
14. **Minor còn lại** (LE-08..23):
    - mã trùng: `daoDuyTu` có hai bản ghi;
    - `chet ⊆ coMat`;
    - cờ `daViet`;
    - ngoại lệ trùng;
    - kiểm tautology ở DonVi;
    - `xuat` chưa xuất bảng bằng chứng.

### D. Minh sử: lệch trọng tâm
15. Bộ 505 dòng giữ 182 dòng về các tỉnh nội địa Trung Hoa (lũ, cứu đói, tế lễ). Trong khi đó nó bỏ ít nhất 9 mục Mạc/Lê/An Nam:
    - 1537–1541, Mạc nạp khoản, lập 安南都統使司;
    - 1597 黎惟潭;
    - 1607;
    - 1623.

    Ngoài ra còn bỏ ba dòng cống của An Nam và Lưu Cầu (1524, 1544, 1564), cùng năm 1620 (MS-01..05).

## Kế hoạch vòng 7

Thứ tự theo chỉ đạo: dữ liệu Việt trước, sửa sai sử, rồi mới vá máy kiểm. Không sửa văn, dàn ý, quyết định nhân vật. Lỗ hổng bằng chứng thành mục nghiên cứu mở, không bịa.

**Bước 1 · Đưa Minh sử về đúng chỗ**
- Bỏ `MinhSu.soGiaTri` khỏi sổ tham số.
- Thay bộ 505 dòng bằng bảng "Minh–Đại Việt" chỉ gồm các mục chạm An Nam, khoảng 25 dòng: chuỗi 1527–1541 (Mạc, 納欵, 都統使司), 1597 (黎惟潭), 1607, 1623, các lần cống của An Nam. Chép từ 明史 本紀 và 安南傳, có locator và oldid.
- Mốc Mạc đầu hàng giữ song song 1540 và 1541 (dị bản), ghi rõ nguồn của từng năm.
- Không vá MS-02, 05, 06, 07: tháng nhuận và thiên tai nội địa Trung Hoa ngoài trọng tâm.
- Theo dõi tệp dữ liệu, hoặc nhúng dữ liệu vào Lean, để sửa dữ liệu là build lại (LE-03).

**Bước 2 · Corpus Việt**, thêm vào `nghien-cuu/nguon/` kèm `tep`, để máy đối chiếu được:
- Toàn thư **quyển 15** (1516–1532): Trần Cảo, Trần Thăng, Mạc lên ngôi.
- Đại Nam thực lục tiền biên **quyển 1–2** (1558–1634).
- Đại Nam liệt truyện tiền biên **quyển 1–3**.
- Cương mục chính biên **quyển 27–31** (chữ Hán, nếu mở được).
- Phủ biên tạp lục quyển 1 (bản Hán Nôm, nomfoundation).
- Ô châu cận lục (nếu mở được).

Ghi ấn bản, URL, oldid. Hai bản chép của cùng một bộ không tính là hai nhân chứng.

**Bước 3 · Sửa sai sử theo nguồn đã mở**
- Ngọc Bảo mất 1586, kèm phát biểu và mốc ĐNLT.
- Lũy Trường Dục, Nhật Lệ chuyển sang ĐNTL quyển 2, có trích.
- Sáu mốc Wikipedia: bổ sung trích sơ cấp (TT15, ĐNTL q.2) hoặc hạ xuống `giaThuyet`. Thêm luật: mốc `xacLap` phải có ít nhất một phát biểu từ nguồn `soCap`.
- Trần Cảo 1516 theo TT15; sửa câu diễn (DV-06, DL-05, GA-08); ghi dị danh, dị niên (DV-08, DV-10, GA-11).

**Bước 4 · Làm giàu bối cảnh Thuận Quảng 1558–1631**, chỉ từ nguồn đã mở:
- Dinh: Ái Tử 1558, Trà Bát 1570, Dinh Cát 1600, Phước Yên 1626 (ĐNTL q.2), Kim Long 1636 ngoài khung.
- Định chế và thuế: thuế ruộng 1586; các ty, chức quan 1614–1615.
- Giá cả, kho tàng: giá gạo 1608, kho Thuận Hóa và chùa Thiên Mụ 1601.
- Mở cõi: Phú Yên 1611.
- Đường biển và cửa biển, buôn bán (bổ sung vế 「市無二價，人不為盜」).
- Người thật bên Nguyễn: Nguyễn Phúc Nguyên, Đào Duy Từ 1625.
- Đo lường, tiền tệ, phẩm trật, lịch: chỉ khi có nguồn Việt; chưa có thì ghi mục nghiên cứu mở.

Mỗi bản ghi mới có phát biểu, trích, năm can chi, và được máy đối chiếu.

**Bước 5 · Khoảng trống và việc của người thật**
- Khai khoảng trống cho 6 sự kiện chưa chiếu và 9 sự kiện có trộn.
- `khoangTrongChuaKhai` quét mọi sự kiện, không chỉ hồi đã viết.
- Mốc chép tác nhân thì sự kiện phải giữ đúng tác nhân. Thêm `tacNhan` cho Trịnh Tùng và Tống Đức Vị (1573), 武郡公 (1592), Trịnh Kiểm (Uông, ở mức giả thuyết).
- Luật: người không phải tác nhân trong nguồn thì không được `keGiet` ở sự kiện có nguồn.
- GA-01 ghi vào HANDOFF, chờ tác giả.

**Bước 6 · Vá máy kiểm**
- Câu trích tối thiểu 6 chữ Hán và phải định danh một vị trí duy nhất.
- Nguồn sơ cấp có phát biểu thì phải có `tep`, hoặc khai rõ "chưa có trong corpus"; `kiemtra` in số đã đối chiếu trên tổng.
- Mỗi luật có phản ví dụ riêng chạy trên dữ liệu thật (LE-02).
- `dungBiet` trỏ mã sự kiện thật (LE-07).
- Mã nhân vật và sự kiện duy nhất; `chet ⊆ coMat`.
- `kiemtra` in sổ tham số; `xuat` xuất bảng bằng chứng.

**Bước 7 · Đo lại và đọc lại độc lập**
- Chạy lại bộ đột biến của kỹ sư Lean vòng này (194 đột biến, `r7/lean-eng`) cộng đột biến mới. Mục tiêu ≥95%, báo mẫu số và đột biến sống.
- Sổ tham số tính lại, chỉ phần Việt Nam.
- Lượt đọc lại do người mới làm: researcher sử Việt, địa lý (mô hình nhỏ); reviewer Lean và red team (mô hình trung). Họ được làm lại các kiểm nguồn quan trọng trên SHA mới.

**Ước lượng sổ tham số:** bỏ Minh sử thì còn khoảng 2.130. Bước 2 và 4 tăng được dữ liệu Việt thật, nhưng 1.000.000 vẫn còn rất xa. Báo cáo sẽ ghi trung thực "chưa đạt", không độn.

## Chưa kiểm được

- **Wikipedia:** 6 mục Wikipedia tiếng Việt chưa mở.
- **ĐNTL:** 7 phát biểu chưa đối chiếu.
- **Địa lý:** định vị 越海口 và 愛子江; 35 âm đọc (chỉ có bản dịch hiện đại).
- **Lịch:** Kim Long 1636; tháng nhuận Minh sử.
- **Đột biến:** LE-08..23 chưa chạy lại độc lập.
- **Nguồn chưa mở:** Ô châu cận lục bản Hán văn, Borri, lịch Hoàng Xuân Hãn.

Báo cáo từng vai, kèm nhật ký tra cứu, ở `danh-gia/vong-07/`.
