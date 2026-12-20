#!/usr/bin/env python3
"""Tải văn bản EEBO-TCP (sách in tiếng Anh 1473–1700, bản gõ lại, CC0) từ GitHub vào packs/<pack>/sources/eebo/.

Danh mục: packs/<pack>/sources/eebo/danh-muc.tsv, cột: tcp  toan_van  ghi
- tcp: mã TCP (A04899…), cũng là tên repo github.com/textcreationpartnership/<tcp>.
- toan_van: 1 = giữ toàn văn; 0 = chỉ giữ đoạn văn (<p>, <l>, <item>…) chứa một từ khóa Đông Nam Á, kèm đầu mục gần nhất.

Mỗi văn bản thành <tcp>.txt, mở đầu bằng tiêu đề, tác giả, năm in. MANIFEST.tsv ghi tcp, năm, tác giả,
tiêu đề, số đoạn giữ, số byte, sha256 của XML gốc, ngày tải, URL. Chạy lại thì chỉ ghi lại tệp đổi.

Dùng: python3 -I packages/tools/historical/fetch-eebo.py [tcp ...]
"""
import os
import csv, datetime, hashlib, re, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

GOC = Path(os.environ.get('HRLWM_PACK') or (Path(__file__).resolve().parent.parent.parent.parent / 'packs' / 'dai-viet-1516-1631')) / 'sources' / 'eebo'
URL = 'https://raw.githubusercontent.com/textcreationpartnership/{0}/master/{0}.xml'
UA = {'User-Agent': 'historical-source-fetcher/1.0 (research; low request rate)'}
NS = '{http://www.tei-c.org/ns/1.0}'
TU_KHOA = re.compile(r'\bcochin[\s-]*chin|\bcauchin|\bcochinchin|\bton[qk]u?in\b|\btun[qk]u?in\b|\btonchin|\btunchin|\bcambo[iy]a\b|\bcambod|\bcamboja|'
                     r'\bchampa\b|\btsiampa|\bciampa\b|\bfaifo\b|\bannam\b|\banam\b|\blanchang|\blangiens', re.I)
KHOI = {'p', 'l', 'item', 'note', 'cell', 'head', 'q'}


def lay(url, lan=6):
    cho = 4
    for _ in range(lan):
        time.sleep(0.5)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(cho); cho *= 2
        except (urllib.error.URLError, TimeoutError):
            time.sleep(cho); cho *= 2
    raise RuntimeError('hết lượt thử: ' + url)


def chu(el):
    return re.sub(r'\s+', ' ', ''.join(el.itertext())).strip()


def mot(tcp, toan_van):
    raw = lay(URL.format(tcp))
    if raw is None:
        return None
    goc = ET.fromstring(raw)
    hd = goc.find(f'{NS}teiHeader')
    bib = hd.find(f'.//{NS}sourceDesc//{NS}biblFull') if hd is not None else None
    nguon = bib if bib is not None else hd
    tieu_de = chu(nguon.find(f'.//{NS}title')) if nguon is not None and nguon.find(f'.//{NS}title') is not None else ''
    tg = nguon.find(f'.//{NS}author') if nguon is not None else None
    tac_gia = chu(tg) if tg is not None else ''
    nam_el = nguon.find(f'.//{NS}publicationStmt/{NS}date') if nguon is not None else None
    nam = chu(nam_el) if nam_el is not None else ''
    than = goc.find(f'{NS}text')
    dong, giu, muc = [], 0, ''
    for el in than.iter():
        ten = el.tag.replace(NS, '')
        if ten == 'head':
            muc = chu(el)
        if ten not in KHOI:
            continue
        # chỉ lấy khối lá: bỏ khối chứa khối con cùng loại để khỏi lặp
        if any(c.tag.replace(NS, '') in KHOI for c in el.iter() if c is not el):
            continue
        t = chu(el)
        if not t:
            continue
        if toan_van:
            dong.append(t); giu += 1
        elif TU_KHOA.search(t):
            dong.append(f'## {muc}\n{t}' if muc else t); giu += 1
    if not giu:
        return tcp, nam, tac_gia, tieu_de, 0, raw, ''
    dau = f'# {tieu_de}\n# {tac_gia}\n# {nam}\n# EEBO-TCP {tcp}, CC0 1.0 (Text Creation Partnership)\n# {URL.format(tcp)}\n\n'
    return tcp, nam, tac_gia, tieu_de, giu, raw, dau + '\n\n'.join(dong) + '\n'


def main():
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        return
    ds = list(csv.DictReader(open(GOC / 'danh-muc.tsv', encoding='utf-8'), delimiter='\t'))
    chon = set(sys.argv[1:])
    mf = GOC / 'MANIFEST.tsv'
    cu = {r['tcp']: r for r in csv.DictReader(open(mf, encoding='utf-8'), delimiter='\t')} if mf.exists() else {}
    hom_nay = datetime.date.today().isoformat()
    for r in ds:
        tcp = r['tcp']
        if chon and tcp not in chon:
            continue
        kq = mot(tcp, r.get('toan_van') == '1')
        if kq is None:
            print(f'{tcp}: không có trên GitHub'); continue
        tcp, nam, tac_gia, tieu_de, giu, raw, van = kq
        sha = hashlib.sha256(raw).hexdigest()
        if cu.get(tcp, {}).get('sha256') == sha and (GOC / f'{tcp}.txt').exists() == bool(giu):
            print(f'{tcp}: không đổi'); continue
        if giu:
            (GOC / f'{tcp}.txt').write_text(van, encoding='utf-8')
        cu[tcp] = dict(tcp=tcp, nam=nam, tac_gia=tac_gia, tieu_de=tieu_de[:300], doan=giu,
                       byte=len(van.encode()), sha256=sha, ngay_tai=hom_nay, url=URL.format(tcp))
        print(f'{tcp}: {nam} {tac_gia[:40]} | {giu} đoạn')
    with open(mf, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['tcp', 'nam', 'tac_gia', 'tieu_de', 'doan', 'byte', 'sha256', 'ngay_tai', 'url'],
                           delimiter='\t', lineterminator='\n')
        w.writeheader()
        for k in sorted(cu):
            w.writerow(cu[k])


if __name__ == '__main__':
    main()
