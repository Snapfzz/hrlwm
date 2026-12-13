# Đề xuất luật tên người cho model

Các luật dưới đây rút từ `ten-nguoi.tsv`. Mỗi luật có ví dụ lấy từ nguồn, kèm vị trí. Luật nào dựa trên suy luận thì ghi rõ. Đây là đề xuất để tác giả quyết, chưa phải luật đã áp vào mô hình.

## 1. Tước theo thời

Văn không được gọi một người bằng tước mà người đó chưa nhận vào thời điểm đang kể. Tước thường đổi theo bước thăng tiến, nên phải đối chiếu năm.

- Mạc Đăng Dung chỉ là 仁國公 từ 1521 (`toan-thu/本紀卷之十五.txt:394`), và là 平章軍國重事 từ 1524 (`:470`). Trước 1521 gọi ông bằng 仁國公 là sai thời.
- Nguyễn Kim là 大將軍 rồi 尚父太師興國公 từ 1533 (`toan-thu/本紀卷之十六.txt:18`). Trịnh Kiểm là 翼郡公 từ 1545 (`:126`), 太師諒國公 từ 1551 (`:177`), và 上相太國公 khi mất 1570 (`:385`). Gọi Trịnh Kiểm bằng 太師 trước 1551 là sai thời.
- Trịnh Tùng là 左相 từ 1573 (`toan-thu/本紀卷之十七.txt:19`). Trước đó không được gọi như vậy.

## 2. Miếu hiệu, thụy hiệu và truy tôn chỉ có sau khi mất

Tên thụy, tên truy tôn và tôn hiệu chỉ được xuất hiện sau khi người đó mất hoặc được truy tặng. Trước đó, văn gọi bằng húy hoặc tước.

- Trịnh Kiểm được 追尊爲明康太王 và 謚忠勳 sau khi mất năm 1570 (`toan-thu/本紀卷之十六.txt:385`). Dùng 明康太王 trong cảnh năm 1560 là sai thời.
- Nguyễn Kim được truy tặng 昭勳輔哲靖公 (`toan-thu/本紀卷之十七.txt:380`). Dòng này không có năm trong đoạn đã đọc, nên chỉ dùng sau khi mất (1545).
- Hậu duệ gọi Nguyễn Kim là 肇祖靖皇帝 và Nguyễn Hoàng là 太祖嘉裕皇帝 (`cuong-muc/正編_卷之二十八.txt:101`). Đây là cách gọi trong sử triều sau, không phải tên người sống lúc đó.

## 3. Một tên trỏ tới hai người: phải có ngữ cảnh

Chữ Hán giống không đảm bảo là một người. Khi tên có thể trỏ tới nhiều người, văn phải nêu thêm tước, triều, hoặc việc để người đọc phân biệt.

- 黎寧 là vua Lê Trang Tông (1533–1548, `toan-thu/本紀卷之十六.txt:11`). Cũng có 黎寧 là thí sinh khoa 1478 (`toan-thu/本紀卷之十三.txt:196`), sau làm 戸部左侍郎 (`:349`; nguồn viết 郁). Chú của sử ghi người này là tổ của 黎憲. Văn chỉ viết "黎寧" trong cảnh triều chính; cảnh khoa cử phải ghi năm 1478 hoặc tên đầy đủ.
- 陳暠 là Trần Cảo, nổi dậy năm 1516 (`toan-thu/本紀卷之十五.txt:212`, `:232`). Cũng có 陳暠 xuất hiện trong bản kỷ đời Lê Thái Tổ (`toan-thu/本紀卷之十.txt:157`), chưa rõ cùng người. Hai dòng đó không gộp, cho đến khi có năm đầu mục.
- 忠厚侯 là chức, không phải tên. Năm 1532 một 中人 được phong 忠厚侯 nhưng sử không ghi tên (`toan-thu/本紀卷之十五.txt:611`). Năm 1543 và 1545 lại có 忠厚侯 xuất hiện (`toan-thu/本紀卷之十六.txt:110`, `:124`); chưa rõ có cùng người với 1532 hay không. Văn chỉ viết 忠厚侯 khi đã rõ đó là ai.
- 阮秉謙 (Nguyễn Bỉnh Khiêm đỗ 1535, `toan-thu/本紀卷之十六.txt:31`) không được nhầm với 阮秉德 (`toan-thu/本紀卷之十五.txt:168`) hay 阮秉和 (`toan-thu/本紀卷之十四.txt:246`). Ba người cùng họ và cùng chữ đầu.

## 4. Một người có nhiều tên: phải khai đủ quan hệ

Nguồn dùng nhiều tên cho cùng một người. Model phải hiểu đó là cùng người, và văn không được coi chúng là hai người.

- 黎維邦 là 英宗峻皇帝 (húy 維邦, `toan-thu/本紀卷之十六.txt:215`), tức 黎英宗 (`cuong-muc/正編_卷之二十八.txt:9`). Đừng nhầm với 黎維潭, húy của Lê Thế Tông (`toan-thu/本紀卷之十七.txt:11`).
- 陳益稷 là Trần Ích Tắc. Ông được phong 昭國王 năm 1267 (`toan-thu/本紀卷之五.txt:428`), 安南國王 năm 1286 (`kanripo/KR2i0020.txt:1079`), và truy thụy 忠懿王 khi mất năm 1329 (`:3160`). Trước đây NhanVat ghi "con trưởng" là 伯懿 (`:3140`). Chữ đúng là 懿, không phải 意.
- 玉寶 là Ngọc Bảo, con gái Nguyễn Kim, vợ Trịnh Kiểm, và là 長公主 khi xin trấn Thuận Hóa năm 1558 (`cuong-muc/正編_卷之二十八.txt:101`). Mất năm 1586 (`dnlt-tien-bien/卷2.txt:333`, chữ 丙戌).

## 5. Tên không có nguồn không được đưa vào văn như đã kiểm

Một tên `unverified` chỉ có nghĩa là nguồn đã tải chưa có. Văn có thể dùng tên Việt hiện đại vì đó là cách gọi quen thuộc, nhưng không được trích nó như chứng cứ.

- 阮汪 không có trong nguồn đã tải. Cương mục có 朗郡公汪 làm 左相 bị hại (`cuong-muc/正編_卷之二十八.txt:101`), nhưng danh tính chưa chốt.
- Tống Đức Vị (NhanVat, tongDucVi) không có chữ Hán trong nguồn. Sự kiện 1573 cũng không chép tên người bức Lê Anh Tông. Model không được đặt chữ Hán cho tên này.

## 6. Thứ bậc anh em: nguồn lệch thì không chốt

Khi nguồn lệch nhau, model không được chọn một bên và biến thành sự thật. Văn phải giữ cả hai hoặc viết "sử chép".

- Toàn thư gọi Trịnh Cối là 長子 (`toan-thu/本紀卷之十六.txt:385`). DNTL ghi Trịnh Tùng là 次子 (`dntl-tien-bien/卷01.txt:59`). Hai nguồn lệch nhau.
- Trần Ích Tắc là 上皇次子 trong Toàn thư (`toan-thu/本紀卷之五.txt:428`), nhưng 太王第五子 trong An Nam chí lược (`kanripo/KR2i0020.txt:3135`).

## 7. Chết không có nghĩa là mất tích; không có năm mất không có nghĩa là còn sống

- NhanVat ghi Trần Cảo "đi tu (削髮爲僧), biệt tích". Trong các dòng đã đọc, không có chữ 僧 hay 出家 gắn với 陳暠. Nguồn chép 陳暠 chạy về 諒源 (`toan-thu/本紀卷之十五.txt:235`), và một văn bản Kanripo (KR2b0038, dòng 537) chép ông "奔竄老撾" đã hai mươi năm. Văn không được viết "đi tu" nếu không có nguồn; nếu cần, phải ghi là truyền thuyết.
- Khoảng sống của Trần Cảo: NhanVat hienDen 1536, nhưng văn bản KR2b0038 cho biết ông vẫn còn sau hai mươi năm lưu vong, và ban-ghi tới 1539. Mâu thuẫn này cần tác giả quyết trước khi viết cảnh sau 1536.

## 8. Phân biệt cha con khi tên gần nhau

Trần Thăng (陳昇) là con của Trần Cảo (陳暠), không phải cùng một người (`kanripo/KR2k0054.txt:4050`). Hai chữ gần giống nhau, nên văn và model phải tách hai người khi viết cảnh 1516.

## 9. Khi NhanVat.lean và nguồn lệch, ghi vào `ghi` trước khi sửa

Các chỗ lệch cần tác giả quyết, không được tự sửa NhanVat.lean:

- Nguyễn Uông (NhanVat, mất 1550, "1550 là năm đặt trong truyện"): Cương mục đặt việc `朗郡公汪` bị hại trong đoạn đầu mục 1558 (`cuong-muc/正編_卷之二十八.txt:91`, `:101`).
- Lê Anh Tông (NhanVat, mất 1573): Toàn thư chép 在位十六年 từ 1556 (`toan-thu/本紀卷之十六.txt:215`), nhưng 1573 chép 洪福皇帝 播遷 (`toan-thu/本紀卷之十七.txt:15`, `:19`), không ghi năm mất.
- Trung Hậu hầu (NhanVat, 1543–1545) đồng nhất với 楊執一 (Cương mục, `cuong-muc/正編_卷之二十七.txt:205`, `:313`) là suy luận hợp lý nhưng chưa chắc. Toàn thư không đặt tên cho 忠厚侯. Nếu gộp, văn có thể gọi 楊執一 đúng cảnh, nhưng phải có căn cứ.
- Nguyễn Bỉnh Khiêm (NhanVat, mất 1585): không có năm mất trong nguồn đã tải.

## 10. Luật đo khoảng sống

Khi nguồn chép một người còn sống sau năm `hienDen`, model phải coi đó là lỗi và tác giả phải sửa khoảng, không được làm ngơ. Ví dụ: NhanVat đặt `hienDen` của Trần Cảo là 1536, trong khi nguồn ghi ông còn sống sau khoảng hai mươi năm lưu vong, và ban-ghi tới 1539 (chưa đọc được năm cụ thể).
