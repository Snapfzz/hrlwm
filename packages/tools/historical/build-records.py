#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tạo tầng thô (raw layer) của mô hình hai tầng từ packs/<pack>/sources/.

Đầu ra, ghi đè mỗi lần chạy (xác định, chạy lại cho cùng kết quả):
  records/records.tsv        một dòng cho mỗi dòng không trống của nguồn
  records/name-occurrences.tsv  số lần mỗi tên trong danh-muc-ten.tsv xuất hiện
  records/warnings.tsv       mọi chỗ nguồn mâu thuẫn, phải chọn, hoặc không đơn điệu

Đầu vào tay (không ghi đè): records/name-catalog.tsv

Chỉ dùng thư viện chuẩn Python. Chạy: python3 -I packages/tools/historical/build-records.py
Thoát mã 1 nếu một mốc kiểm tra sai, năm ngoài khoảng, hoặc năm không đơn điệu.

English note. Besides the three files above, every line the builder drops or cannot bind is written as a row with a
reason code (governances/docs/labels.md, packages/python/hrlwm/schema/reasons.tsv) to <build-dir>/gaps-raw.tsv, and the counts by reason and
the ledger identity (lines = records + blank lines + table headers) to <build-dir>/raw-summary.json. The default build
dir is build/<pack>/ at the repository root; these files are build output, not pack data, so the pack lock is
unaffected. Options: --out DIR writes records/, name-occurrences and warnings to DIR instead of the pack's records/
(used by `hrlwm reproduce`); --build-dir DIR moves the gap files.
"""

import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "packages/python"))
from hrlwm.bind.gaps import counts_by_reason, make_gap, write_gaps  # noqa: E402
from hrlwm import ids  # noqa: E402

ROOT = os.environ.get("HRLWM_PACK") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "packs", "dai-viet-1516-1631")
NGUON_DIR = os.path.join(ROOT, "sources")
BAN_GHI_DIR = os.path.join(ROOT, "records")
OUT_BAN_GHI = os.path.join(BAN_GHI_DIR, "records.tsv")
OUT_TEN = os.path.join(BAN_GHI_DIR, "name-occurrences.tsv")
OUT_CANH_BAO = os.path.join(BAN_GHI_DIR, "warnings.tsv")
IN_DANH_MUC_TEN = os.path.join(BAN_GHI_DIR, "name-catalog.tsv")

HEADER = ["ma", "nguon", "tep", "dong", "nam_tu", "nam_den",
          "kieu_muc", "tang", "van", "sha1", "dinh_viet", "nam_nguon", "loai"]
MAX_VAN = None  # không cắt: trích của lời chép có thể nằm sau 300 ký tự đầu (EVAL-08 việc 2)
YEAR_LO, YEAR_HI = -300, 1950
GOC = "goc"  # nhãn nguồn cho ba tệp đặt ngay dưới nguon/
SIZE_WARN_MB = 20

CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
CC_PAT = "[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]"

# Niên hiệu: (triều đại bắt buộc đứng trước, tên niên hiệu, năm khởi đầu 元年).
# Chỉ Minh được viết trần (YL và sử Minh luôn đi với 明 hoặc tên đời). Các triều khác phải
# có tên triều đại ngay trước: tên như 嘉慶, 大順 cũng là niên hiệu Việt (彰聖嘉慶, 大順).
# Năm = khởi đầu + N − 1. Mỗi mốc đều được kiểm lại bằng can-chi.
ERAS = [
    ("", "洪武", 1368), ("", "建文", 1399), ("", "永樂", 1403), ("", "洪熙", 1425),
    ("", "宣德", 1426), ("", "正統", 1436), ("", "景泰", 1450), ("", "天順", 1457),
    ("", "成化", 1465), ("", "弘治", 1488), ("", "正德", 1506), ("", "嘉靖", 1522),
    ("", "隆慶", 1567), ("", "萬曆", 1573), ("", "泰昌", 1620), ("", "天啟", 1621),
    ("", "崇禎", 1628),
    ("清", "順治", 1644), ("清", "康熙", 1662), ("清", "雍正", 1723), ("清", "乾隆", 1736),
    ("清", "嘉慶", 1796), ("清", "道光", 1821), ("清", "咸豐", 1851), ("清", "同治", 1862),
    ("清", "光緒", 1875),
    ("元", "至元", 1264), ("元", "大德", 1297), ("元", "至大", 1308), ("元", "皇慶", 1312),
    ("元", "延祐", 1314), ("元", "至治", 1321), ("元", "泰定", 1324), ("元", "天曆", 1328),
    ("元", "至順", 1330), ("元", "元統", 1333), ("元", "至正", 1341),
    ("宋", "建隆", 960), ("宋", "乾德", 963), ("宋", "開寶", 968), ("宋", "太平興國", 976),
    ("宋", "雍熙", 984), ("宋", "端拱", 988), ("宋", "淳化", 990), ("宋", "至道", 995),
    ("宋", "咸平", 998), ("宋", "景德", 1004), ("宋", "大中祥符", 1008), ("宋", "天禧", 1017),
    ("宋", "乾興", 1022), ("宋", "天聖", 1023), ("宋", "明道", 1032), ("宋", "景祐", 1034),
    ("宋", "寶元", 1038), ("宋", "康定", 1040), ("宋", "慶曆", 1041), ("宋", "皇祐", 1049),
    ("宋", "至和", 1054), ("宋", "嘉祐", 1056), ("宋", "治平", 1064), ("宋", "熙寧", 1068),
    ("宋", "元豐", 1078), ("宋", "元祐", 1086), ("宋", "紹聖", 1094), ("宋", "元符", 1098),
    ("宋", "建中靖國", 1101), ("宋", "崇寧", 1102), ("宋", "大觀", 1107), ("宋", "政和", 1111),
    ("宋", "重和", 1118), ("宋", "宣和", 1119), ("宋", "靖康", 1126), ("宋", "建炎", 1127),
    ("宋", "紹興", 1131), ("宋", "隆興", 1163), ("宋", "乾道", 1165), ("宋", "淳熙", 1174),
    ("宋", "紹熙", 1190), ("宋", "慶元", 1195), ("宋", "嘉泰", 1201), ("宋", "開禧", 1205),
    ("宋", "嘉定", 1208), ("宋", "寶慶", 1225), ("宋", "紹定", 1228), ("宋", "端平", 1234),
    ("宋", "嘉熙", 1237), ("宋", "淳祐", 1241), ("宋", "寶祐", 1253), ("宋", "開慶", 1259),
    ("宋", "景定", 1260), ("宋", "咸淳", 1265), ("宋", "德祐", 1275),
    ("梁", "大同", 535), ("晋", "天福", 936), ("晋", "開運", 944),
    ("唐", "武德", 618), ("唐", "貞觀", 627), ("唐", "永徽", 650), ("唐", "開元", 713),
    ("唐", "天寶", 742),
]
ERA_BY_NAME = {name: (dyn, start) for dyn, name, start in ERAS}
assert len(ERA_BY_NAME) == len(ERAS), "trùng tên niên hiệu"
# Tên dài đứng trước để khớp đúng (建中靖國 trước 靖國, 太平興國 trước 興國).
ERA_RE = re.compile("(明|清|宋|元|梁|晋|唐)?(" +
                    "|".join(sorted(ERA_BY_NAME, key=len, reverse=True)) +
                    r")(元|[〇一二三四五六七八九十廿卅]+)年")
CN_DIGIT = {"〇": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
            "六": 6, "七": 7, "八": 8, "九": 9}
BRK_RE = re.compile(r"\[([0-9]{3,4})\]")

# Đầu mục theo từng kiểu. Nhóm can-chi là nhóm khác rỗng đầu tiên; minhYL dùng nội dung YL.
#   tt     '''癸巳，…    |  乙酉七年…  |  戊子二年{{annotate…  |  戊戌<sub>…  |  癸巳天應政平二年…
#   dntl   甲寅元年…  |  庚午十七年…
#   cm     {{annotate|庚辰}}…  |  {{annotate|甲辰，蜀…}}…
#   minhYL =={{YL|嘉靖二十年}}==
HEAD_RE = {
    "tt": re.compile("^(?:'''(" + CC_PAT + ")|(" + CC_PAT +
                     r")(?:[^，,。{<\s]{0,8}?年|\{\{annotate\||<sub>))"),
    "dntl": re.compile("^(" + CC_PAT + r")(?:元|[一二三四五六七八九十廿]+)年"),
    "cm": re.compile(r"^\{\{annotate\|(" + CC_PAT + r")(?:\}\}|，)"),
    "minhYL": re.compile(r"^==\s*\{\{YL\|([^}]+)\}\}\s*=="),
}

# Nguồn không có năm (tiểu sử, bản tiếng Anh, văn bản ghi không có niên đại).
KHONG = {"eebo", "van-ban", "dnlt-tien-bien", "tuc-ngu-huynh-tinh-cua"}
# Nguồn Việt Nam; còn lại là khuVuc (bên ngoài).
TANG_VN = {GOC, "toan-thu", "cuong-muc", "dntl-tien-bien", "dnlt-tien-bien",
           "viet-su-luoc", "lam-son-thuc-luc", "nam-ong-mong-luc",
           "linh-nam-chich-quai", "dai-nam-nhat-thong-chi", "tuc-ngu-huynh-tinh-cua"}

# Từ khóa Đại Việt. Chữ Hán “黎, 莫, 鄭, 阮” dễ trùng nghĩa khác (莫 = chớ/không),
# nên tách riêng để đếm; Latin đặt ranh giới từ, Quinam viết hoa để bỏ đại từ quinam.
DV_STRONG_CN = "安南|交趾|交阯|大越|順化|廣南|占城"
DV_WEAK_CN = "黎|莫|鄭|阮"
DV_CN_RE = re.compile("(?:" + DV_STRONG_CN + "|" + DV_WEAK_CN + ")")
DV_CN_STRONG_RE = re.compile(DV_STRONG_CN)
DV_LAT_CI_RE = re.compile(r"\b(annam|cochinchina|cochin-china|tonkin|tonquin|champa)\b", re.I)
DV_LAT_CS_RE = re.compile(r"\bQuinam\b")
CTRL_RE = re.compile(r"[\x00-\x1f\x7f]")


class Rec(object):
    __slots__ = ("nguon", "tep", "dong", "line", "text", "nam", "kieu", "src")

    def __init__(self, nguon, tep, dong, line, text, nam, kieu, src="rong"):
        self.nguon = nguon      # nhãn thư mục nguồn (hoặc GOC)
        self.tep = tep          # đường dẫn trong thư mục nguồn
        self.dong = dong        # số dòng, từ 1
        self.line = line        # dòng gốc (không có \n), dùng cho sha1
        self.text = text        # văn bản để khớp từ khóa (dòng gốc, hoặc nguyen_van với sillok)
        self.nam = nam          # năm dương lịch, hoặc None
        self.kieu = kieu        # kieu_muc
        self.src = src          # nam_nguon: tu_co | thua_ke | rong


class Stats(object):
    def __init__(self):
        self.violations = []    # (nguon, tep, dong, truoc, sau)
        self.conflicts = []     # đầu mục có niên hiệu không khớp can-chi (đã chọn hoặc để trống)
        self.skipped = []       # tệp không xử lý
        self.badcc = []         # đầu mục có can-chi không có thật
        self.mau_thuan = []     # can-chi không lọt giữa hai mốc cố định: để trống
        self.lech = []          # niên hiệu lệch can-chi nhưng được chọn (nằm đúng giữa mốc)
        self.gaps = []          # hàng "khoảng trống" (gap rows), xem hrlwm.bind.gaps
        self.lines_total = 0    # mọi dòng đã đọc (sau khi bỏ dòng rỗng cuối tệp)
        self.blank_lines = 0    # dòng trống: không thành bản ghi
        self.table_headers = 0  # dòng tiêu đề của bảng sillok


def loc(nguon, tep, dong):
    """(ma, đường dẫn dưới sources/:dòng) của một dòng nguồn, cùng cách đặt tên với bản ghi."""
    tep_out = tep if nguon == GOC else "%s/%s" % (nguon, tep)
    return "%s:%s:%d" % (nguon, tep, dong), "%s:%d" % (tep_out, dong)


def fail(msg):
    print("LỖI: " + msg, file=sys.stderr)
    sys.exit(1)


def sexagenary(year):
    """Can-chi của một năm Gregory. Năm 1285 -> 乙酉."""
    return CAN[(year + 6) % 10] + CHI[(year + 8) % 12]


def cn_num(s):
    """Số Hán (元 = 1; 十一; 二十三; 廿一; 卅) -> số nguyên. Trả 0 nếu không hiểu."""
    if s == "元":
        return 1
    total, cur = 0, 0
    for ch in s:
        if ch == "十":
            total += (cur or 1) * 10
            cur = 0
        elif ch == "廿":
            total += 20
        elif ch == "卅":
            total += 30
        else:
            cur = CN_DIGIT[ch]
    return total + cur


def era_years(text, yl=False, bare_qing=False):
    """Mọi năm dương lịch do 'niên hiệu N年' trong văn bản cho ra, theo thứ tự xuất hiện.
    yl=True: nội dung {{YL|…}} luôn là niên hiệu Minh, nên không cần triều đại đứng trước."""
    text = text.replace("淸", "清").replace("寳", "寶").replace("寕", "寧")  # chữ dị bản trong nguồn
    out = []
    for m in ERA_RE.finditer(text):
        pre, name, num = m.group(1), m.group(2), m.group(3)
        dyn, start = ERA_BY_NAME[name]
        # Thanh viết trần chỉ ở nguồn ngoài Việt; 嘉慶 không nhận trần (trùng niên hiệu Lý).
        bare_ok = bare_qing and pre is None and dyn == "清" and name != "嘉慶"
        if dyn and not (yl and dyn == "") and pre != dyn and not bare_ok:
            continue  # niên hiệu Việt trùng tên, ví dụ 彰聖嘉慶
        n = cn_num(num)
        if n >= 1:
            out.append(start + n - 1)
    return out


def mode_of(nguon):
    if nguon in (GOC, "toan-thu"):
        return "tt"
    if nguon == "viet-su-luoc":
        return "tt"  # cùng dạng CC + N年 của Toàn thư
    if nguon == "dntl-tien-bien":
        return "dntl"
    if nguon == "cuong-muc":
        return "cm"
    if nguon.startswith("minh-su-"):
        return "minhYL"
    if nguon == "sillok":
        return "bangNam"
    if nguon in KHONG:
        return "khong"
    return "nienHieu"


def tang_of(nguon):
    return "loiViet" if nguon in TANG_VN else "khuVuc"


# Loại trừ đã biết: cụm có 莫 không phải họ Mạc, và 鄭天益 là người Tống.
DV_EXCL_CN = ("莫不", "莫敢", "莫能", "莫如", "莫之", "莫非", "莫若", "莫過", "鄭天益")
# 安南州/安南縣 thời Thanh (Quý Châu) chỉ bị loại khi ngữ cảnh có 普安 hoặc 貴州.
DV_QIAN_RE = re.compile("安南(?:州|縣)")


def dinh_viet(text):
    """2 = mạnh (từ Đại Việt rõ), 1 = yếu (chỉ 黎/莫/鄭/阮 sau khi loại trừ), 0 = không."""
    t = text
    for x in DV_EXCL_CN:
        t = t.replace(x, "")
    if "普安" in t or "貴州" in t:
        t = DV_QIAN_RE.sub("", t)
    if DV_CN_STRONG_RE.search(t) or DV_LAT_CI_RE.search(t) or DV_LAT_CS_RE.search(t):
        return 2
    if DV_CN_RE.search(t):
        return 1
    return 0


MARKUP_RE = re.compile(r"^\s*(===|==|\{\{|\||<|'''|#|\[)")


def loai_of(text):
    """markup: tiêu đề, đánh dấu, khối markup. ngan: dưới 6 ký tự. Còn lại: noi_dung. Chỉ là nhãn."""
    if MARKUP_RE.match(text):
        return "markup"
    if len(text.strip()) < 6:
        return "ngan"
    return "noi_dung"


def head_text(line):
    """Phần đầu mục của dòng: đến dấu câu đầu tiên ở ngoài ngoặc {{…}}（…）, tính từ sau chữ 年
    đầu tiên (hoặc từ đầu dòng). Niên hiệu trong thân bài (như 唐開元十二年 nhắc lại) không
    được dùng làm mốc của đầu mục."""
    start = line.find("年")
    start = 0 if start < 0 else start
    depth = 0
    for i, ch in enumerate(line):
        if ch in "{（":
            depth += 1
        elif ch in "}）":
            depth -= 1
        elif depth <= 0:
            if ch in "。「“" or (ch in "，：" and i > start):
                return line[:i]
    return line


def parse_heading(mode, line):
    """Trả về dict đầu mục: cc (can-chi, hoặc None), cands (mọi năm lấy được từ dòng, theo
    thứ tự ưu tiên), badcc (can-chi không có thật, nếu có)."""
    m = HEAD_RE[mode].match(line)
    if m is None:
        return None
    badcc = None
    if mode == "minhYL":
        cc = None
        cands = era_years(m.group(1), yl=True)
    else:
        cc = next(g for g in m.groups() if g)
        head = head_text(line)
        cands = []
        if mode == "tt":
            cands += [int(b) for b in BRK_RE.findall(head)]
        cands += era_years(head)
        if not valid_cc(cc):
            # Can-chi không có thật (thiên can và địa chi khác tính chẵn lẻ): bỏ can-chi,
            # nhưng vẫn giữ mốc niên hiệu nếu có.
            badcc, cc = cc, None
    return {"kind": mode, "cc": cc, "cands": cands, "badcc": badcc}


def valid_cc(cc):
    """Thiên can và địa chi phải cùng chẵn lẻ (甲子 có thật, 庚未 thì không)."""
    return CAN.index(cc[0]) % 2 == CHI.index(cc[1]) % 2


def next_cc(start, cc, forward):
    """Năm gần start nhất có can-chi cc: forward -> ≥ start, không thì ≤ start."""
    step = 1 if forward else -1
    for k in range(60):
        y = start + step * k
        if sexagenary(y) == cc:
            return y
    raise AssertionError("không thấy can-chi %s quanh %d" % (cc, start))


def resolve_years(seq):
    """Gán năm cho các đầu mục theo thứ tự. Trả về (năm, cách gán) cho từng mục.

    1. Mục có niên hiệu khớp can-chi (hoặc không có can-chi): dùng niên hiệu.
    2. Mục có niên hiệu lệch can-chi: dùng niên hiệu nếu nó nằm giữa mốc cố định trước
       và sau; nếu không thì bỏ và suy theo can-chi.
    3. Mục chỉ có can-chi: năm nhỏ nhất ≥ năm trước có can-chi đó (tiến), rồi các mục
       đứng đầu được lùi từ mốc cố định đầu tiên.
    """
    n = len(seq)
    years = [None] * n
    how = [None] * n
    for i, h in enumerate(seq):
        if h["cc"] is None:
            if h["cands"]:
                years[i], how[i] = h["cands"][0], "niênHiệu"
        else:
            ok = [y for y in h["cands"] if sexagenary(y) == h["cc"]]
            if ok:
                years[i], how[i] = ok[0], "khớpCanChi"
    nxt_fixed = [None] * (n + 1)
    for i in range(n - 1, -1, -1):
        nxt_fixed[i] = years[i] if years[i] is not None else nxt_fixed[i + 1]
    prev = None
    for i, h in enumerate(seq):
        if years[i] is not None:
            prev = years[i]
            continue
        if h["cc"] is None:
            continue
        if h["cands"]:
            e, nf = h["cands"][0], nxt_fixed[i + 1]
            if (prev is None or e >= prev) and (nf is None or e <= nf):
                years[i], how[i] = e, "niênHiệu(lệchCanChi)"
                prev = e
                continue
        if prev is not None:
            y = next_cc(prev, h["cc"], True)
            nf = nxt_fixed[i + 1]
            if nf is None or y <= nf:
                years[i], how[i] = y, "canChi"
                prev = y
            else:
                # Can-chi không lọt giữa hai mốc cố định: để trống, không đẩy chuỗi đi xa.
                how[i] = "mâuThuẫn"
    first = next((i for i, y in enumerate(years) if y is not None), None)
    if first is not None:
        nxt = years[first]
        for i in range(first - 1, -1, -1):
            h = seq[i]
            if years[i] is None and h["cc"] is not None:
                years[i], how[i] = next_cc(nxt, h["cc"], False), "canChi"
                nxt = years[i]
    for i, h in enumerate(seq):
        if years[i] is None and h["cc"] is None and h["cands"]:
            years[i], how[i] = h["cands"][0], "niênHiệu"
    return years, how


def process_text(nguon, tep, text, stats):
    mode = mode_of(nguon)
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    stats.lines_total += len(lines)

    heads = {}
    if mode in HEAD_RE:
        for idx, line in enumerate(lines):
            h = parse_heading(mode, line)
            if h is not None:
                heads[idx] = h
    idxs = sorted(heads)
    for i in idxs:
        if heads[i]["badcc"]:
            stats.badcc.append((nguon, tep, i + 1, heads[i]["badcc"]))
            ma, ref = loc(nguon, tep, i + 1)
            stats.gaps.append(make_gap("ganzhi_invalid", ma, ref, lines[i], "ganzhi=%s" % (heads[i]["badcc"],)))
    years, how = resolve_years([heads[i] for i in idxs]) if idxs else ([], [])
    year_of = {i: years[k] for k, i in enumerate(idxs)}
    # nam_nguon của đầu mục: tu_co nếu chính đầu mục khớp niên hiệu/can-chi; còn lại thua_ke.
    src_of = {i: ("tu_co" if how[k] in ("khớpCanChi", "niênHiệu") else "thua_ke")
              for k, i in enumerate(idxs) if years[k] is not None}
    for k, i in enumerate(idxs):
        if how[k] == "mâuThuẫn":
            stats.mau_thuan.append((nguon, tep, i + 1, lines[i][:60], heads[i]["cc"]))
            ma, ref = loc(nguon, tep, i + 1)
            stats.gaps.append(make_gap("ganzhi_outside_anchors", ma, ref, lines[i], "ganzhi=%s" % heads[i]["cc"]))
        if how[k] == "niênHiệu(lệchCanChi)":
            stats.lech.append((nguon, tep, i + 1, lines[i][:60], years[k]))
        if heads[i]["cc"] and heads[i]["cands"] and how[k] != "khớpCanChi":
            stats.conflicts.append((nguon, tep, i + 1, lines[i][:60]))
            if how[k] != "mâuThuẫn":
                ma, ref = loc(nguon, tep, i + 1)
                stats.gaps.append(make_gap("era_ganzhi_mismatch", ma, ref, lines[i], "ganzhi=%s era_years=%s kept=%s year=%s" % (
                    heads[i]["cc"], ",".join(str(c) for c in heads[i]["cands"]), how[k], years[k])))

    last = None
    for k, i in enumerate(idxs):
        y = years[k]
        if y is None:
            continue
        if last is not None and y < last:
            stats.violations.append((nguon, tep, i + 1, last, y))
        last = y

    heading_mode = bool(idxs)
    bare_qing = nguon not in TANG_VN
    recs = []
    state_y, state_k, state_src = None, None, "rong"
    seen_head = False
    for idx, line in enumerate(lines):
        if not line.strip():
            stats.blank_lines += 1
            ma, ref = loc(nguon, tep, idx + 1)
            stats.gaps.append(make_gap("blank_line", ma, ref, line))
            continue
        own = None  # năm có trong chính dòng (chỉ tệp văn tự do)
        if idx in heads:
            # Đầu mục: đặt trạng thái cho các dòng sau, kể cả khi không có năm (chuaRo).
            seen_head = True
            y = year_of[idx]
            state_y = y
            state_k = heads[idx]["kind"] if y is not None else None
            state_src = src_of.get(idx, "rong")
        elif mode != "khong":
            anchors = era_years(line, bare_qing=bare_qing)
            # Ở tệp có đầu mục, niên hiệu trong thân bài không đè đầu mục đã có.
            if anchors and not (heading_mode and seen_head):
                # Dòng sau niên hiệu chỉ thừa kế năm của dòng đó (thua_ke), trừ khi chính dòng có năm.
                state_y, state_k = anchors[0], "nienHieu"
                state_src = "tu_co" if heading_mode else "thua_ke"
            # Tệp văn tự do: năm tự có trong dòng áp cho chính dòng đó (không phải thừa kế).
            if anchors and not heading_mode:
                own = anchors[0]
        if mode == "khong":
            nam, kieu, src = None, "khong", "rong"
        elif own is not None:
            nam, kieu, src = own, "nienHieu", "tu_co"
        elif state_y is None:
            nam, kieu, src = None, "chuaRo", "rong"
        else:
            nam, kieu, src = state_y, state_k, state_src
        recs.append(Rec(nguon, tep, idx + 1, line, line, nam, kieu, src))
    return recs


def process_tsv(nguon, tep, text, stats):
    """Bảng sillok: mỗi dòng dữ liệu là một bản ghi; năm lấy từ cột nam_duong_lich."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    stats.lines_total += len(lines)
    stats.table_headers += 1
    header = lines[0].split("\t")
    col = {name: i for i, name in enumerate(header)}
    for need in ("nam_duong_lich", "nguyen_van"):
        if need not in col:
            fail("%s/%s thiếu cột %s" % (nguon, tep, need))
    recs = []
    for idx in range(1, len(lines)):
        line = lines[idx]
        if not line.strip():
            stats.blank_lines += 1
            ma, ref = loc(nguon, tep, idx + 1)
            stats.gaps.append(make_gap("blank_line", ma, ref, line))
            continue
        cells = line.split("\t")
        yr = cells[col["nam_duong_lich"]].strip() if len(cells) > col["nam_duong_lich"] else ""
        nam = int(yr) if yr.isdigit() else None
        van = cells[col["nguyen_van"]] if len(cells) > col["nguyen_van"] else ""
        recs.append(Rec(nguon, tep, idx + 1, line, van, nam, "bangNam" if nam is not None else "chuaRo",
                        "tu_co" if nam is not None else "rong"))
    return recs


def discover(stats):
    """Danh sách (nguon, tep trong nguon, đường dẫn, loại). Loại: txt hoặc tsv."""
    out = []
    for name in sorted(os.listdir(NGUON_DIR)):
        p = os.path.join(NGUON_DIR, name)
        if os.path.isfile(p):
            if name.endswith(".txt"):
                out.append((GOC, name, p, "txt"))
            continue
        if not os.path.isdir(p):
            continue
        for root, dirs, files in os.walk(p):
            dirs.sort()
            for f in sorted(files):
                fp = os.path.join(root, f)
                rel = os.path.relpath(fp, p).replace(os.sep, "/")
                if f.endswith(".txt") and f != "MANIFEST.tsv":
                    out.append((name, rel, fp, "txt"))
                elif name == "sillok" and f.endswith(".tsv"):
                    out.append((name, rel, fp, "tsv"))
                else:
                    stats.skipped.append(os.path.relpath(fp, NGUON_DIR))
    return out


def read_utf8(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def load_catalog(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        if header != ["ma", "loai", "ten_han", "ten_viet", "ghi_chu"]:
            fail("danh-muc-ten.tsv sai tiêu đề: %r" % header)
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) != 5:
                fail("danh-muc-ten.tsv: dòng có %d cột: %r" % (len(parts), line[:60]))
            rows.append(dict(zip(header, parts)))
    ids = [r["ma"] for r in rows]
    if len(ids) != len(set(ids)):
        fail("danh-muc-ten.tsv: trùng mã")
    return rows


def check_anchors(recs):
    """Bốn mốc kiểm tra: phải đúng, nếu không thoát mã 1."""
    ok = True

    # 1. Toàn thư, mốc 1285 (乙酉): đoạn dưới đầu mục 1285 có 益稷.
    head_1285 = [i for i, r in enumerate(recs)
                 if r.nguon == "toan-thu" and r.nam == 1285 and r.kieu == "tt"
                 and HEAD_RE["tt"].match(r.text)]
    found = False
    for i in head_1285:
        for j in range(i + 1, len(recs)):
            if recs[j].tep != recs[i].tep or recs[j].nguon != recs[i].nguon:
                break
            if HEAD_RE["tt"].match(recs[j].text):
                break
            if "益稷" in recs[j].text:
                found = True
                break
    print("Mốc 1 Toàn thư 1285 (乙酉) gần 益稷: %s" % ("đạt" if found else "KHÔNG ĐẠT"))
    ok = ok and found

    # 2. Cương mục 正編 卷之二十七: {{annotate|癸卯}} -> 1543.
    cm = [r for r in recs if r.nguon == "cuong-muc" and r.tep.endswith("正編_卷之二十七.txt")
          and "{{annotate|癸卯}}" in r.text]
    good = bool(cm) and all(r.nam == 1543 for r in cm)
    print("Mốc 2 Cương mục 卷27 癸卯 -> 1543: %s (%d dòng, năm %s)"
          % ("đạt" if good else "KHÔNG ĐẠT", len(cm), sorted({r.nam for r in cm})))
    ok = ok and good

    # 3. dntl quyển 02: 庚午十七年 -> 1630.
    dn = [r for r in recs if r.nguon == "dntl-tien-bien" and r.tep.endswith("卷02.txt")
          and r.text.startswith("庚午十七年")]
    good = bool(dn) and all(r.nam == 1630 for r in dn)
    print("Mốc 3 DNTL 卷02 庚午十七年 -> 1630: %s (năm %s)"
          % ("đạt" if good else "KHÔNG ĐẠT", sorted({r.nam for r in dn})))
    ok = ok and good

    # 4. Minh sử bản kỷ 17: 嘉靖二十年 -> 1541.
    mg = [r for r in recs if r.nguon == "minh-su-ban-ky-17"
          and r.text == "=={{YL|嘉靖二十年}}=="]
    good = bool(mg) and all(r.nam == 1541 for r in mg)
    print("Mốc 4 Minh sử bản kỷ 17 嘉靖二十年 -> 1541: %s (năm %s)"
          % ("đạt" if good else "KHÔNG ĐẠT", sorted({r.nam for r in mg})))
    ok = ok and good
    return ok


def count_names(catalog, recs):
    """Với mỗi tên: số bản ghi có tên, số bản ghi có năm, năm đầu/cuối trong các bản ghi có năm,
    và số bản ghi có năm chỉ suy từ niên hiệu trong thân bài (kiểu nienHieu, có thể lan xa)."""
    result = []
    for row in catalog:
        han = row["ten_han"]
        n = dated = era_only = 0
        first, last = None, None
        for r in recs:
            if han in r.text:
                n += 1
                if r.nam is None:
                    continue
                dated += 1
                if r.kieu == "nienHieu":
                    era_only += 1
                first = r.nam if first is None else min(first, r.nam)
                last = r.nam if last is None else max(last, r.nam)
        result.append((row, n, dated, era_only, first, last))
    return result


def fmt_year(y):
    return "" if y is None else str(y)


def parse_args(argv):
    """--out DIR, --build-dir DIR (see the English note in the module docstring)."""
    opts = {"out": None, "build_dir": None}
    it = iter(argv)
    for a in it:
        if a in ("--out", "--build-dir"):
            try:
                opts[a[2:].replace("-", "_")] = next(it)
            except StopIteration:
                fail("%s needs a directory" % a)
        else:
            fail("unknown argument %r (see --help)" % a)
    return opts


def main():
    global BAN_GHI_DIR, OUT_BAN_GHI, OUT_TEN, OUT_CANH_BAO
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        return
    opts = parse_args(sys.argv[1:])
    if opts["out"]:
        # Rebuild into another directory (hrlwm reproduce); the hand-kept name catalogue is still read from the pack.
        out = os.path.abspath(opts["out"])
        OUT_BAN_GHI = os.path.join(out, "records.tsv")
        OUT_TEN = os.path.join(out, "name-occurrences.tsv")
        OUT_CANH_BAO = os.path.join(out, "warnings.tsv")
        BAN_GHI_DIR = out
    build_dir = os.path.abspath(opts["build_dir"] or os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "build", os.path.basename(ROOT)))
    stats = Stats()
    files = discover(stats)
    recs = []
    for nguon, rel, path, kind in files:
        text = read_utf8(path)
        if kind == "tsv":
            batch = process_tsv(nguon, rel, text, stats)
        else:
            batch = process_text(nguon, rel, text, stats)
        recs.extend(batch)

    # Dòng ghi: ma, nguon, tep (đường dẫn từ nguon/), dong, năm, kiểu, tầng, văn bản, sha1, dinh_viet.
    rows = []
    bad_range = []
    for r in recs:
        if r.nam is not None and not (YEAR_LO <= r.nam <= YEAR_HI):
            bad_range.append((r.nguon, r.tep, r.dong, r.nam))
        tep_out = r.tep if r.nguon == GOC else "%s/%s" % (r.nguon, r.tep)
        ma = "%s:%s:%d" % (r.nguon, r.tep, r.dong)
        van = CTRL_RE.sub("", r.text)
        if MAX_VAN is not None:
            van = van[:MAX_VAN]
        sha1 = hashlib.sha1(r.line.encode("utf-8")).hexdigest()
        rows.append([ma, r.nguon, tep_out, str(r.dong), fmt_year(r.nam), fmt_year(r.nam),
                     r.kieu, tang_of(r.nguon), van, sha1, str(dinh_viet(r.text)),
                     r.src if r.nam is not None else "rong", loai_of(r.text)])

    # Gap rows that need the whole table: records without a year, and records repeated by sha1 within a tier.
    for r in recs:
        if r.nam is None:
            ma, ref = loc(r.nguon, r.tep, r.dong)
            stats.gaps.append(make_gap("source_undated" if r.kieu == "khong" else "year_not_found",
                                       ma, ref, r.line, "kieu_muc=%s" % r.kieu))
    for rel in stats.skipped:
        stats.gaps.append(make_gap("file_skipped", "file:%s" % rel, rel, "", "not .txt and not a sillok .tsv"))
    first_by_sha = {}
    for row in rows:
        key = (row[7], row[9])
        if key in first_by_sha:
            stats.gaps.append(make_gap("dup_by_sha1", row[0], "%s:%s" % (row[2], row[3]), row[8],
                                       "first=%s tier=%s" % (first_by_sha[key], row[7])))
        else:
            first_by_sha[key] = row[0]

    if bad_range:
        fail("năm ngoài [%d, %d]: %d dòng, ví dụ %r" % (YEAR_LO, YEAR_HI, len(bad_range), bad_range[:3]))
    ok_anchor = check_anchors(recs)

    if stats.lines_total != len(recs) + stats.blank_lines + stats.table_headers:
        fail("sổ dòng không khớp: %d dòng != %d bản ghi + %d dòng trống + %d tiêu đề"
             % (stats.lines_total, len(recs), stats.blank_lines, stats.table_headers))

    os.makedirs(BAN_GHI_DIR, exist_ok=True)
    with open(OUT_BAN_GHI, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(HEADER) + "\n")
        for row in rows:
            f.write("\t".join(row) + "\n")

    # Cảnh báo cho người rà soát: mọi chỗ nguồn mâu thuẫn hoặc phải chọn.
    canh_bao = []
    for c in stats.badcc:
        canh_bao.append(("canChiKhongCoThat", c[0], c[1], c[2], c[3]))
    for c in stats.lech:
        canh_bao.append(("niênHiệuLệchCanChi", c[0], c[1], c[2], "%s -> %s" % (c[3], c[4])))
    for c in stats.mau_thuan:
        canh_bao.append(("canChiKhôngLọt", c[0], c[1], c[2], "%s %s" % (c[4], c[3])))
    for c in stats.violations:
        canh_bao.append(("khôngĐơnĐiệu", c[0], c[1], c[2], "%s -> %s" % (c[3], c[4])))
    with open(OUT_CANH_BAO, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(["loai", "nguon", "tep", "dong", "chi_tiet"]) + "\n")
        for row in canh_bao:
            f.write("\t".join(str(x) for x in row) + "\n")

    # Tên xuất hiện.
    catalog = load_catalog(IN_DANH_MUC_TEN)
    counts = count_names(catalog, recs)
    with open(OUT_TEN, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(["ma", "loai", "ten_han", "ten_viet", "so_ban_ghi", "so_co_nam",
                            "so_nienHieu", "nam_dau", "nam_cuoi"]) + "\n")
        for row, n, dated, era_only, first, last in counts:
            f.write("\t".join([row["ma"], row["loai"], row["ten_han"], row["ten_viet"],
                               str(n), str(dated), str(era_only), fmt_year(first), fmt_year(last)]) + "\n")
    zero_names = [row["ten_han"] for row, n, _, _, _, _ in counts if n == 0]
    for row, n, _, _, _, _ in counts:
        if n == 0:
            stats.gaps.append(make_gap("name_not_in_sources", "name:%s" % row["ma"], "records/name-catalog.tsv",
                                       row["ten_han"], "loai=%s" % row["loai"]))

    os.makedirs(build_dir, exist_ok=True)
    # Content-anchored ids of the records (hrlwm.ids): same words in the same source, same id, whatever line they sit on.
    alloc = ids.Allocator()
    with open(os.path.join(build_dir, "fids-records.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("ma\tfid\n")
        for row in rows:
            f.write("%s\t%s\n" % (row[0], alloc.add("record", row[1], row[8])[0]))
    n_gaps = write_gaps(os.path.join(build_dir, "gaps-raw.tsv"), stats.gaps)
    by_reason = counts_by_reason(stats.gaps)
    summary = {"stage": "raw", "records": len(recs), "files": len(files),
               "ledger": {"lines_total": stats.lines_total, "records": len(recs), "blank_line": stats.blank_lines,
                          "table_headers": stats.table_headers},
               "fids": {"scheme": ids.SCHEME, "norm": ids.NORM, "records": len(alloc)},
               "gaps": n_gaps, "gaps_by_reason": by_reason}
    with open(os.path.join(build_dir, "raw-summary.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")

    # Báo cáo kiểm tra.
    print("== Nguồn: %d tệp, %d bản ghi" % (len(files), len(recs)))
    print("Tệp bỏ qua (không phải .txt hoặc sillok .tsv): %d" % len(stats.skipped))
    tot, dated, kieu_by = Counter(), Counter(), defaultdict(Counter)
    for r in recs:
        tot[r.nguon] += 1
        if r.nam is not None:
            dated[r.nguon] += 1
        kieu_by[r.nguon][r.kieu] += 1
    print("%-30s %7s %7s  kiểu" % ("nguồn", "bản ghi", "có năm"))
    for n in sorted(tot):
        pct = 100.0 * dated[n] / tot[n]
        detail = " ".join("%s=%d" % kv for kv in sorted(kieu_by[n].items()))
        print("%-30s %7d %6.1f%%  %s" % (n, tot[n], pct, detail))
    kieu_all = Counter(r.kieu for r in recs)
    print("== Theo kiểu_muc: " + ", ".join("%s=%d" % kv for kv in sorted(kieu_all.items())))
    # Số chính = cách đếm cũ (mọi bản ghi, không lọc). Góc nhìn đã lọc chỉ in bên cạnh.
    tang_tot, tang_dv, tang_dv_yeu = Counter(), Counter(), Counter()
    tang_dv2 = Counter()
    loc_n, loc_nam_tu_co, loc_dv2, loc_dv1 = Counter(), Counter(), Counter(), Counter()
    src_all, loai_all = Counter(), Counter()
    for r in recs:
        t = tang_of(r.nguon)
        tang_tot[t] += 1
        dv = dinh_viet(r.text)
        if dv:
            tang_dv[t] += 1
        if dv == 2:
            tang_dv2[t] += 1
        loai = loai_of(r.text)
        src = r.src if r.nam is not None else "rong"
        src_all[(t, src)] += 1
        loai_all[(t, loai)] += 1
        if t == "khuVuc" and loai == "noi_dung":
            loc_n[t] += 1
            if src == "tu_co":
                loc_nam_tu_co[t] += 1
            if dv == 2:
                loc_dv2[t] += 1
            elif dv == 1:
                loc_dv1[t] += 1
    for t in ("loiViet", "khuVuc"):
        print("== tầng %s (số chính, mọi bản ghi): %d bản ghi, dinh_viet>0: %d (mạnh %d)"
              % (t, tang_tot[t], tang_dv[t], tang_dv2[t]))
        print("   nam_nguon: " + ", ".join("%s=%d" % (k[1], v) for k, v in sorted(src_all.items()) if k[0] == t))
        print("   loai: " + ", ".join("%s=%d" % (k[1], v) for k, v in sorted(loai_all.items()) if k[0] == t))
    print("== khuVuc đã lọc (góc nhìn phụ, loai=noi_dung): %d dòng; có năm tu_co: %d; dinh_viet mạnh %d, yếu %d"
          % (loc_n["khuVuc"], loc_nam_tu_co["khuVuc"], loc_dv2["khuVuc"], loc_dv1["khuVuc"]))
    print("== Can-chi không có thật (bỏ can-chi, giữ mốc niên hiệu nếu có): %d" % len(stats.badcc))
    for c in stats.badcc[:8]:
        print("   %s/%s:%d %s" % (c[0], c[1], c[2], c[3]))
    print("== Can-chi không lọt giữa hai mốc cố định (để trống): %d" % len(stats.mau_thuan))
    print("== Niên hiệu lệch can-chi, được chọn: %d" % len(stats.lech))
    for c in stats.lech[:8]:
        print("   %s/%s:%d %r -> %s" % (c[0], c[1], c[2], c[3], c[4]))
    print("== Niên hiệu không khớp can-chi (đã chọn hoặc để trống, xem canh-bao.tsv): %d" % len(stats.conflicts))
    for c in stats.conflicts[:5]:
        print("   %s/%s:%d %r" % (c[0], c[1], c[2], c[3]))
    print("== Năm không đơn điệu (tt/dntl/cm/minhYL): %d" % len(stats.violations))
    for v in stats.violations[:10]:
        print("   %s/%s:%d %d -> %d" % (v[0], v[1], v[2], v[3], v[4]))
    print("== Tên không xuất hiện trong nguồn: %s" % (", ".join(zero_names) or "không"))
    size_mb = os.path.getsize(OUT_BAN_GHI) / 1e6
    print("== Khoảng trống (gap rows) -> %s: %d hàng" % (os.path.join(build_dir, "gaps-raw.tsv"), n_gaps))
    for code, n in by_reason.items():
        print("   %-24s %d" % (code, n))
    print("== Sổ dòng: %d dòng = %d bản ghi + %d dòng trống + %d tiêu đề bảng"
          % (stats.lines_total, len(recs), stats.blank_lines, stats.table_headers))
    print("== Kích thước: records.tsv %.2f MB, name-occurrences.tsv %.1f KB"
          % (size_mb, os.path.getsize(OUT_TEN) / 1e3))
    if size_mb > SIZE_WARN_MB:
        print("CẢNH BÁO: records.tsv vượt %d MB" % SIZE_WARN_MB)

    if stats.violations:
        fail("%d chỗ năm không đơn điệu" % len(stats.violations))
    if not ok_anchor:
        fail("có mốc kiểm tra không đạt")
    print("Hoàn tất. Mọi mốc kiểm tra đạt.")


if __name__ == "__main__":
    main()
