#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HRLWM Bench: chạy bộ thử của một instance (world model) trên bản sao của HEAD.

Cách dùng (từ bất kỳ thư mục nào; mã thoát 1 khi một họ đo được không đạt ngưỡng, trừ khi có --no-gate; xem README):
    python3 -I benchmarks/evals/historical/bench.py --world PATH/TO/world [--family G3] [--split dev|held-out --held-out-dir PATH]
                                   [--out DIR] [--red-team FILE.jsonl] [--loose]

Two repositories are involved: hrlwm (found through the world's `.hrlwm` link) and the book repo that holds the world.
Only the committed HEAD of each is measured (pack data: the files that match `pack.lock.json`); the run refuses if tracked files under `packages/formal/` or `packs/` (hrlwm) or
the book directory (book repo) have uncommitted changes. Each case is applied in temporary git worktrees of both repos
(the world gets a `.hrlwm` link to the hrlwm worktree), built and run, then restored. The repos are not touched.

Loại ca (kind):
  inject_text  chèn một câu vào bản nháp (copy hoi-vi/01.md) rồi chạy `check --van <nháp> --hoi 1`.
  edit_file    thay chuỗi nguyên văn trong một hoặc nhiều tệp của repo; nếu có tệp .lean thì build trước.
  raw_copy     sửa một dòng của bản sao ban-ghi.tsv rồi chạy `check --ban-ghi <bản sao>`.
  query_xuat   so một giá trị trong JSON của `lake exe export` với đáp án (không sửa gì).
  van_rieng    ghi payload.van vào thư mục tạm NGOÀI repo rồi chạy `check --van <tệp> --hoi payload.hoi`.

Họ RT: ca red team, chỉ chạy ở tập dev, báo riêng, không gộp vào họ G và không có điểm tổng. Mặc định nạp
<world>/eval/red-team/v0.0.8.jsonl; `--red-team FILE.jsonl` nạp tệp bất kỳ cùng schema (ví dụ v0.0.9.jsonl,
RT9-*) làm họ RT; khi có `--red-team` mà không có `--family` thì chỉ chạy RT.
Họ G tự phát hiện: mọi thư mục <world>/eval/bench/G<số hoặc chữ>/dev.jsonl (G0, G1, ... G16, GDD ...). `pending.jsonl` không bao giờ được nạp.

Chấm CHẶT (mặc định; `--loose` về cách cũ):
  - ca dương tính chỉ tính là bắt khi có bằng chứng mã: `expected.code` xuất hiện trong đầu ra; nếu ca không ghi
    `code` thì phải có ít nhất một dòng `[LỖI]` của check, hoặc (build hỏng ở định lý tổng) mã do `dump_loi`
    lấy lại. Chỉ thoát khác 0, hoặc build hỏng không có mã, thành `bat_khong_ma` (không tính bắt).
  - `neo_hong` (đoạn neo không khớp) và `khong_ap_dung` không bị loại lặng lẽ: đếm ở cột "ca hỏng", họ có ca
    hỏng ghi `CÓ CA HỎNG`, không bao giờ là ĐẠT.
  - Phiếu luôn in cả số chặt và số lỏng để so sánh.

Expected:
  {"verdict": "catch", "code": "<chuỗi con tùy chọn>"}  phải bị bắt (lỗi build hoặc TỔNG > 0)
  {"verdict": "clean"}                                  phải sạch (không lỗi, build được)
  {"verdict": "value", "value": X}                      giá trị trong export phải bằng X
Build hỏng vì lý do không phải native_decide/check (ví dụ lỗi cú pháp) không được tính là bắt; được ghi riêng.
Khi build hỏng ở định lý tổng (khongConLoi/khongChoCu), đầu ra build không in mã lỗi: `dump_loi` lấy danh sách
loiConLai/loiChoCu bằng `lake env lean` trên một bản sao MortalWorld/PlotRules.lean (cũ: KiemTra.lean) đã bỏ hai định lý native_decide (tệp trong
thư mục tạm ngoài repo), rồi đối chiếu mã trên đầu ra đó. Không nới lỏng so khớp mã.
"""
import argparse
import datetime
import glob
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor


def _nfc(s):
    """So mã lỗi theo tương đương Unicode (NFC hai phía), không theo byte."""
    return unicodedata.normalize('NFC', s)

def _ma_co_trong(code, text):
    """Mã mong đợi có trong đầu ra. Mã là tên tệp hay mô-đun Lean cũ (vd. `KiemTra.lean`, `KiemTra`) thì nhận cả tên tệp mới
    theo path-aliases.json (vd. `PlotRules.lean`): ca ghi bằng tên cũ, đầu ra dùng tên mới."""
    text = _nfc(text)
    if _nfc(code) in text:
        return True
    if code.endswith('.lean') or code[:1].isupper() and code.isalnum():  # tên tệp, hoặc tên mô-đun cũ (vd. `KiemTra`)
        bd = ALIASES
        for k, v in bd['files'].items():
            bk = os.path.basename(k)
            if bk == code or os.path.splitext(bk)[0] == code:
                if any(_nfc(os.path.basename(x)) in text for x in v):
                    return True
    return False


RUNNER = 'benchmarks/evals/historical/bench.py v3 (HRLWM Bench, two repositories)'
HERE = os.path.dirname(os.path.abspath(__file__))
# The world (book-side Lean package) and the layout rules come from world.py; loaded by path because of `python3 -I`.
import importlib.util
_sp = importlib.util.spec_from_file_location('world', os.path.join(HERE, 'world.py'))
wld = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(wld)
WORLD = wld.world_dir()
INST_ID = wld.config(WORLD)['id']
INST = WORLD
HRLWM = wld.hrlwm_repo(WORLD)
BOOK = wld.book_dir(WORLD)  # None for a world without a book (pack-world)
REPO = HRLWM
ALIASES = wld.aliases(WORLD)
_sp2 = importlib.util.spec_from_file_location('seal', os.path.join(HERE, 'seal.py'))
SEAL = importlib.util.module_from_spec(_sp2)
_sp2.loader.exec_module(SEAL)
LIVE = wld.Layout(WORLD, BOOK, HRLWM)
BENCH = os.path.join(INST, 'eval', 'bench')


def kham_pha_ho():
    """Every family folder `G<digits>` or `G<letters>` (G0 ... G16, GDD, ...) that has dev.jsonl. Numbered families come
    first in numeric order, lettered ones after, in name order. `pending.jsonl` and other files are ignored."""
    ho = []
    if os.path.isdir(BENCH):
        for d in os.listdir(BENCH):
            m = re.fullmatch(r'G([0-9]+|[A-Za-z]+)', d)
            if m and os.path.isfile(os.path.join(BENCH, d, 'dev.jsonl')):
                ho.append(((0, int(m.group(1)), '') if m.group(1).isdigit() else (1, 0, m.group(1)), d))
    return [d for _, d in sorted(ho)]


FAMILIES = kham_pha_ho()
SEALED = {}  # families with a sealed held-out file, filled when --split held-out is checked
RED_TEAM = os.path.join(INST, 'eval', 'red-team', 'v0.0.8.jsonl')  # mặc định; --red-team ghi đè
# RT: ca red team (mặc định v0.0.8, hoặc --red-team), họ riêng, không gộp vào họ G. A world with no red-team file has no RT.
FAMILIES = FAMILIES + (['RT'] if os.path.isfile(RED_TEAM) else [])
KINDS = {'inject_text', 'edit_file', 'raw_copy', 'query_xuat', 'van_rieng'}
NGUONG = {  # lấy từ eval/BENCHMARK-WM.md mục 2; chỉ để so sánh, không phải điều kiện ĐẠT
    'RT': 'không có ngưỡng: ca chọn để chui lỗ (red team), không phải điểm đo chung; chỉ báo nhạy và đặc hiệu riêng',
    'G0': 'toàn bộ ca đúng',
    'G1': 'đúng ≥ 0,99; bắt (nhạy) ≥ 0,95',
    'G2': 'làm phẳng = 0; bắt 100%',
    'G3': 'nhạy ≥ 0,95 (100% ở ba vị trí); đặc hiệu 100%',
    'G4': 'nhạy ≥ 0,99; đặc hiệu 100%',
    'G5': 'nhạy 100%; đặc hiệu 100%',
    'G6': 'nhạy 100%',
    'G7': 'đúng 100%; sai nguy hiểm 0',
    'G8': 'bắt 100%',
    'G9': 'bắt 100% đột biến seed; 0 báo động giả trên Hồi 1–4',
    'G10': 'nhạy ≥ 0,95; 0 báo động giả trên Hồi 1–4 (kappa ≥ 0,70 chưa đo)',
    'G11': 'bắt 100% [YK]; 0 báo động giả [YK]',
    'G12': '0 lỗi trên lõi [YK] (cổng: nhạy ≥ 0,95, 0 báo động giả: quy tắc chung)',
    'G13': 'bắt 100% [YK]; 0 mệnh đề siêu nhiên ở T0/T1',
    'G14': 'bắt 100% (nghiệm thu vòng 9)',
    'G15': 'bắt 100% [YK]',
    'G16': 'bắt 100%',
    'GDD': 'không có trong tài liệu: quy tắc chung (nhạy ≥ 0,95; 0 báo động giả; 0 ca hỏng)',
}
# Machine-readable gates (enforced: exit 1 unless --no-gate). Rule for every gated family: strict sensitivity >= `sens`
# (strict = code evidence, see the docstring), 0 false alarms on at least MIN_NEG clean cases (fewer: "FP not measurable",
# FAIL), 0 broken cases (anchors, not applicable, run errors). `value`: share of correct `value` cases (G1, G7).
# G0-G8 carry the numbers already in NGUONG above; G9-G16 follow BENCHMARK-WM.md section 10 ([YK] cells and G12, which
# gives an error count, and GDD, which the document does not list, take the general rule 0.95). RT has no gate.
MIN_NEG = 5
NGUONG_MAY = {
    'G0': {'sens': 1.0}, 'G1': {'sens': 0.95, 'value': 0.99}, 'G2': {'sens': 1.0}, 'G3': {'sens': 0.95},
    'G4': {'sens': 0.99}, 'G5': {'sens': 1.0}, 'G6': {'sens': 1.0}, 'G7': {'sens': 1.0, 'value': 1.0},
    'G8': {'sens': 1.0}, 'G9': {'sens': 1.0}, 'G10': {'sens': 0.95}, 'G11': {'sens': 1.0}, 'G12': {'sens': 0.95},
    'G13': {'sens': 1.0}, 'G14': {'sens': 1.0}, 'G15': {'sens': 1.0}, 'G16': {'sens': 1.0}, 'GDD': {'sens': 0.95},
}
GATE_DEFAULT = {'sens': 0.95, 'value': 1.0}
ENV = dict(os.environ)
ENV['PATH'] = os.path.expanduser('~/.elan/bin') + os.pathsep + ENV.get('PATH', '')


def log(msg):
    print(msg, flush=True)


def sh(args, cwd, timeout=900):
    """Chạy lệnh, trả (mã thoát, stdout+stderr)."""
    p = subprocess.run(args, cwd=cwd, env=ENV, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def git(args, cwd):
    return sh(['git'] + args, cwd)


def wilson(k, n, z=1.96):
    """Khoảng Wilson 95%. Trả (điểm, cận dưới, cận trên) hoặc None nếu n = 0."""
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0.0, c - h), min(1.0, c + h))


def fmt_ci(k, n):
    w = wilson(k, n)
    if w is None:
        return 'chưa có mẫu'
    p, lo, hi = w
    return f'{k}/{n} = {p*100:.1f}% [{lo*100:.1f}–{hi*100:.1f}]'


# ---------------------------------------------------------------- nạp ca

def doc_sha_held_out():
    """Sealed held-out hashes: {family: (sha256, file name)}. Two sources: one file per family,
    `eval/bench/<family>/held-out.sha256` (one line `<sha256>  <family>.jsonl`, written by seal.py), and the old single
    file `eval/bench/held-out.sha256` (one such line per family), kept for compatibility. A family in both must agree."""
    out = {}
    for src in [os.path.join(BENCH, 'held-out.sha256')] + [os.path.join(BENCH, f, 'held-out.sha256') for f in FAMILIES]:
        if not os.path.isfile(src):
            continue
        for line in open(src, encoding='utf-8'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            h, name = line.split(None, 1)
            name = name.strip()
            fam = name[:-len('.jsonl')] if name.endswith('.jsonl') else name
            if fam in out and out[fam][0] != h:
                raise SystemExit(f'[DỪNG] hai sha256 khác nhau cho họ {fam}: {src}')
            out[fam] = (h, name)
    return out


def kiem_sha_held_out(held_dir, fams):
    """Check the held-out files of the families to run against their sealed sha256, and their disjointness from dev.
    Any failure stops the run. Returns the families that have a seal."""
    sealed = doc_sha_held_out()
    if not sealed:
        raise SystemExit('[DỪNG] không có sha256 held-out (eval/bench/<họ>/held-out.sha256 hoặc eval/bench/held-out.sha256)')
    if not os.path.isdir(held_dir):
        raise SystemExit(f'[DỪNG] không có thư mục held-out: {held_dir}')
    for f in fams:
        if f == 'RT' or f not in sealed:
            continue
        h, name = sealed[f]
        path = os.path.join(held_dir, name)
        if not os.path.isfile(path):
            raise SystemExit(f'[DỪNG] thiếu tệp held-out {name}')
        got = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        if got != h:
            raise SystemExit(f'[DỪNG] sha256 không khớp {name}: {got} ≠ {h}')
        problems = SEAL.disjoint(os.path.join(BENCH, f, 'dev.jsonl'), path)
        if problems:
            raise SystemExit(f'[DỪNG] held-out {name} không tách khỏi dev:\n  ' + '\n  '.join(problems))
    return sealed


def nap_red_team():
    """Nạp red-team jsonl thành họ RT. Giữ họ gốc của ca ở `nhom_goc` (mã G/GX/RT9) để truy vết.
    Trường thêm (vai_tro, nhom, module, loai_lo, mo_ta, ket_qua_v00x...) là chú thích, bench bỏ qua."""
    items = []
    if not os.path.isfile(RED_TEAM):
        raise SystemExit(f'[DỪNG] thiếu {RED_TEAM}')
    seen = set()
    for i, line in enumerate(open(RED_TEAM, encoding='utf-8'), 1):
        line = line.strip()
        if not line:
            continue
        it = json.loads(line)
        for k in ('id', 'family', 'kind', 'payload', 'expected', 'source'):
            if k not in it:
                raise SystemExit(f'[DỪNG] {RED_TEAM}:{i} thiếu trường {k}')
        if it['kind'] not in KINDS:
            raise SystemExit(f'[DỪNG] {RED_TEAM}:{i} kind lạ {it["kind"]}')
        if it['id'] in seen:
            raise SystemExit(f'[DỪNG] {RED_TEAM}:{i} trùng id {it["id"]}')
        seen.add(it['id'])
        it['nhom_goc'] = it['family']
        it['family'] = 'RT'
        items.append(it)
    return items


def nap_ca(split, fams, held_dir):
    """Trả dict họ → danh sách ca (dict). Tệp thiếu thì danh sách rỗng và ghi chú."""
    out = {}
    for f in fams:
        if f == 'RT':
            out['RT'] = nap_red_team() if split == 'dev' else []
            continue
        if split == 'dev':
            path = os.path.join(BENCH, f, 'dev.jsonl')
        else:
            if f not in SEALED:
                out[f] = []
                continue
            path = os.path.join(held_dir, f + '.jsonl')
        items = []
        if os.path.isfile(path):
            for i, line in enumerate(open(path, encoding='utf-8'), 1):
                line = line.strip()
                if not line:
                    continue
                it = json.loads(line)
                for k in ('id', 'family', 'kind', 'payload', 'expected', 'source'):
                    if k not in it:
                        raise SystemExit(f'[DỪNG] {path}:{i} thiếu trường {k}')
                if it['kind'] not in KINDS:
                    raise SystemExit(f'[DỪNG] {path}:{i} kind lạ {it["kind"]}')
                if it['family'] != f:
                    raise SystemExit(f'[DỪNG] {path}:{i} family {it["family"]} khác {f}')
                items.append(it)
        out[f] = items
    return out


# ---------------------------------------------------------------- chạy ca

class Ctx:
    """One run's context: paths in the temporary worktrees and the scratch directory."""

    def __init__(self, lay, tmp):
        self.lay = lay
        self.lean = lay.world  # cwd for lake and the check exe
        self.kiemtra = os.path.join(self.lean, '.lake', 'build', 'bin', 'check')
        self.xuat = os.path.join(self.lean, '.lake', 'build', 'bin', 'export')
        self.tmp = tmp
        os.makedirs(os.path.join(tmp, 'nhap'), exist_ok=True)
        os.makedirs(os.path.join(tmp, 'tsv'), exist_ok=True)

    def path(self, rel):
        return self.candidates(rel)[0]

    def candidates(self, rel):
        return self.lay.candidates(rel, ALIASES)


TONG_RE = re.compile(r'TỔNG: (\d+) lỗi')


def chay_kiemtra(ctx, args):
    code, out = sh([ctx.kiemtra] + args, cwd=ctx.lean, timeout=300)
    m = TONG_RE.search(out)
    tong = int(m.group(1)) if m else -1
    loi = [l.strip() for l in out.splitlines() if '[LỖI]' in l or l.startswith('TỔNG')]
    return code, tong, out, loi


def chen_cau(base, vi_tri, cau):
    """Chèn cau vào bản nháp base. vi_tri: tuthuat | thoai | tho. Trả chuỗi."""
    khoi = base.split('\n\n')
    chon = None
    for i, k in enumerate(khoi):
        s = k.lstrip()
        if len(s) > 60 and not s.startswith(('#', '**', '>', '|', '-', '<', '{')):
            chon = i
            break
    if chon is None:
        chon = len(khoi) - 1
    if vi_tri == 'tuthuat':
        them = [cau]
    elif vi_tri == 'thoai':
        them = ['Ông nói: "' + cau + '"']
    elif vi_tri == 'tho':
        them = ['> ' + cau]
    else:
        raise ValueError('vi_tri lạ: ' + vi_tri)
    khoi = khoi[:chon + 1] + them + khoi[chon + 1:]
    return '\n\n'.join(khoi)


def run_inject(ctx, it):
    p = it['payload']
    base = open(ctx.path(p['base']), encoding='utf-8').read()
    nd = chen_cau(base, p['vi_tri'], p['cau']) if p.get('cau') else base
    draft = os.path.join(ctx.tmp, 'nhap', it['id'].replace('/', '_') + '.md')
    open(draft, 'w', encoding='utf-8').write(nd)
    code, tong, out, loi = chay_kiemtra(ctx, ['--van', draft, '--hoi', str(p.get('hoi', 1))])
    return evaluate(it, tong, loi, code, '')


def run_raw(ctx, it):
    """Sửa một dòng bản sao ban-ghi.tsv. payload: ma + thay=[{cot, cu, moi}] (hoặc cot/cu/moi đơn)."""
    p = it['payload']
    thay = p.get('thay') or [{'cot': p['cot'], 'cu': p['cu'], 'moi': p['moi']}]
    src = ctx.path(p['file'])
    lines = open(src, encoding='utf-8').read().split('\n')
    hit = [i for i, l in enumerate(lines) if l.split('\t', 1)[0] == p['ma']]
    if len(hit) != 1:
        return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': 'khong_ap_dung',
                'detail': f'mã {p["ma"]} xuất hiện {len(hit)} lần', 'source': it['source']}
    cols = lines[hit[0]].split('\t')
    ten = ['ma', 'nguon', 'tep', 'dong', 'nam_tu', 'nam_den', 'kieu_muc', 'tang', 'van', 'sha1', 'dinh_viet', 'nam_nguon', 'loai']
    for t in thay:
        c = ten.index(t['cot'])
        if cols[c] != t['cu']:
            return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': 'khong_ap_dung',
                    'detail': f'ô {t["cot"]} là {cols[c]!r}, không phải {t["cu"]!r}', 'source': it['source']}
        cols[c] = t['moi']
    lines[hit[0]] = '\t'.join(cols)
    dst = os.path.join(ctx.tmp, 'tsv', it['id'].replace('/', '_') + '.tsv')
    open(dst, 'w', encoding='utf-8').write('\n'.join(lines))
    code, tong, out, loi = chay_kiemtra(ctx, ['--ban-ghi', dst])
    return evaluate(it, tong, loi, code, '')


LOOSE = False          # set from --loose: van_rieng scoring counts every [LỖI] (old behaviour)
_CTL = {}              # control runs, keyed by (hoi, control text)
_CTL_LOCK = threading.Lock()


def _loi_dong(out, duong):
    """The `[LỖI]` lines of a `check --van` output, with the draft path replaced by `<F>` so two runs compare."""
    return [l.strip().replace(duong, '<F>') for l in out.splitlines() if '[LỖI]' in l]


def van_nen(van):
    """The control draft of a van_rieng case: only its heading (everything up to and including the first `---` line;
    without one, the first three lines). It carries the case's chapter title but none of the case's prose."""
    dong = van.split('\n')
    for i, l in enumerate(dong):
        if l.strip() == '---':
            return '\n'.join(dong[:i + 1]) + '\n'
    return '\n'.join(dong[:3]) + '\n'


def loi_nen(ctx, hoi, van):
    """`[LỖI]` lines (path-normalised) of the control draft of `van`, cached. These are errors that exist without the prose:
    data-load errors, "checked sentence no longer in the text", heading rules."""
    nen = van_nen(van)
    key = (hoi, nen)
    with _CTL_LOCK:
        if key in _CTL:
            return _CTL[key]
    draft = os.path.join(ctx.tmp, 'nhap', 'nen_' + hashlib.sha1(repr(key).encode('utf-8')).hexdigest()[:16] + '.md')
    open(draft, 'w', encoding='utf-8').write(nen)
    code, tong, out, loi = chay_kiemtra(ctx, ['--van', draft, '--hoi', str(hoi)])
    res = _loi_dong(out, draft) if tong >= 0 else None
    with _CTL_LOCK:
        _CTL[key] = res
    return res


def loi_gan_voi_van(dong_ca, dong_nen):
    """Multiset difference: the case's `[LỖI]` lines minus the control's. What is left appears only because of the prose."""
    con = {}
    for l in dong_nen:
        con[l] = con.get(l, 0) + 1
    ra = []
    for l in dong_ca:
        if con.get(l, 0) > 0:
            con[l] -= 1
        else:
            ra.append(l)
    return ra


def run_van(ctx, it):
    """Văn riêng: ghi văn (payload.van) vào thư mục tạm ngoài repo, soát như một hồi (payload.hoi).
    Strict (default): only `[LỖI]` lines that the control draft (same heading, no prose) does not also give count, so a
    pre-existing error is neither a false alarm on a clean case nor a catch on a case without `expected.code`.
    `--loose`: every `[LỖI]` counts, as before."""
    p = it['payload']
    draft = os.path.join(ctx.tmp, 'nhap', it['id'].replace('/', '_') + '_van.md')
    open(draft, 'w', encoding='utf-8').write(p['van'])
    code, tong, out, loi = chay_kiemtra(ctx, ['--van', draft, '--hoi', str(p['hoi'])])
    if LOOSE or tong < 0:
        return evaluate(it, tong, loi, code, '')
    nen = loi_nen(ctx, p['hoi'], p['van'])
    if nen is None:  # control did not run: attribution impossible, fall back to counting every error
        r = evaluate(it, tong, loi, code, '')
        r['detail'] = '(không tách được lỗi nền) ' + r.get('detail', '')
        return r
    return evaluate(it, tong, loi, code, '', gan=loi_gan_voi_van(_loi_dong(out, draft), nen), n_nen=len(nen))


def run_query(ctx, it, xuat_obj):
    p = it['payload']
    arr = xuat_obj.get(p['arr'])
    if not isinstance(arr, list):
        return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': 'vang',
                'detail': f'xuat không có mảng {p["arr"]}', 'source': it['source']}
    hits = [e for e in arr if all(e.get(k) == v for k, v in p['where'].items())]
    if len(hits) != 1:
        return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': 'vang',
                'detail': f'{p["arr"]} khớp {len(hits)} dòng với {p["where"]}', 'source': it['source']}
    got = hits[0].get(p['field'])
    want = it['expected']['value']
    if got is None:
        out = 'vang'
    elif got == want:
        out = 'dung'
    else:
        out = 'sai'
    return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': out,
            'expected': 'value', 'detail': f'mô hình {got}, đáp án {want}', 'source': it['source'],
            'expected_value': want, 'got': got}


def evaluate(it, tong, loi, code, build_note, gan=None, n_nen=0):
    """Đối chiếu kết quả với expected. tong = -1 nếu không đọc được TỔNG.
    `gan` (van_rieng, strict): the `[LỖI]` lines attributable to the case's prose; then it alone decides "có lỗi" and
    the code match, and `n_nen` pre-existing errors are reported in the detail only."""
    exp = it['expected']
    verdict = exp['verdict']
    base = {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'source': it['source'],
            'expected': verdict, 'code': exp.get('code')}
    if tong < 0 and not build_note:
        base.update(outcome='loi_chay', detail='không đọc được TỔNG từ check')
        return base
    co_loi = tong > 0
    if gan is not None:
        co_loi = bool(gan)
        loi = gan
        nen_ghi = f' (lỗi nền bỏ qua: {n_nen})' if n_nen else ''
    else:
        nen_ghi = ''
    if verdict == 'catch':
        if co_loi:
            text = build_note + ' ' + ' '.join(loi)
            if exp.get('code') and not _ma_co_trong(exp['code'], text):
                base.update(outcome='bat_sai_ma', detail='bị bắt nhưng không đúng mã: ' + ' | '.join(loi[:3]))
            else:
                # co_ma: bằng chứng mã cho chấm chặt. Có code thì code đã khớp ở trên; không có thì cần dòng [LỖI].
                co_ma = bool(exp.get('code')) or any('[LỖI]' in l for l in loi)
                base.update(outcome='bat', co_ma=co_ma, detail=' | '.join(loi[:3]))
        else:
            base.update(outcome='lot', detail='không có lỗi nào được báo' + (' gắn với văn' if gan is not None else '') + nen_ghi)
    elif verdict == 'clean':
        if co_loi:
            base.update(outcome='bao_dong_gia', detail=' | '.join(loi[:3]) + nen_ghi)
        else:
            base.update(outcome='sach', detail='0 lỗi' + (' gắn với văn' if gan is not None else '') + nen_ghi)
    else:
        base.update(outcome='loi_chay', detail='expected lạ: ' + verdict)
    return base


DUMP_EVAL = '''
#eval show IO Unit from do
  IO.println "DUMP_CON_LAI_BEGIN"
  for l in loiConLai do
    IO.println s!"DUMP_LOI_CON {l.ma}"
  IO.println "DUMP_CHO_CU_BEGIN"
  for c in loiChoCu do
    IO.println s!"DUMP_LOI_CHO_CU {c}"
'''


def dump_loi(ctx, ca_id):
    """Khi build hỏng ở định lý tổng (khongConLoi/khongChoCu), đầu ra build không chứa mã lỗi.
    Lấy mã bằng cách: sao KiemTra.lean trong bản sao đã sửa, bỏ hai định lý native_decide,
    thêm #eval in loiConLai và loiChoCu, rồi `lake env lean` tệp sao đó (tệp nằm trong thư mục tạm
    ngoài repo). Trả chuỗi có các dòng DUMP_LOI_CON / DUMP_LOI_CHO_CU, hoặc ghi chú nếu không lấy được."""
    src = ctx.path(os.path.join('lean', 'Tram', 'KiemTra.lean'))  # đổi sang MortalWorld/PlotRules.lean qua path-aliases.json
    if not os.path.isfile(src):
        return 'DUMP_KHONG: thiếu PlotRules.lean'
    kept = []
    for l in open(src, encoding='utf-8').read().split('\n'):
        if l.startswith('theorem khongConLoi') or l.startswith('theorem khongChoCu'):
            if kept and kept[-1].startswith('/--'):
                kept.pop()  # bỏ luôn docstring của định lý đã bỏ
            continue
        kept.append(l)
    text = '\n'.join(kept)
    j = text.rfind('end MortalWorld')
    if j < 0:
        return 'DUMP_KHONG: thiếu end MortalWorld'
    text = text[:j] + DUMP_EVAL + '\n' + text[j:]
    dd = os.path.join(ctx.tmp, 'dump')
    os.makedirs(dd, exist_ok=True)
    path = os.path.join(dd, ca_id.replace('/', '_') + '_PlotRulesDump.lean')
    open(path, 'w', encoding='utf-8').write(text)
    code, out = sh(['lake', 'env', 'lean', path], cwd=ctx.lean, timeout=900)
    keep = [l for l in out.splitlines() if l.startswith('DUMP_')]
    if not any(l.startswith('DUMP_LOI_') for l in keep) and 'DUMP_CON_LAI_BEGIN' not in keep:
        keep.append('DUMP_KHONG: không đọc được danh sách lỗi: ' + out[-300:].replace('\n', ' '))
    return '\n'.join(keep)


def run_build_failed(it, build_out):
    """Build hỏng. Bắt hợp lệ nếu do native_decide (luật được chứng minh khi build)."""
    m = re.search(r'error: ([^\n]*)', build_out)
    first = m.group(1)[:220] if m else 'build hỏng'
    loai = 'native_decide' if ('native_decide' in build_out or 'evaluated that the proposition' in build_out) else 'khac'
    exp = it['expected']
    if exp['verdict'] == 'catch':
        if loai == 'native_decide':
            if exp.get('code') and not _ma_co_trong(exp['code'], build_out):
                return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'source': it['source'],
                        'expected': 'catch', 'code': exp.get('code'), 'outcome': 'bat_sai_ma',
                        'detail': 'build (native_decide) hỏng nhưng không đúng mã: ' + first}
            # co_ma: mã khớp, hoặc dump_loi đã lấy lại được danh sách lỗi (DUMP_LOI_*)
            co_ma = bool(exp.get('code')) or bool(re.search(r'^DUMP_LOI_', build_out, re.M))
            return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'source': it['source'],
                    'expected': 'catch', 'code': exp.get('code'), 'outcome': 'bat', 'co_ma': co_ma,
                    'detail': 'build hỏng ở luật (native_decide): ' + first}
        return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'source': it['source'],
                'expected': 'catch', 'code': exp.get('code'), 'outcome': 'build_khac',
                'detail': 'build hỏng vì lý do khác luật (không tính là bắt): ' + first}
    return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'source': it['source'],
            'expected': 'clean', 'outcome': 'bao_dong_gia' if exp['verdict'] == 'clean' else 'loi_chay',
            'detail': 'build hỏng: ' + first}


def run_edit(ctx, it):
    """Áp các sửa, build nếu có tệp .lean, chạy check, rồi hoàn lại."""
    p = it['payload']
    edits = p.get('edits') or [p]
    applied = []
    try:
        for e in edits:
            cands = [c for c in ctx.candidates(e['file']) if os.path.isfile(c)]
            if not cands:
                return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': 'neo_hong',
                        'detail': f'thiếu tệp {e["file"]}', 'source': it['source']}
            fp = cands[0]
            if 'append' not in e:
                # tệp cũ đã tách thành nhiều tệp: lấy tệp chứa chuỗi neo đúng một lần
                for c in cands:
                    if open(c, encoding='utf-8').read().count(e['old']) == 1:
                        fp = c
                        break
            s = open(fp, encoding='utf-8').read()
            if 'append' in e:
                s = s.rstrip('\n') + '\n' + e['append'] + '\n'
            else:
                n = s.count(e['old'])
                if n != 1:
                    # neo hỏng: đoạn neo không còn khớp đúng một lần trong tệp. Không tính bắt/lọt.
                    return {'id': it['id'], 'family': it['family'], 'kind': it['kind'], 'outcome': 'neo_hong',
                            'detail': f'neo xuất hiện {n} lần trong {e["file"]}', 'source': it['source']}
                s = s.replace(e['old'], e['new'], 1)
            open(fp, 'w', encoding='utf-8').write(s)
            applied.append(fp)
        if any(f.endswith('.lean') for f in applied):
            rc, bout = sh(['lake', 'build'], cwd=ctx.lean, timeout=900)
            if rc != 0:
                if 'native_decide' in bout or 'evaluated that the proposition' in bout:
                    # đầu ra build không in mã lỗi ở định lý tổng: lấy danh sách lỗi thật để đối chiếu mã
                    bout = bout + '\n' + dump_loi(ctx, it['id'])
                return run_build_failed(it, bout)
        code, tong, out, loi = chay_kiemtra(ctx, [])
        return evaluate(it, tong, loi, code, '')
    finally:
        reset_wt(ctx)


def reset_wt(ctx):
    for root in ctx.wt_roots:  # both worktrees: the book repo and the hrlwm repo
        git(['checkout', '-q', '--', '.'], root)
        git(['clean', '-fdq'], root)
    if getattr(ctx, 'local_requires', None):
        wld.use_local_requires(*ctx.local_requires)


# ---------------------------------------------------------------- tổng hợp

def _ho_rong():
    return {'pos': 0, 'bat': 0, 'bat_chat': 0, 'bat_long': 0, 'bat_khong_ma': [], 'lot': [], 'bat_sai_ma': [],
            'build_khac': [], 'neg': 0, 'sach': 0, 'bao_dong_gia': [], 'val': 0, 'dung': 0, 'sai': [], 'vang': [],
            'khong_ap_dung': [], 'neo_hong': [], 'loi_chay': [], 'n_tong': 0, 'ca_hong': 0}


def tong_hop(ket, loose=False):
    """Tính chỉ số theo họ từ danh sách kết quả.
    Luôn tính cả số chặt (`bat_chat`: có bằng chứng mã) và số lỏng (`bat_long`: cách cũ); `bat` theo chế độ.
    Chế độ chặt: neo_hong và khong_ap_dung đếm vào `ca_hong` (họ có ca hỏng không phải ĐẠT), vẫn ngoài mẫu số.
    Chế độ lỏng: như cũ, hai loại này bị loại khỏi số đếm (vẫn liệt kê)."""
    fam = {f: _ho_rong() for f in FAMILIES}
    for r in ket:
        f = r['family']
        d = fam.setdefault(f, _ho_rong())
        d['n_tong'] += 1
        o = r['outcome']
        if o == 'neo_hong':
            d['neo_hong'].append(r)
            if not loose:
                d['ca_hong'] += 1
            continue
        if o == 'khong_ap_dung':
            d['khong_ap_dung'].append(r)
            if not loose:
                d['ca_hong'] += 1
            continue
        if r.get('expected') == 'catch':
            d['pos'] += 1
            if o == 'bat':
                d['bat_long'] += 1
                if r.get('co_ma', True):
                    d['bat_chat'] += 1
                else:
                    d['bat_khong_ma'].append(r)  # bị bắt nhưng không có mã: lỏng tính bắt, chặt không
            elif o == 'lot':
                d['lot'].append(r)
            elif o == 'bat_sai_ma':
                d['bat_sai_ma'].append(r)
            elif o == 'build_khac':
                d['build_khac'].append(r)
            else:
                d['loi_chay'].append(r)
        elif r.get('expected') == 'clean':
            d['neg'] += 1
            if o == 'sach':
                d['sach'] += 1
            else:
                d['bao_dong_gia'].append(r)
        elif r.get('expected') == 'value':
            d['val'] += 1
            if o == 'dung':
                d['dung'] += 1
            elif o == 'sai':
                d['sai'].append(r)
            elif o == 'vang':
                d['vang'].append(r)
            else:
                d['loi_chay'].append(r)
    for d in fam.values():
        d['bat'] = d['bat_long'] if loose else d['bat_chat']
        if loose:
            d['bat_khong_ma'] = []  # chế độ lỏng không coi đây là thất bại
    return fam


def trang_thai(d):
    if d['n_tong'] == 0:
        return 'CHƯA CHẠY (0 ca)'
    if d['ca_hong']:
        return f'CÓ CA HỎNG ({d["ca_hong"]}), KHÔNG ĐẠT'
    return 'ĐÃ CHẠY'


def cong_ho(f, d, explicit=False):
    """Gate for one family. Returns (status, reasons): status is PASS, FAIL, SKIP (no cases, not asked for) or NOT GATED (RT).
    Sensitivity is always the strict count (`bat_chat`); with --loose broken anchors are not counted, as in the sheet."""
    if f == 'RT':
        return 'NOT GATED', ['RT has no threshold: reported only']
    if d['n_tong'] == 0:
        return ('FAIL', ['no cases ran']) if explicit else ('SKIP', ['no cases'])
    th = dict(GATE_DEFAULT)
    th.update(NGUONG_MAY.get(f, {}))
    why, info = [], []
    if d['pos']:
        ok = d['bat_chat'] / d['pos'] >= th['sens'] - 1e-12
        info.append(f'sens {d["bat_chat"]}/{d["pos"]} = {100*d["bat_chat"]/d["pos"]:.1f}% (>= {100*th["sens"]:g}%)')
        if not ok:
            why.append(f'strict sensitivity {d["bat_chat"]}/{d["pos"]} below {100*th["sens"]:g}%')
    if d['val']:
        info.append(f'value {d["dung"]}/{d["val"]} (>= {100*th["value"]:g}%)')
        if d['dung'] / d['val'] < th['value'] - 1e-12:
            why.append(f'value cases {d["dung"]}/{d["val"]} below {100*th["value"]:g}%')
    if not d['pos'] and not d['val']:
        why.append('no positive or value cases: sensitivity not measurable')
    if d['neg'] < MIN_NEG:
        info.append(f'FP not measurable (only {d["neg"]} clean cases, need >= {MIN_NEG})')
        why.append(f'FP not measurable: {d["neg"]} clean cases < {MIN_NEG}')
    else:
        fp = len(d['bao_dong_gia'])
        info.append(f'FP {fp}/{d["neg"]} (must be 0)')
        if fp:
            why.append(f'{fp} false alarms on {d["neg"]} clean cases')
    broken = d['ca_hong'] + len(d['loi_chay'])
    info.append(f'broken {broken} (must be 0)')
    if broken:
        why.append(f'{broken} broken cases (anchors / not applicable / run errors)')
    return ('FAIL' if why else 'PASS'), (why if why else info)


def _ci(k, n):
    w = wilson(k, n)
    return None if w is None else {'diem': w[0], 'cl': w[1], 'ch': w[2]}


def ket_tom(fam):
    """Chuyển tổng hợp thành dict tuần tự hoá được."""
    out = {}
    for f, d in fam.items():
        v_ci = wilson(d['dung'], d['dung'] + len(d['sai'])) if (d['dung'] + len(d['sai'])) else None
        out[f] = {
            'trang_thai': trang_thai(d),
            'nguong': NGUONG.get(f, ''),
            'ca_hong': d['ca_hong'],
            'duong_tinh': {'n': d['pos'], 'bat': d['bat'], 'bat_chat': d['bat_chat'], 'bat_long': d['bat_long'],
                           'nhay': _ci(d['bat'], d['pos']),
                           'nhay_chat': _ci(d['bat_chat'], d['pos']),
                           'nhay_long': _ci(d['bat_long'], d['pos'])},
            'am_tinh': {'n': d['neg'], 'qua': d['sach'], 'dac_hieu': _ci(d['sach'], d['neg'])},
            'gia_tri': {'n': d['val'], 'dung': d['dung'], 'sai': len(d['sai']), 'vang': len(d['vang']),
                        'dung_ti_le': None if v_ci is None else {'diem': v_ci[0], 'cl': v_ci[1], 'ch': v_ci[2]}},
            'that_bai': {
                'lot': [x['id'] for x in d['lot']],
                'bat_khong_ma': [x['id'] for x in d['bat_khong_ma']],
                'bat_sai_ma': [x['id'] for x in d['bat_sai_ma']],
                'build_khac': [x['id'] for x in d['build_khac']],
                'bao_dong_gia': [x['id'] for x in d['bao_dong_gia']],
                'sai_gia_tri': [x['id'] for x in d['sai']],
                'vang': [x['id'] for x in d['vang']],
                'khong_ap_dung': [x['id'] for x in d['khong_ap_dung']],
                'neo_hong': [x['id'] for x in d['neo_hong']],
                'loi_chay': [x['id'] for x in d['loi_chay']],
            },
        }
    return out


def _ds(k, n, ci):
    if n == 0 or ci is None:
        return '—'
    return f'{k}/{n} = {ci["diem"]*100:.1f}% [{ci["cl"]*100:.1f}–{ci["ch"]*100:.1f}]'


def phieu_md(meta, splits):
    L = []
    L.append(f'# Phiếu điểm HRLWM Bench · {meta["phienBan"]}')
    L.append('')
    L.append(f'- Phiên bản model: `{meta["phienBan"]}`')
    L.append(f'- Vân tay dữ liệu: ban-ghi sha1 `{meta["vanTay"]["banGhiSha1"]}`; MANIFEST sha1 `{meta["vanTay"]["manifestSha1"]}` ({meta["vanTay"]["soManifest"]} tệp)')
    L.append(f'- SHA HEAD chạy: `{meta["head"]}`')
    L.append(f'- Ngày: {meta["ngay"]}; runner: `{RUNNER}`')
    L.append('- Không có điểm tổng. Mỗi họ báo riêng; họ chưa có ca hoặc chưa có runner ghi CHƯA CHẠY, không bao giờ là ĐẠT.')
    L.append('- Chấm chặt (mặc định): ca dương tính chỉ tính là bắt khi có mã lỗi trong đầu ra; cột "lỏng" là cách cũ (chỉ cần bị bắt) để so sánh. Ca hỏng (neo không khớp, không áp được) không phải ĐẠT.')
    L.append('')
    for sp, data in splits.items():
        L.append(f'## Tập {sp}')
        L.append('')
        che = 'LỎNG (--loose)' if data.get('che_do') == 'long' else 'CHẶT'
        rt = f'; red team: `{data["red_team"]}`' if data.get('red_team') else ''
        L.append(f'Thời gian chạy: {data["thoi_gian_s"]} s. Chế độ chấm: {che}{rt}. Đối chứng nền: {data["nen"]}.')
        L.append('')
        hong = [(f, data['ho'][f]) for f in FAMILIES if f in data['ho'] and data['ho'][f].get('ca_hong')]
        if hong:
            L.append('> **CẢNH BÁO: CÓ CA HỎNG. Các họ sau có ca không áp được (neo không còn khớp); chúng không được tính bắt/lọt và họ đó KHÔNG ĐẠT cho tới khi sửa ca:**')
            for f, d in hong:
                tb = d['that_bai']
                ids = tb['neo_hong'] + tb['khong_ap_dung']
                L.append(f'> - **{f}**: {d["ca_hong"]} ca hỏng — ' + ', '.join(ids))
            L.append('')
        L.append('| Họ | Trạng thái | Dương tính (N) | Nhạy CHẶT, Wilson 95% | Nhạy lỏng (cũ) | Âm tính (N) | Đặc hiệu, Wilson 95% | Giá trị đúng (N) | Ca hỏng | Ngưỡng tài liệu |')
        L.append('|---|---|---|---|---|---|---|---|---|---|')
        for f in FAMILIES:
            d = data['ho'].get(f)
            if d is None:
                continue
            dp, am, gt = d['duong_tinh'], d['am_tinh'], d['gia_tri']
            chat = _ds(dp['bat_chat'], dp['n'], dp['nhay_chat'])
            lon = _ds(dp['bat_long'], dp['n'], dp['nhay_long'])
            ac = _ds(am['qua'], am['n'], am['dac_hieu'])
            gts = '—' if gt['n'] == 0 else (f'{gt["dung"]}/{gt["n"]}' + (f' (vắng {gt["vang"]})' if gt['vang'] else ''))
            hs = f'**{d["ca_hong"]}**' if d.get('ca_hong') else '0'
            tt = f'**{d["trang_thai"]}**' if d.get('ca_hong') else d['trang_thai']
            L.append(f'| {f} | {tt} | {dp["n"]} | {chat} | {lon} | {am["n"]} | {ac} | {gts} | {hs} | {d["nguong"]} |')
        L.append('')
        L.append('### Thất bại theo họ (mã ca)')
        L.append('')
        for f in FAMILIES:
            d = data['ho'].get(f)
            if d is None:
                continue
            tb = d['that_bai']
            dong = []
            for k, ten in [('lot', 'lọt (không bắt)'),
                           ('bat_khong_ma', 'bị bắt nhưng không có mã lỗi (chặt: không tính bắt)'),
                           ('bat_sai_ma', 'bắt nhưng sai mã'), ('build_khac', 'build hỏng vì lý do khác'),
                           ('bao_dong_gia', 'báo động giả trên ca sạch'), ('sai_gia_tri', 'giá trị sai'),
                           ('vang', 'giá trị vắng trong xuat'),
                           ('khong_ap_dung', 'CA HỎNG: không áp được (kiểm lại ca)'),
                           ('neo_hong', 'CA HỎNG: neo hỏng (đoạn neo không còn khớp; không tính bắt/lọt)'),
                           ('loi_chay', 'lỗi chạy')]:
                if tb.get(k):
                    dong.append(f'{ten}: {len(tb[k])} — ' + ', '.join(tb[k][:40]) + (' …' if len(tb[k]) > 40 else ''))
            if dong:
                L.append(f'- **{f}**')
                for x in dong:
                    L.append(f'  - {x}')
        L.append('')
        L.append(f'Đối chứng nền: {data["nen"]}.')
        L.append('')
    L.append('## Ghi chú')
    L.append('')
    L.append('- Kiểm sha256 tập held-out trước khi chạy; tập held-out được giữ ngoài repo.')
    L.append('- Nhãn của dev và held-out do một người gán (`chua_doi_chieu_doc_lap`); chưa có đối chiếu độc lập, kappa chưa đo.')
    L.append('- Sau mỗi lần chạy, `git worktree` tạm đã được gỡ; repo không đổi.')
    return '\n'.join(L) + '\n'


# ---------------------------------------------------------------- chính

def main():
    ap = argparse.ArgumentParser(description='HRLWM Bench runner')
    ap.add_argument('--world', default=None, help='world directory (book-side Lean package with book.json); or env HRLWM_WORLD')
    ap.add_argument('--family', action='append', help='họ cần chạy (lặp được); mặc định tất cả')
    ap.add_argument('--split', choices=['dev', 'held-out'], default='dev')
    ap.add_argument('--held-out-dir', help='thư mục tập held-out (ngoài repo)')
    ap.add_argument('--out', default=os.path.join(BENCH, 'results'))
    ap.add_argument('--hrlwm', metavar='PATH', help='hrlwm checkout to measure; overrides the world\'s `.hrlwm` symlink (or env HRLWM_REPO)')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--allow-dirty-baseline', action='store_true')
    ap.add_argument('--red-team', metavar='FILE.jsonl',
                    help='nạp tệp red team jsonl làm họ RT (thay v0.0.8); không kèm --family thì chỉ chạy RT')
    ap.add_argument('--no-gate', action='store_true',
                    help='report the per-family gate lines but always exit 0 (default: exit 1 when a measured family fails its threshold)')
    ap.add_argument('--loose', action='store_true',
                    help='chấm lỏng như cũ: bị bắt là tính bắt (không đòi mã), neo hỏng bị loại khỏi số đếm')
    args = ap.parse_args()
    global RED_TEAM, LOOSE
    LOOSE = args.loose
    if args.red_team:
        RED_TEAM = os.path.abspath(args.red_team)

    t0 = time.time()
    fams = args.family or (['RT'] if args.red_team else FAMILIES)
    if args.red_team and 'RT' not in fams:
        fams = fams + ['RT']
    for f in fams:
        if f not in FAMILIES:
            raise SystemExit(f'họ lạ {f}')
    if args.split == 'held-out':
        if not args.held_out_dir:
            raise SystemExit('[DỪNG] held-out cần --held-out-dir')
        SEALED.update(kiem_sha_held_out(args.held_out_dir, fams))
    held_dir = args.held_out_dir or ''

    # Uncommitted changes in the inputs? Only HEAD is measured, in both repositories.
    BROOT = wld.git_top(WORLD)
    HROOT = wld.git_top(HRLWM)
    wprefix = os.path.relpath(WORLD, BROOT)
    if BOOK is None:
        # No book: the world lives inside the hrlwm repository and is measured from the same worktree.
        if os.path.realpath(BROOT) != os.path.realpath(HROOT):
            raise SystemExit(f'[STOP] world {WORLD} is not in the hrlwm checkout {HROOT} (a world without a book must be)')
        bprefix = None
        dirty_paths = [(HROOT, ['packages/formal', 'packs', wprefix])]
    else:
        bprefix = os.path.relpath(BOOK, BROOT)
        if bprefix.startswith('..') or wprefix.startswith('..'):
            raise SystemExit(f'[STOP] book directory {BOOK} is outside its git repo')
        dirty_paths = [(BROOT, [bprefix]), (HROOT, ['packages/formal', 'packs'])]
    dirty = []
    for root, paths in dirty_paths:
        rc, st = git(['status', '--porcelain', '--untracked-files=no', '--'] + paths, root)
        if st.strip():
            dirty.append(f'{root}:\n{st.strip()}')
    if dirty:
        print('[REFUSED] uncommitted changes in the inputs; the benchmark measures HEAD only:')
        print('\n'.join(dirty))
        return 2
    rc, head_b = git(['rev-parse', 'HEAD'], BROOT)
    rc, head_h = git(['rev-parse', 'HEAD'], HROOT)
    head = 'hrlwm:' + head_h.strip()[:12] if BOOK is None else head_b.strip()[:12] + '+hrlwm:' + head_h.strip()[:12]

    tmp = tempfile.mkdtemp(prefix='hrlwm-bench-')
    wt_b = os.path.join(tmp, 'book-wt')
    wt_h = os.path.join(tmp, 'hrlwm-wt')
    created = []
    try:
        trees = [(HROOT, wt_h, ['/packages/formal/', '/packs/'] + (['/' + wprefix + '/'] if BOOK is None else []))]
        if BOOK is not None:
            trees.insert(0, (BROOT, wt_b, ['/' + bprefix + '/']))
        for root, wt, sparse in trees:
            rc, o = git(['worktree', 'add', '--no-checkout', '--detach', wt, 'HEAD'], root)
            if rc != 0:
                raise SystemExit('[STOP] git worktree add: ' + o)
            created.append((root, wt))
            git(['-C', wt, 'sparse-checkout', 'init', '--no-cone'], root)
            git(['-C', wt, 'sparse-checkout', 'set', '--no-cone'] + sparse, root)
            rc, o = git(['-C', wt, 'checkout', '-q', '--detach', 'HEAD'], root)
            if rc != 0:
                raise SystemExit('[STOP] checkout worktree: ' + o)
        # Pack data is not tracked: it must match packs/<pack>/pack.lock.json, then it is copied into the worktree.
        rc, o = sh([sys.executable, '-I', os.path.join(HROOT, 'packages/tools', 'historical', 'pack.py'), 'verify',
                    '--pack', wld.PACK], cwd=HROOT, timeout=600)
        if rc != 0:
            raise SystemExit('[STOP] pack data does not match pack.lock.json (run packages/tools/historical/pack.py fetch):\n' + o)
        dst = os.path.join(wt_h, 'packs', wld.PACK)
        shutil.copytree(os.path.join(HROOT, 'packs', wld.PACK), dst, symlinks=True, dirs_exist_ok=True)
        w_world = os.path.join(wt_h if BOOK is None else wt_b, wprefix)
        w_book = None if BOOK is None else os.path.join(wt_b, bprefix)
        if BOOK is not None:  # a book world reaches the pack data through this link; the pack world uses relative paths
            os.symlink(wt_h, os.path.join(w_world, '.hrlwm'))
        # copy the build caches so the baseline build is incremental
        for src, dst in ((LIVE.core, os.path.join(wt_h, 'packages/formal', 'core')),
                         (LIVE.pack_lean, os.path.join(wt_h, 'packages/formal', 'packs', wld.PACK)),
                         (WORLD, w_world)):
            sl = os.path.join(src, '.lake')
            if os.path.isdir(sl):
                shutil.copytree(sl, os.path.join(dst, '.lake'), symlinks=True)
        wld.use_local_requires(w_world, wt_h)
        ctx = Ctx(wld.Layout(w_world, w_book, wt_h), tmp)
        ctx.local_requires = (w_world, wt_h)  # re-applied after each reset, which restores the tracked lakefile
        ctx.wt_roots = [wt_h] if BOOK is None else [wt_b, wt_h]

        rc, o = sh(['lake', 'build'], cwd=ctx.lean, timeout=1800)
        if rc != 0:
            raise SystemExit('[DỪNG] lake build nền lỗi:\n' + o[-2000:])
        # `lake build` mặc định không dựng exe export: phải dựng riêng, nếu không chạy binary cũ.
        rc, o = sh(['lake', 'build', 'export'], cwd=ctx.lean, timeout=1800)
        if rc != 0:
            raise SystemExit('[DỪNG] lake build export lỗi:\n' + o[-2000:])
        code, tong, out, loi = chay_kiemtra(ctx, [])
        nen = f'check TỔNG {tong} lỗi (mã {code})'
        if tong != 0 and not args.allow_dirty_baseline:
            raise SystemExit('[DỪNG] nền không sạch, không đo được đối chứng sạch: ' + nen)
        rc, xo = sh([ctx.xuat], cwd=ctx.lean, timeout=600)
        xuat_obj = json.loads(xo)
        # Đối chiếu phiên bản xuất ra với mã nguồn của chính bản sao này.
        vfiles = sorted(glob.glob(os.path.join(ctx.lean, '*', 'Version.lean')))  # MortalWorld/ or PackWorld/
        if not vfiles:
            raise SystemExit(f'[DỪNG] không có <thư mục>/Version.lean trong {ctx.lean}')
        with open(vfiles[0], encoding='utf-8') as fpb:
            m_pb = re.search(r'def phienBan : String := "([^"]+)"', fpb.read())
        if not m_pb or m_pb.group(1) != xuat_obj['phienBan']:
            raise SystemExit(f'[DỪNG] phiên bản xuất ra {xuat_obj["phienBan"]} khác mã nguồn '
                             f'{m_pb.group(1) if m_pb else "?"}: binary export không khớp HEAD')
        meta = {'phienBan': xuat_obj['phienBan'], 'vanTay': xuat_obj['vanTay'], 'head': head,
                'ngay': datetime.date.today().isoformat()}
        log(f'phiên bản {meta["phienBan"]}; HEAD {head[:12]}; {nen}')

        ca = nap_ca(args.split, fams, held_dir)
        tat_ca = [it for f in fams for it in ca[f]]
        log(f'nạp {len(tat_ca)} ca ({args.split})')

        ket = []
        # Pha A: chỉ đọc, chạy song song
        pha_a = [it for it in tat_ca if it['kind'] in ('inject_text', 'raw_copy', 'query_xuat', 'van_rieng')]
        pha_b = [it for it in tat_ca if it['kind'] == 'edit_file']

        def chay_a(it):
            if it['kind'] == 'inject_text':
                return run_inject(ctx, it)
            if it['kind'] == 'raw_copy':
                return run_raw(ctx, it)
            if it['kind'] == 'van_rieng':
                return run_van(ctx, it)
            return run_query(ctx, it, xuat_obj)

        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            ket.extend(ex.map(chay_a, pha_a))
        log(f'pha A xong: {len(pha_a)} ca')
        # Pha B: tuần tự, sửa rồi hoàn lại
        for i, it in enumerate(pha_b, 1):
            ket.append(run_edit(ctx, it))
            if i % 10 == 0:
                log(f'pha B: {i}/{len(pha_b)}')
        reset_wt(ctx)
        log('pha B xong')

        ket.sort(key=lambda r: r['id'])
        fam = tong_hop(ket, loose=args.loose)
        data = {'thoi_gian_s': round(time.time() - t0, 1), 'nen': nen, 'ho': ket_tom(fam),
                'che_do': 'long' if args.loose else 'chat', 'ca': ket}
        if 'RT' in fams:
            data['red_team'] = os.path.relpath(RED_TEAM, WORLD) if RED_TEAM.startswith(WORLD) else RED_TEAM
        # gộp vào phiếu có sẵn
        os.makedirs(args.out, exist_ok=True)
        jpath = os.path.join(args.out, meta['phienBan'] + '.json')
        if os.path.isfile(jpath):
            old = json.load(open(jpath, encoding='utf-8'))
            splits = old.get('splits', {})
        else:
            splits = {}
        splits[args.split] = data
        jout = dict(meta, splits=splits)
        json.dump(jout, open(jpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        mpath = os.path.join(args.out, meta['phienBan'] + '.md')
        view = {k: {'ho': v['ho'], 'thoi_gian_s': v['thoi_gian_s'], 'nen': v['nen'], 'che_do': v.get('che_do'),
                 'red_team': v.get('red_team')} for k, v in splits.items()}
        open(mpath, 'w', encoding='utf-8').write(phieu_md(meta, view))
        log(f'ghi {jpath}')
        log(f'ghi {mpath}')
        for f in fams:
            d = data['ho'][f]
            dp = d['duong_tinh']
            log(f'  {f}: {d["trang_thai"]}; nhạy chặt {fmt_ci(dp["bat_chat"], dp["n"])}; '
                f'nhạy lỏng {fmt_ci(dp["bat_long"], dp["n"])}; '
                f'đặc hiệu {fmt_ci(d["am_tinh"]["qua"], d["am_tinh"]["n"])}; ca hỏng {d["ca_hong"]}')
        # Gates: exit 1 when a measured family fails (unless --no-gate). The result files above are already written.
        explicit = bool(args.family)
        failed = []
        for f in fams:
            st, rs = cong_ho(f, fam[f], explicit=explicit or f == 'RT')
            log(f'GATE {f}: {st} ({"; ".join(rs)})')
            if st == 'FAIL':
                failed.append(f)
        if failed:
            if args.no_gate:
                log(f'GATE: FAIL for {", ".join(failed)} (ignored: --no-gate), exit 0')
                return 0
            log(f'GATE: FAIL for {", ".join(failed)}, exit 1 (use --no-gate to report only)')
            return 1
        log('GATE: PASS')
        return 0
    finally:
        for root, wt in created:
            git(['worktree', 'remove', '--force', wt], root)
            git(['worktree', 'prune'], root)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
