import Std.Data.HashSet.Basic
import Hrlwm.Citation
import DaiViet.Person
/-!
# Đại Việt 1516–1631 · Bằng chứng và mốc sử bất biến

Ba tầng, tách bạch:

* `NguonTL`: một nguồn (bộ sử, gia phả, bài tổng hợp), có phe, năm soạn, sơ cấp hay không,
  và tệp nguyên văn trong `packs/dai-viet-1516-1631/sources/` nếu có.
* `PhatBieu`: một phát biểu của một nguồn, có chỗ (quyển, năm mục), đoạn trích nguyên văn,
  khoảng năm nó nói tới. `check` đọc tệp nguyên văn: đoạn trích phải có thật và nằm dưới
  đúng đầu mục năm can chi.
* `MocSu`: điều không được đổi. Có trạng thái tri thức (xác lập, dị bản, giả thuyết,
  chưa biết), khoảng năm (độ bất định) và các ràng buộc lên người thật (`Person`).

Gói chỉ có dữ liệu và luật trên sử thật. Phép chiếu từ sự kiện truyện lên mốc và khoảng trống hư cấu
nằm ở sách (`MortalWorld.Evidence`).
-/
namespace DaiViet
open Hrlwm

inductive LoaiNguon where
  | chinhSu | giaPha | truyenMieng | nghienCuu | tongHop
  deriving Repr, DecidableEq

inductive Phe where
  | leTrinh | nguyen | mac | trungLap
  deriving Repr, DecidableEq

structure NguonTL where
  ma : String
  ten : String
  loai : LoaiNguon
  phe : Phe
  soanNam : Option Nat
  soCap : Bool
  /-- Tệp nguyên văn trong `packs/dai-viet-1516-1631/sources/`, rỗng nếu corpus chưa có. -/
  tep : String := ""
  /-- Cách đọc đầu mục năm của `tep`. -/
  kieu : KieuMuc := .khong

def nguonTL : List NguonTL := [
  ⟨"TT15", "Đại Việt sử ký toàn thư, Bản kỷ q.15 (1510–1532)", .chinhSu, .leTrinh, some 1697, true,
    "toan-thu/本紀卷之十五.txt", .tt⟩,
  ⟨"TT16", "Đại Việt sử ký toàn thư, Bản kỷ tục biên q.16 (1533–1572)", .chinhSu, .leTrinh, some 1697, true,
    "toan-thu-ban-ky-tuc-bien-16.txt", .tt⟩,
  ⟨"TT17", "Đại Việt sử ký toàn thư, Bản kỷ tục biên q.17 (1573–1599)", .chinhSu, .leTrinh, some 1697, true,
    "toan-thu-ban-ky-tuc-bien-17.txt", .tt⟩,
  ⟨"TT18", "Đại Việt sử ký toàn thư, Bản kỷ tục biên q.18 (1600–)", .chinhSu, .leTrinh, some 1697, true,
    "toan-thu-ban-ky-tuc-bien-18.txt", .tt⟩,
  ⟨"DNTL", "Đại Nam thực lục tiền biên, q.1", .chinhSu, .nguyen, some 1844, true, "dntl-tien-bien", .dntl⟩,
  ⟨"DNLT", "Đại Nam liệt truyện tiền biên, q.2–3", .chinhSu, .nguyen, none, false, "dnlt-tien-bien", .khong⟩,
  ⟨"ANCL", "An Nam chí lược (Lê Tắc, Nguyên), kanripo KR2i0020", .chinhSu, .trungLap, none, true, "kanripo/KR2i0020.txt", .khong⟩,
  ⟨"CM", "Khâm định Việt sử thông giám cương mục", .chinhSu, .nguyen, some 1884, false, "cuong-muc", .cm⟩,
  ⟨"VIWIKI", "Wikipedia tiếng Việt (tổng hợp)", .tongHop, .trungLap, some 2024, false, "", .khong⟩,
  ⟨"ENWIKI", "Wikipedia tiếng Anh (tổng hợp)", .tongHop, .trungLap, some 2024, false, "", .khong⟩
]

def traNguon (m : String) : Option NguonTL := nguonTL.find? (·.ma == m)

def phatBieu : List PhatBieu := [
  ⟨"pb.tranCao.tt", "TT15", "TT15, năm Bính Tý", "水棠養眞庄純美殿監陳暠作亂",
    "Trần Cảo (陳暠) làm loạn ở Thủy Đường, năm 1516 (mục 丙子)", 1516, 1516⟩,
  ⟨"pb.tranCao.wiki", "VIWIKI", "vi.wikipedia: Trần Cảo (tướng khởi nghĩa)", "",
    "Trần Cảo dấy binh ở chùa Quỳnh Lâm, xưng dòng Trần Thái Tông; Wikipedia ghi 1515 hoặc 1516, TT15 chép 1516 (xem pb.tranCao.tt)", 1515, 1516⟩,
  ⟨"pb.tranCung.tt", "TT15", "TT15, năm Tân Tỵ", "往京北諒源地方捜捕陳昇",
    "Tháng 8, vua sai truy bắt 陳昇 (con Trần Cảo) ở Lương Nguyên; sử không chép việc giết", 1521, 1521⟩,
  ⟨"pb.tranCung.wiki", "ENWIKI", "en.wikipedia: Lê–Mạc War", "",
    "Mạc Đăng Dung đánh tan, bắt và giết con Trần Cảo", 1521, 1521⟩,
  ⟨"pb.macLen.wiki", "VIWIKI", "vi.wikipedia: Nhà Mạc", "",
    "Tháng 6 Đinh Hợi, Mạc Đăng Dung lên ngôi, niên hiệu Minh Đức", 1527, 1527⟩,
  ⟨"pb.macLen.tt", "TT15", "TT15, năm Đinh Hợi, tháng 6", "六月，莫登庸自古齋入京，逼帝禪位",
    "Tháng 6, Mạc Đăng Dung từ Cổ Trai vào kinh, ép vua nhường ngôi (sử ghi niên hiệu Minh Đức từ sau tháng 6)", 1527, 1527⟩,
  ⟨"pb.macDangDungMat", "TT16", "TT16, năm Tân Sửu", "八月二十二日，莫登庸卒。",
    "Ngày 22 tháng 8, Mạc Đăng Dung mất", 1541, 1541⟩,
  ⟨"pb.nbkAm.wiki", "VIWIKI", "vi.wikipedia: Nguyễn Bỉnh Khiêm", "",
    "Dâng sớ xin chém 18 lộng thần không được, xin về, dựng am Bạch Vân", 1542, 1542⟩,
  ⟨"pb.tayDoHang", "TT16", "TT16, năm Quý Mão", "莫將忠厚侯缺名率子弟詣軍前",
    "Trung Hậu hầu (khuyết tên) dẫn con em tới trước quân. Việc đầu hàng được ghi rõ ở Cương mục", 1543, 1543⟩,
  ⟨"pb.duaDoc", "TT16", "TT16, Ất Tỵ, tháng 5 ngày 20 https://zh.wikisource.org/wiki/大越史記全書/本紀卷之十六", "莫降將忠厚侯陰懐貳心，邀請太宰阮淦赴本營，陰置毒于瓜中",
    "Toàn thư quy hành vi hạ độc cho Trung Hậu hầu, không nêu tên riêng ở đây", 1545, 1545⟩,
  ⟨"pb.tayDo.cm", "CM", "Chính biên XXVII, Quý Mão, bản dịch PDF tr. 638 https://cvdvn.net/wp-content/uploads/2018/03/khc3a2mc491e1bb8bnhvie1bb87tse1bbadthc3b4nggic3a1mcc6b0c6a1ngme1bba5c.pdf#page=638",
    "莫總鎭宦者忠厚侯楊執一率其子弟詣軍前拜見", "Cương mục gắn tước Trung Hậu hầu với Dương Chấp Nhất", 1543, 1543⟩,
  ⟨"pb.kim.cm", "CM", "Chính biên XXVII, Ất Tị tháng 5, bản dịch PDF tr. 638 https://cvdvn.net/wp-content/uploads/2018/03/khc3a2mc491e1bb8bnhvie1bb87tse1bbadthc3b4nggic3a1mcc6b0c6a1ngme1bba5c.pdf#page=638",
    "莫降將楊執一奉邀我肇祖靖皇帝幸其營。因暑熱，以生瓜進。遇毒", "Cương mục gọi người mời Nguyễn Kim đến doanh ở Yên Mô là Dương Chấp Nhất", 1545, 1545⟩,
  ⟨"pb.kim.dntl", "DNTL", "Tiền biên I, phần Triệu Tổ, Ất Tỵ tháng 5 ngày Tân Tỵ https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01",
    "莫降將名忠〈缺姓〉進毒，肇祖崩", "Thực lục ghi hàng tướng tên Trung, khuyết họ. Chưa đồng nhất tên riêng với tước hiệu trong TT16", 1545, 1545⟩,
  ⟨"pb.nguyenKimMat", "TT16", "TT16, năm Ất Tỵ", "淦信食之中毒，及回，心悶而薨",
    "Nguyễn Kim về tới nơi thì tức ngực mà mất", 1545, 1545⟩,
  ⟨"pb.trungHauTron", "TT16", "TT16, năm Ất Tỵ", "忠厚侯是夜遁去，復歸于莫",
    "Đêm ấy Trung Hậu hầu trốn về với Mạc", 1545, 1545⟩,
  ⟨"pb.vanLai", "TT16", "TT16, năm Bính Ngọ", "帝立行殿于萬賴册",
    "Vua dựng hành điện ở sách Vạn Lại", 1546, 1546⟩,
  ⟨"pb.trangTongMat", "TT16", "TT16, năm Mậu Thân", "春，正月二十九日，帝崩，太子暄立",
    "Ngày 29 tháng Giêng, vua (Trang Tông) mất, thái tử Huyên lên ngôi", 1548, 1548⟩,
  -- Khoảng năm dưới đây là khung truyện, không phải niên đại do hai bộ sử xác nhận.
  -- Không lấy việc chưa tìm thấy ghi chép trong TT16 làm một lời chứng khác.
  -- Lời hồi cố nằm trong mục Ất Tỵ (1545), không phải năm Uông mất: năm chép là 1545.
  ⟨"pb.tranIchTacMat", "ANCL", "An Nam chí lược, kanripo/KR2i0020.txt:3159 (sau 天曆戊辰, dòng 3158)", "明年四月薨壽七十六葬於漢陽賀家山",
    "Trần Ích Tắc mất tháng 4 năm sau (1329), thọ 76 tuổi, táng ở Hán Dương", 1329, 1329⟩,
  ⟨"pb.uongMat.dntl", "DNTL", "Tiền biên I, mục Ất Tỵ (1545), lời hồi cố https://zh.wikisource.org/zh-hant/大南寔錄前編/卷一",
    "左相浪郡公汪為檢所害", "Thực lục quy trách nhiệm cho Kiểm, không nêu người trực tiếp ra tay; hồi cố dưới mục 1545, không xác định năm Uông mất", 1545, 1545⟩,
  ⟨"pb.uongMat.dnlt", "DNLT", "Tiền biên II, hoàng trưởng tử Uông https://zh.wikisource.org/wiki/大南列傳前編/卷二",
    "尋爲鄭檢所害，薨。〈年缺。〉", "Liệt truyện ghi Uông bị Kiểm hại, khuyết năm mất", 1549, 1556⟩,
  ⟨"pb.thanPhu1555", "TT16", "TT16, năm Ất Mão", "進至神符海口駐營",
    "Quân Mạc tiến tới cửa biển Thần Phù đóng doanh", 1555, 1555⟩,
  ⟨"pb.anhTongLen", "TT16", "TT16, năm Bính Thìn", "黎維邦於東山布衛郷，迎立之",
    "Tìm được Lê Duy Bang ở làng Bố Vệ, Đông Sơn, rước về lập làm vua", 1556, 1556⟩,
  ⟨"pb.hoangVaoNam.tt", "TT16", "TT16, Mậu Ngọ tháng 11 (Toàn thư viết tên là 阮演)", "次子端郡公阮演，使將兵鎭守順化處",
    "Con thứ (Nguyễn Kim) là Đoan quận công được sai đem quân trấn thủ Thuận Hóa", 1558, 1558⟩,
  ⟨"pb.hoangVaoNam.dntl", "DNTL", "ĐNTL tiền biên q.1 (chưa có trong corpus)", "",
    "Nguyễn Hoàng nhờ chị là Ngọc Bảo xin Trịnh Kiểm cho vào Thuận Hóa", 1558, 1558⟩,
  ⟨"pb.ngocBaoMat.dnlt", "DNLT", "Tiền biên II, hoàng nữ Ngọc Bảo, năm Bính Tuất https://zh.wikisource.org/wiki/大南列傳前編/卷二",
    "丙戌秋，鄭宮災，薨", "Liệt truyện chép Ngọc Bảo mất mùa thu năm Bính Tuất (1586), khi cung Trịnh cháy", 1586, 1586⟩,
  -- Với lời tổng kết, năm là mục chép, không phải năm từng chuyến buôn.
  ⟨"dl.aiTu", "DNTL", "Tiền biên I, Mậu Ngọ tháng 10", "上初鎮順化，時年三十四，宋山鄉曲及清華義勇皆樂從之。建營於愛子〈社名，屬武昌縣，即今登昌〉",
    "Dựng dinh tại xã Ái Tử thuộc huyện Vũ Xương", 1558, 1558⟩,
  ⟨"dl.traBat", "DNTL", "Tiền biên I, Canh Ngọ tháng giêng", "上自西都移營於茶鉢",
    "Dời dinh tới Trà Bát", 1570, 1570⟩,
  ⟨"hc.tq", "DNTL", "Tiền biên I, Canh Ngọ tháng giêng, chú hai xứ https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01",
    "黎順化二府九縣三州，先平〈古新平〉府領縣三：康祿、麗水、明靈，州一：布政；肇豐府領縣六：武昌、海陵、廣田〈古丹田〉、香茶〈古金茶〉、富榮〈古思榮〉、奠磐，州二：順平、沙盆。廣南三府九縣，升華府領縣三：黎江、河東、熙江；思義府領縣三：平山、慕華、義江；懷仁府領縣三：蓬山、符籬、綏遠。", "Danh mục phủ huyện châu trong chú thích hồi cố, không xác lập năm đổi tên", 1570, 1570⟩,
  ⟨"hc.db", "DNTL", "Tiền biên I, Giáp Thìn, đoạn Điện Bàn https://zh.wikisource.org/wiki/大南寔錄/大南寔錄前編/卷01",
    "以肇豐府奠磐縣置為奠磐府，管五縣〈新福、安農、和榮、延慶、富洲〉，隸廣南處",
    "Đặt phủ Điện Bàn thuộc Quảng Nam, quản năm huyện", 1604, 1604⟩,
  ⟨"dl.haiXu", "DNTL", "Tiền biên I, Canh Ngọ tháng giêng", "兼領順化廣南二處",
    "Kiêm quản Thuận Hóa và Quảng Nam", 1570, 1570⟩,
  ⟨"dl.song", "DNTL", "Tiền biên I, Nhâm Thân tháng 7", "上親率師禦之，次于愛子江",
    "Dừng tại sông Ái Tử", 1572, 1572⟩,
  ⟨"dl.buon.tt", "TT16", "TT16, Nhâm Thân, lời tổng kết về hai trấn", "外國商舶皆來販賣",
    "Thuyền buôn nước ngoài đến giao dịch, không nêu cảng", 1572, 1572⟩,
  ⟨"dl.buon.dntl", "DNTL", "Tiền biên I, Nhâm Thân tháng 11, lời tổng kết", "諸國商舶湊集",
    "Thuyền buôn các nước tụ hội, không ghi từng chuyến", 1572, 1572⟩,
  ⟨"dl.cua", "DNTL", "Tiền biên I, Ất Dậu", "泊越海口劫掠沿海",
    "Thuyền cướp neo ở cửa Việt, không phải chứng cứ về cảng buôn", 1585, 1585⟩,
  ⟨"pb.kiemMat", "TT16", "TT16, năm Canh Ngọ", "二月十八日，上相太國公鄭檢病篤",
    "Ngày 18 tháng 2, Thượng tướng Thái quốc công Trịnh Kiểm bệnh nặng (mất ngày ấy)", 1570, 1570⟩,
  ⟨"pb.coiHang", "TT16", "TT16, năm Canh Ngọ", "業已投降於莫",
    "Trịnh Cối cùng mẹ và gia quyến đã hàng Mạc", 1570, 1570⟩,
  ⟨"pb.anhTongMia", "TT17", "TT17, năm Quý Dậu", "帝避于蔗田，有僚等跪拜于田",
    "Vua trốn trong ruộng mía", 1573, 1573⟩,
  ⟨"pb.anhTongMat", "TT17", "TT17, năm Quý Dậu", "時左相鄭松使宋德位陰逼，陽言自縊",
    "Tả tướng Trịnh Tùng sai Tống Đức Vị ngầm bức, phao là vua tự thắt cổ", 1573, 1573⟩,
  ⟨"pb.kinhDienMat", "TT17", "TT17, năm Canh Thìn", "十月，莫敬典卒",
    "Tháng 10, Mạc Kính Điển mất", 1580, 1580⟩,
  ⟨"pb.coiMat", "TT17", "TT17, năm Giáp Thân", "九月四日，鄭檜卒于莫",
    "Trịnh Cối mất ở đất Mạc", 1584, 1584⟩,
  ⟨"pb.nbkMat.wiki", "VIWIKI", "vi.wikipedia: Nguyễn Bỉnh Khiêm", "",
    "Mất ngày 28/11 Ất Dậu (17/1/1586 dương lịch), thọ 95", 1585, 1585⟩,
  ⟨"pb.thangLong1592", "TT17", "TT17, năm Nhâm Thìn", "遂棄昇龍城，渡珥河至菩提",
    "Mạc bỏ thành Thăng Long, qua sông Nhị sang Bồ Đề", 1592, 1592⟩,
  ⟨"pb.mauHopChem", "TT17", "TT17, năm Nhâm Thìn", "生梟三日，斬于菩提",
    "Bêu sống ba ngày, chém ở Bồ Đề", 1592, 1592⟩,
  ⟨"pb.hoangRaBac", "TT17", "TT17, năm Quý Tỵ", "五月，太傅端郡公阮潢自順化親率將士象馬船",
    "Tháng 5, Thái phó Đoan quận công Nguyễn Hoàng tự đem tướng sĩ, voi ngựa, thuyền từ Thuận Hóa ra", 1593, 1593⟩,
  ⟨"pb.binhAnVuong", "TT17", "TT17, năm Kỷ Hợi", "爲都元帥總國政尙父平安王",
    "Trịnh Tùng được phong Đô nguyên súy tổng quốc chính thượng phụ Bình An vương", 1599, 1599⟩,
  ⟨"pb.theTongMat", "TT17", "TT17, năm Kỷ Hợi (dòng 638, 675)", "二十四日，丑時，帝崩",
    "Lê Thế Tông (維潭) mất", 1599, 1599⟩,
  ⟨"pb.kinhTongMat", "TT18", "TT18, năm Kỷ Mùi (dòng 231, 241)", "遂逼絞帝，崩後追尊爲惠皇帝，廟號敬宗",
    "Lê Kính Tông (維新) bị ép thắt cổ chết", 1619, 1619⟩,
  ⟨"pb.thuDoMat", "CM", "Chính biên q.7, Giáp Tý (cuong-muc/正編_卷之七.txt:69)", "春正月，陳守度卒",
    "Trần Thủ Độ mất", 1264, 1264⟩,
  ⟨"pb.phanNgan.tt", "TT18", "TT18, năm Canh Tý", "太尉端國公阮潢陰使薊郡公潘彥",
    "Thái úy Đoan quốc công Nguyễn Hoàng ngầm sai Kế quận công Phan Ngạn (làm phản)", 1600, 1600⟩,
  ⟨"pb.phanNgan.dntl", "DNTL", "Tiền biên I, Canh Tý tháng 5", "由海道駛回順化",
    "Thực lục chép Phan Ngạn và hai tướng khác phản ở cửa biển Đại An; Nguyễn Hoàng đem quân đi đánh (進討), rồi cho thuyền quân theo đường biển trở về Thuận Hóa. Sử không ghi kết quả trận đánh", 1600, 1600⟩,
  ⟨"pb.phanNganMat", "TT18", "TT18, năm Canh Tý", "文奎妻兵射殺彥于江中",
    "Quân của vợ (Bùi) Văn Khuê bắn chết Phan Ngạn giữa sông", 1600, 1600⟩,
  ⟨"pb.hoangMat.tt", "TT18", "TT18, năm Quý Sửu", "太尉端國公阮潢卒",
    "Thái úy Đoan quốc công Nguyễn Hoàng mất", 1613, 1613⟩,
  ⟨"pb.tungMat", "TT18", "TT18, năm Quý Hợi", "護王至靑威縣靑春館，王薨",
    "Hộ tống vương tới quán Thanh Xuân, huyện Thanh Oai, vương (Trịnh Tùng) mất", 1623, 1623⟩,
  ⟨"pb.trucLuy.dntl", "DNTL", "Tiền biên q.2, Canh Ngọ (năm 17, Hi Tông)", "庚午十七年春三月，築長育壘",
    "Đắp lũy Trường Dục (1630) theo kế Đào Duy Từ", 1630, 1630⟩,
  ⟨"pb.nhatLe.dntl", "DNTL", "Tiền biên q.2, Tân Mùi (năm 18, Hi Tông)", "秋八月，日麗壘成",
    "Đắp lũy Nhật Lệ (1631) theo kế Đào Duy Từ", 1631, 1631⟩,
  ⟨"pb.duyTuMat.wiki", "VIWIKI", "vi.wikipedia: Đào Duy Từ", "",
    "Đào Duy Từ mất năm 1634", 1634, 1634⟩,
  ⟨"pb.duyTuMat.dntl", "DNTL", "Tiền biên q.2, Giáp Tuất (năm 21, Hi Tông)", "內贊陶維慈病篤",
    "Thực lục gọi Đào Duy Từ là 陶維慈; tháng 10 năm Giáp Tuất ông bệnh nặng, sau mất (thọ 63)", 1634, 1634⟩,
  ⟨"pb.mauHopBat.tt", "TT17", "TT17, năm Nhâm Thìn", "武郡公令人以象載之及二妓女",
    "Vũ quận công (không rõ tên) cho chở Mạc Mậu Hợp bằng voi và hai kỹ nữ về kinh dâng phủ", 1592, 1592⟩
]

def traPB (m : String) : Option PhatBieu := phatBieu.find? (·.ma == m)

/-- Các phát biểu phải đối chiếu (có tệp nguyên văn), kèm tệp và cách đọc đầu mục. -/
def canDoiChieu : List (PhatBieu × String × KieuMuc) :=
  phatBieu.filterMap fun p => (traNguon p.nguon).bind fun n =>
    if n.tep == "" then none else some (p, n.tep, n.kieu)


/-- Trạng thái tri thức của một mốc (tách sự kiện xác lập, dị bản, giả thuyết, chưa biết). -/
inductive Tri where
  | xacLap | diBan | giaThuyet | chuaBiet
  deriving Repr, DecidableEq

/-- Ràng buộc một mốc đặt lên người thật. -/
inductive RangBuoc where
  /-- Người này mất trong khoảng năm của mốc (năm mất trong bảng người phải nằm trong đó). -/
  | mat (ai : Person)
  /-- Người này còn sống suốt khoảng năm của mốc. -/
  | song (ai : Person)
  /-- Người làm việc ấy trong sử: sự kiện truyện chiếu lên mốc phải có người này. -/
  | tacNhan (ai : Person)
  /-- Chỉ dùng khi phép chiếu theo nguồn đã chọn ghi một người trực tiếp gây ra cái chết. -/
  | trucTiepDuyNhat (ai : Person) (maPB : String)
  deriving Repr

structure MocSu where
  ma : String
  tu : Nat
  den : Nat
  noiDung : String
  tri : Tri
  phatBieu : List String
  rang : List RangBuoc := []

open Person RangBuoc in
def mocSu : List MocSu := [
  ⟨"tranCaoDayBinh", 1516, 1516, "Trần Cảo dấy binh", .xacLap, ["pb.tranCao.tt", "pb.tranCao.wiki"], [tacNhan tranCao]⟩,
  -- TT15 chỉ chép việc truy bắt con Trần Cảo, không chép việc giết: giữ làm giả thuyết.
  ⟨"macChemTranCung", 1521, 1521, "Mạc Đăng Dung giết con Trần Cảo", .giaThuyet, ["pb.tranCung.wiki", "pb.tranCung.tt"],
    [song macDangDung, tacNhan macDangDung]⟩,
  ⟨"macLenNgoi", 1527, 1527, "Mạc Đăng Dung lên ngôi", .xacLap, ["pb.macLen.wiki", "pb.macLen.tt"],
    [song macDangDung, tacNhan macDangDung]⟩,
  ⟨"macDangDungMat", 1541, 1541, "Mạc Đăng Dung mất", .xacLap, ["pb.macDangDungMat"], [mat macDangDung]⟩,
  -- Chưa tìm thấy nguyên văn về năm 1542 trong corpus: giữ làm giả thuyết (chỉ có Wikipedia).
  ⟨"nbkVeAm", 1542, 1542, "Nguyễn Bỉnh Khiêm về am Bạch Vân", .giaThuyet, ["pb.nbkAm.wiki"], [song nguyenBinhKhiem]⟩,
  ⟨"tayDoHang", 1543, 1543, "Trung Hậu hầu dẫn con em ra hàng ở Tây Đô", .xacLap, ["pb.tayDoHang", "pb.tayDo.cm"],
    [tacNhan trungHauHau]⟩,
  ⟨"nguyenKimMat", 1545, 1545, "Nguyễn Kim ăn dưa độc ở doanh Trung Hậu hầu, về thì mất", .xacLap,
    ["pb.duaDoc", "pb.nguyenKimMat", "pb.kim.dntl", "pb.kim.cm"],
    [mat nguyenKim, tacNhan nguyenKim, tacNhan trungHauHau, trucTiepDuyNhat trungHauHau "pb.duaDoc"]⟩,
  ⟨"trungHauTron", 1545, 1545, "Đêm ấy Trung Hậu hầu trốn về Mạc", .xacLap, ["pb.trungHauTron"],
    [song trungHauHau]⟩,
  ⟨"vanLai", 1546, 1546, "Dựng hành điện Vạn Lại", .xacLap, ["pb.vanLai"], []⟩,
  ⟨"trangTongMat", 1548, 1548, "Lê Trang Tông mất", .xacLap, ["pb.trangTongMat"], [mat leTrangTong]⟩,
  ⟨"nguyenUongMat", 1549, 1556, "Năm mất của Nguyễn Uông trong truyện, sử khuyết năm", .giaThuyet, ["pb.uongMat.dntl", "pb.uongMat.dnlt"],
    [mat nguyenUong]⟩,
  ⟨"thanPhu1555", 1555, 1555, "Mạc Kính Điển vào cửa Thần Phù, thua ở sông Đại Lại", .xacLap,
    ["pb.thanPhu1555"], [song macKinhDien, song trinhKiem]⟩,
  ⟨"anhTongLen", 1556, 1556, "Trịnh Kiểm đón Lê Duy Bang ở Bố Vệ lập làm vua", .xacLap, ["pb.anhTongLen"],
    [song leAnhTong, song trinhKiem, tacNhan trinhKiem, tacNhan leAnhTong]⟩,
  ⟨"hoangVaoNam", 1558, 1558, "Nguyễn Hoàng vào trấn Thuận Hóa", .xacLap,
    ["pb.hoangVaoNam.tt", "pb.hoangVaoNam.dntl", "dl.aiTu"], [song nguyenHoang, song ngocBao, tacNhan nguyenHoang]⟩,
  ⟨"kiemMat", 1570, 1570, "Trịnh Kiểm mất", .xacLap, ["pb.kiemMat"], [mat trinhKiem]⟩,
  ⟨"coiHangMac", 1570, 1570, "Trịnh Cối hàng Mạc", .xacLap, ["pb.coiHang"],
    [song trinhCoi, song trinhTung, tacNhan trinhCoi]⟩,
  ⟨"anhTongMat", 1573, 1573, "Lê Anh Tông trốn trong ruộng mía, bị bức chết ở Lôi Dương", .xacLap,
    ["pb.anhTongMia", "pb.anhTongMat"],
    [mat leAnhTong, song trinhTung, song tongDucVi, tacNhan leAnhTong]⟩,
  ⟨"kinhDienMat", 1580, 1580, "Mạc Kính Điển mất", .xacLap, ["pb.kinhDienMat"], [mat macKinhDien]⟩,
  ⟨"coiMat", 1584, 1584, "Trịnh Cối mất ở đất Mạc", .xacLap, ["pb.coiMat"], [mat trinhCoi]⟩,
  -- Chưa tìm thấy nguyên văn về năm 1585 trong corpus (TT17 không chép): giữ làm giả thuyết.
  ⟨"nbkMat", 1585, 1585, "Nguyễn Bỉnh Khiêm mất", .giaThuyet, ["pb.nbkMat.wiki"], [mat nguyenBinhKhiem]⟩,
  ⟨"layThangLong", 1592, 1592, "Lê–Trịnh lấy lại Thăng Long, Mạc qua sông sang Bồ Đề", .xacLap,
    ["pb.thangLong1592"], [song trinhTung, tacNhan trinhTung]⟩,
  ⟨"mauHopMat", 1592, 1592, "Mạc Mậu Hợp bị bắt, chém ở Bồ Đề", .xacLap, ["pb.mauHopChem", "pb.mauHopBat.tt"], [mat macMauHop]⟩,
  ⟨"hoangRaBac", 1593, 1593, "Nguyễn Hoàng ra Bắc", .xacLap, ["pb.hoangRaBac"],
    [song nguyenHoang, tacNhan nguyenHoang]⟩,
  ⟨"binhAnVuong", 1599, 1599, "Trịnh Tùng lên Bình An vương", .xacLap, ["pb.binhAnVuong"],
    [song trinhTung, tacNhan trinhTung]⟩,
  ⟨"theTongMat", 1599, 1599, "Lê Thế Tông mất", .xacLap, ["pb.theTongMat"], [mat leTheTong]⟩,
  ⟨"kinhTongMat", 1619, 1619, "Lê Kính Tông (Duy Tân) mất", .xacLap, ["pb.kinhTongMat"], [mat leDuyTan]⟩,
  ⟨"thuDoMat", 1264, 1264, "Trần Thủ Độ mất", .xacLap, ["pb.thuDoMat"], [mat tranThuDo]⟩,
  ⟨"phanNganDayBinh", 1600, 1600, "Phan Ngạn, Ngô Đình Nga, Bùi Văn Khuê nổi dậy ở Đại An", .diBan,
    ["pb.phanNgan.tt", "pb.phanNgan.dntl"], [song phanNgan, song nguyenHoang, tacNhan phanNgan]⟩,
  ⟨"hoangVeNam1600", 1600, 1600, "Nguyễn Hoàng theo đường biển về Thuận Hóa", .xacLap,
    ["pb.phanNgan.tt", "pb.phanNgan.dntl"], [song nguyenHoang, tacNhan nguyenHoang]⟩,
  ⟨"phanNganMat", 1600, 1600, "Phan Ngạn bị quân của vợ Bùi Văn Khuê bắn chết giữa sông", .xacLap,
    ["pb.phanNganMat"], [mat phanNgan]⟩,
  ⟨"hoangMat", 1613, 1613, "Nguyễn Hoàng mất", .xacLap, ["pb.hoangMat.tt"], [mat nguyenHoang]⟩,
  ⟨"tungMat", 1623, 1623, "Trịnh Tùng mất", .xacLap, ["pb.tungMat"], [mat trinhTung]⟩,
  ⟨"luyThay", 1630, 1631, "Đắp lũy Trường Dục và lũy Nhật Lệ", .xacLap, ["pb.trucLuy.dntl", "pb.nhatLe.dntl"],
    [song daoDuyTu, tacNhan daoDuyTu]⟩,
  ⟨"duyTuMat", 1634, 1634, "Đào Duy Từ mất", .xacLap, ["pb.duyTuMat.wiki", "pb.duyTuMat.dntl"], [mat daoDuyTu]⟩,
  ⟨"ngocBaoMat", 1586, 1586, "Ngọc Bảo mất, cung Trịnh cháy", .xacLap, ["pb.ngocBaoMat.dnlt"], [mat ngocBao]⟩,
  ⟨"tranIchTacMat", 1329, 1329, "Trần Ích Tắc mất ở Hán Dương", .xacLap, ["pb.tranIchTacMat"], [mat tranIchTac]⟩
]


/-! ## Luật -/

def nhungB (b : Bool) (l : Loi) : List Loi := if b then [] else [l]

/-- B0. Từ chối mã rỗng, có khoảng trắng ở hai đầu hoặc trùng trong cùng bảng. -/
def luatMa (bang : String) (ds : List String) : List Loi := Id.run do
  let mut daGap : Std.HashSet String := {}
  let mut loi : List Loi := []
  for ma in ds do
    if ma.isEmpty || ma.trimAscii.toString != ma then
      loi := ⟨s!"maSai:{bang}:{ma}", s!"Mã không hợp lệ trong {bang}"⟩ :: loi
    else if daGap.contains ma then
      loi := ⟨s!"maTrung:{bang}:{ma}", s!"Trùng mã {ma} trong {bang}"⟩ :: loi
    else
      daGap := daGap.insert ma
  return loi.reverse

def luatDinhDanh (ns : List NguonTL) (ps : List PhatBieu) (ms : List MocSu) : List Loi :=
  luatMa "nguon" (ns.map (·.ma)) ++ luatMa "pb" (ps.map (·.ma)) ++
  luatMa "moc" (ms.map (·.ma)) ++ ms.flatMap fun m => luatMa ("dan:" ++ m.ma) m.phatBieu

/-- B1. Phát biểu: nguồn có thật; khoảng năm đúng chiều; nguồn có corpus thì phải có đoạn trích. -/
def luatPhatBieu (pbs : List PhatBieu) : List Loi :=
  pbs.flatMap fun p =>
    match traNguon p.nguon with
    | none => [⟨s!"pbNguon:{p.ma}", s!"phát biểu {p.ma} dẫn nguồn {p.nguon} không có trong nguonTL"⟩]
    | some n =>
      nhungB (p.tu ≤ p.den) ⟨s!"pbNam:{p.ma}", s!"phát biểu {p.ma}: năm đầu sau năm cuối"⟩ ++
      nhungB (!p.cho.trimAscii.isEmpty && !p.noiDung.trimAscii.isEmpty) ⟨s!"pbRong:{p.ma}", s!"phát biểu {p.ma} thiếu chỗ hoặc nội dung"⟩ ++
      nhungB (n.tep == "" || !p.trich.trimAscii.isEmpty || (p.cho.splitOn "chưa có trong corpus").length > 1)
        ⟨s!"thieuTrich:{p.ma}", s!"phát biểu {p.ma} dẫn {n.ma} (có nguyên văn) mà không trích, và chỗ không ghi 「chưa có trong corpus」"⟩

/-- Các cặp can chi viết trong chữ ghi chỗ, kèm hai chữ đứng ngay trước. "Tị" đọc như "Tỵ". -/
def canChiTrongCho (cho : String) : List (List String × String) :=
  let tu := (cho.split fun c => c == ' ' || c == ',' || c == '(' || c == ')' || c == ':' || c == ';' || c == '.')
    |>.toList.map (·.toString) |>.filter (· ≠ "") |>.map fun w => if w == "Tị" then "Tỵ" else w
  ((List.range tu.length).filterMap fun i =>
    let a := tu.getD i ""
    let b := tu.getD (i + 1) ""
    if can.contains a && chi.contains b then
      some ((if i < 2 then [] else [tu.getD (i - 2) ""]) ++ (if i < 1 then [] else [tu.getD (i - 1) ""]), a ++ " " ++ b)
    else none)

/-- B1b. Chữ ghi chỗ nói "năm X" thì X phải là can chi của một năm trong khoảng phát biểu nói tới.
"trước mục X" / "sau mục X" là mốc giới hạn, "ngày X" / "tháng X" là can chi của ngày, tháng:
không phải năm của phát biểu, nên bỏ qua. -/
def luatChoCanChi (pbs : List PhatBieu) : List Loi :=
  pbs.flatMap fun p =>
    ((canChiTrongCho p.cho).filter fun (truoc, _) =>
        !truoc.any (["trước", "sau"].contains ·) && !(truoc.getLast?.any (["ngày", "tháng", "giờ"].contains ·))).flatMap fun (_, ten) =>
      nhungB ((List.range (p.den + 1 - p.tu)).any fun i => canChi (p.tu + i) == ten)
        ⟨s!"pbCanChi:{p.ma}:{ten}", s!"phát biểu {p.ma} ghi năm {ten} mà khai năm {p.tu}–{p.den} ({canChi p.tu})"⟩

example : canChiTrongCho "TT17, năm Quý Dậu" = [(["TT17", "năm"], "Quý Dậu")] := by native_decide
example : canChiTrongCho "Chính biên XXVII, Ất Tị tháng 5" = [(["biên", "XXVII"], "Ất Tỵ")] := by native_decide
example : (luatChoCanChi [⟨"x", "DNTL", "Ất Tỵ tháng 5 ngày Tân Tỵ", "", "n", 1545, 1545⟩]).isEmpty = true := by native_decide
example : (luatChoCanChi [⟨"x", "DNTL", "trước mục Mậu Ngọ", "", "n", 1549, 1556⟩]).isEmpty = true := by native_decide
example : (luatChoCanChi [⟨"x", "TT17", "TT17, năm Quý Dậu", "", "n", 1574, 1574⟩]).isEmpty = false := by native_decide
example : (luatChoCanChi [⟨"x", "TT17", "TT17, năm Quý Dậu", "", "n", 1573, 1573⟩]).isEmpty = true := by native_decide

/-- B2. Mốc: phát biểu tồn tại và khớp năm; xác lập cần ít nhất một phát biểu,
dị bản cần ít nhất hai nguồn khác nhau giữ song song. -/
def luatMoc (pbs : List PhatBieu) (ms : List MocSu) : List Loi :=
  ms.flatMap fun m =>
    let ps := m.phatBieu.filterMap fun k => pbs.find? (·.ma == k)
    nhungB (m.tu ≤ m.den) ⟨s!"mocNam:{m.ma}", s!"mốc {m.ma}: năm đầu sau năm cuối"⟩ ++
    nhungB (ps.length == m.phatBieu.length)
      ⟨s!"mocPB:{m.ma}", s!"mốc {m.ma} dẫn phát biểu không tồn tại"⟩ ++
    -- Giả thuyết (khung truyện) nhận phát biểu được ghi chép không muộn hơn năm cuối của mốc,
    -- kể cả lời hồi cố ghi trước mốc; xác lập thì phát biểu phải chồng lên mốc.
    (ps.flatMap fun p => nhungB (p.tu ≤ m.den && (m.tu ≤ p.den || (m.tri == .giaThuyet && p.den ≤ m.den)))
      ⟨s!"mocLech:{m.ma}:{p.ma}", s!"mốc {m.ma} ({m.tu}–{m.den}) lệch phát biểu {p.ma} ({p.tu}–{p.den})"⟩) ++
    (if m.ma != "nguyenKimMat" then [] else
      nhungB ((m.rang.filterMap fun
        | .trucTiepDuyNhat p k => some (p, k)
        | _ => none) == [(.trungHauHau, "pb.duaDoc")] &&
        ps.any (fun p => p.ma == "pb.duaDoc" && p.nguon == "TT16" &&
          p.trich.contains "忠厚侯" && p.trich.contains "陰置毒于瓜中") &&
        ps.any (fun p => p.ma == "pb.kim.dntl" && p.nguon == "DNTL" && p.trich.contains "名忠〈缺姓〉") &&
        ps.any (fun p => p.ma == "pb.kim.cm" && p.nguon == "CM" && p.trich.contains "楊執一"))
        ⟨"kim:nguonVai", "Giữ riêng ba lời chép và vai trò theo TT16"⟩) ++
    -- Uông: lời hồi cố DNTL (ghi trước khung, 1545) và lời DNLT khuyết năm trùng đúng khung 1549–1556.
    (if m.ma != "nguyenUongMat" then [] else
      nhungB (m.tri == .giaThuyet && m.tu < m.den &&
        ps.length == 2 &&
        ps.any (fun p => p.ma == "pb.uongMat.dntl" && p.nguon == "DNTL" && p.trich.contains "為檢所害" &&
          p.tu ≤ m.den && p.den ≤ m.den) &&
        ps.any (fun p => p.ma == "pb.uongMat.dnlt" && p.nguon == "DNLT" && p.trich.contains "爲鄭檢所害" &&
          p.trich.contains "年缺" && p.tu == m.tu && p.den == m.den))
        ⟨"uong:khuyetNam", "Giữ hai lời chép nhà Nguyễn, không xác lập năm mất của Uông"⟩) ++
    (match m.tri with
     | .xacLap => nhungB (!ps.isEmpty)
         ⟨s!"mocTrong:{m.ma}", s!"mốc {m.ma} không có phát biểu nào"⟩ ++
       -- B2b: xác lập phải có ít nhất một phát biểu từ nguồn sơ cấp (có tệp nguyên văn).
       nhungB (ps.any fun p => (traNguon p.nguon).any (·.tep != ""))
         ⟨s!"xacLapThieuSoCap:{m.ma}", s!"mốc {m.ma} xác lập mà không có phát biểu nào từ nguồn sơ cấp (có tệp nguyên văn)"⟩
     | .giaThuyet => nhungB (!ps.isEmpty)
         ⟨s!"mocTrong:{m.ma}", s!"mốc {m.ma} không có phát biểu nào"⟩
     | .diBan => nhungB ((ps.map (·.nguon)).eraseDups.length ≥ 2)
         ⟨s!"diBan:{m.ma}", s!"mốc dị bản {m.ma} phải giữ song song ít nhất hai nguồn"⟩
     | .chuaBiet => [])

/-- B3. Ràng buộc mốc lên người thật: năm mất nằm trong mốc; người phải sống thì còn sống. -/
def luatRangBuoc (nv : List (Life Person)) (ms : List MocSu) : List Loi :=
  let tim (p : Person) := nv.find? (·.ai == p)
  let song (p : Person) (n : Nat) := match tim p with
    | none => false
    | some v => (v.sinh.orElse fun _ => v.hienTu).all (· ≤ n) && (v.mat.orElse fun _ => v.hienDen).all (n ≤ ·)
  ms.flatMap fun m => m.rang.flatMap fun
    | .mat p => match (tim p).bind (·.mat) with
      | some y => nhungB (m.tu ≤ y && y ≤ m.den)
          ⟨s!"mocMat:{m.ma}:{p.ten}", s!"{p.ten} mất năm {y}, mốc {m.ma} nói {m.tu}–{m.den}"⟩
      | _ => [⟨s!"mocMatThieu:{m.ma}:{p.ten}", s!"mốc {m.ma} chép {p.ten} mất mà mô hình chưa có năm mất"⟩]
    | .song p => nhungB (song p m.tu && song p m.den)
        ⟨s!"mocSong:{m.ma}:{p.ten}", s!"{p.ten} phải còn sống {m.tu}–{m.den} (mốc {m.ma})"⟩
    | .tacNhan _ | .trucTiepDuyNhat .. => []


/-- B4. Người thật có năm mất thì năm ấy phải do một mốc sử giữ. -/
def luatMatCoMoc (nv : List (Life Person)) (ms : List MocSu) : List Loi :=
  (nv.filter fun v => v.coThat && v.mat.isSome).flatMap fun v =>
    nhungB (ms.any fun m => m.rang.any fun | .mat p => p == v.ai | _ => false)
      ⟨s!"matKhongMoc:{v.ai.ten}", s!"{v.ai.ten} là người thật có năm mất mà không mốc sử nào giữ"⟩


/-- Độ phủ: mốc xác lập mà chưa có phát biểu nào từ nguồn sơ cấp. -/
def mocChuaSoCap : List String :=
  (mocSu.filter fun m => m.tri == .xacLap && !(m.phatBieu.any fun k =>
    ((traPB k).bind (traNguon ·.nguon)).any (·.soCap))).map (·.ma)

/-! ## Phản ví dụ: mỗi luật phải bắt được một mô hình hỏng -/

section PhanViDu
open Person

private def nvSai (p : Person) (y : Nat) : List (Life Person) :=
  persons.map fun v => if v.ai == p then { v with mat := some y } else v

-- Đổi năm mất của Nguyễn Kim sang 1546: B3 bắt.
example : (luatRangBuoc (nvSai nguyenKim 1546) mocSu).isEmpty = false := by native_decide
-- Xóa năm mất của Trịnh Kiểm: B3 bắt (mốc chép mà mô hình không có).
example : (luatRangBuoc (persons.map fun v => if v.ai == trinhKiem then { v with mat := none } else v)
    mocSu).isEmpty = false := by native_decide
-- Bỏ mốc giữ năm mất của Mạc Kính Điển: B4 bắt.
example : (luatMatCoMoc persons (mocSu.filter (·.ma != "kinhDienMat"))).isEmpty = false := by native_decide
-- Mốc dị bản chỉ còn một nguồn: B2 bắt.
example : (luatMoc phatBieu (mocSu.map fun m => if m.ma == "phanNganDayBinh"
    then { m with phatBieu := ["pb.phanNgan.tt"] } else m)).isEmpty = false := by native_decide
-- Mốc xác lập không có phát biểu: B2 bắt.
example : (luatMoc phatBieu [⟨"x", 1550, 1550, "x", .xacLap, [], []⟩]).isEmpty = false := by native_decide
-- Phát biểu dẫn Toàn thư mà không trích: B1 bắt.
example : (luatPhatBieu [⟨"x", "TT16", "TT16, năm Ất Tỵ", "", "x", 1545, 1545⟩]).isEmpty = false := by native_decide

end PhanViDu

private def thuUong (f : MocSu → MocSu) : Bool :=
  (luatMoc phatBieu (mocSu.map fun m => if m.ma == "nguyenUongMat" then f m else m)).any
    (·.ma == "uong:khuyetNam")

example : thuUong (fun m => { m with tri := .xacLap }) = true := by native_decide
example : thuUong (fun m => { m with tu := 1550, den := 1550 }) = true := by native_decide
example : thuUong (fun m => { m with phatBieu := ["pb.uongMat.dntl", "pb.thanPhu1555"] }) = true := by native_decide

example : thuUong (fun m => { m with tu := 1548, den := 1557 }) = true := by native_decide
example : (luatMoc (phatBieu.map fun p => if p.ma == "pb.uongMat.dnlt"
    then { p with trich := "年缺" } else p) mocSu).any
    (·.ma == "uong:khuyetNam") = true := by native_decide

-- Lời hồi cố 1545 của DNTL: giả thuyết khung 1549–1556 nhận được, xác lập thì bị B2 bắt
example : (luatMoc phatBieu [⟨"x", 1549, 1556, "x", .giaThuyet, ["pb.uongMat.dntl", "pb.uongMat.dnlt"], []⟩]).isEmpty = true := by native_decide
example : (luatMoc phatBieu [⟨"x", 1549, 1556, "x", .xacLap, ["pb.uongMat.dntl", "pb.uongMat.dnlt"], []⟩]).any
    (·.ma == "mocLech:x:pb.uongMat.dntl") = true := by native_decide

-- B2b: xác lập cần một phát biểu từ nguồn sơ cấp; giả thuyết thì không
example : (luatMoc phatBieu [⟨"x", 1545, 1545, "x", .xacLap, ["pb.kim.dntl"], []⟩]).isEmpty = true := by native_decide
example : (luatMoc phatBieu [⟨"x", 1542, 1542, "x", .xacLap, ["pb.nbkAm.wiki"], []⟩]).any
    (·.ma == "xacLapThieuSoCap:x") = true := by native_decide
example : (luatMoc phatBieu [⟨"x", 1542, 1542, "x", .giaThuyet, ["pb.nbkAm.wiki"], []⟩]).isEmpty = true := by native_decide

private def banSaoMoc := (mocSu.filter (·.ma == "nguyenKimMat")).map fun m =>
  { m with rang := [] }

example : [banSaoMoc ++ mocSu, mocSu ++ banSaoMoc].all (fun ms =>
    (luatDinhDanh nguonTL phatBieu ms).any (·.ma == "maTrung:moc:nguyenKimMat")) = true := by native_decide
example : (luatDinhDanh (nguonTL ++ nguonTL.take 1) phatBieu mocSu).length = 1 := by native_decide
example : (luatDinhDanh nguonTL (phatBieu ++ phatBieu.take 1) mocSu).length = 1 := by native_decide
example : (luatDinhDanh nguonTL phatBieu (mocSu.map fun m =>
    if m.ma == "nguyenKimMat" then { m with phatBieu := m.phatBieu ++ ["pb.duaDoc"] } else m)).any
    (·.ma == "maTrung:dan:nguyenKimMat:pb.duaDoc") = true := by native_decide
example : (luatMa "pb" ["", " ", " x", "x "]).length = 4 := by native_decide
example : (luatPhatBieu [⟨"x", "TT16", "không chép", "  ", "x", 1545, 1545⟩]).any
    (·.ma == "thieuTrich:x") = true := by native_decide

example : (luatMoc (phatBieu.map fun p => if p.ma == "pb.duaDoc"
    then { p with nguon := "CM" } else p) mocSu).any (·.ma == "kim:nguonVai") = true := by native_decide
example : (luatMoc phatBieu (mocSu.map fun m => { m with rang := m.rang.filter fun
    | .trucTiepDuyNhat .. => false
    | _ => true })).any (·.ma == "kim:nguonVai") = true := by native_decide

-- Một trích dẫn cùng nguồn nhưng mất phần định danh không đủ làm căn cứ.
example : (luatMoc (phatBieu.map fun p => if p.ma == "pb.kim.dntl"
    then { p with trich := "肇祖崩" } else p) mocSu).any (·.ma == "kim:nguonVai") = true := by native_decide
example : (luatMoc (phatBieu.map fun p => if p.ma == "pb.kim.cm"
    then { p with trich := "hàng tướng nhà Mạc" } else p) mocSu).any (·.ma == "kim:nguonVai") = true := by native_decide

end DaiViet
