#!/usr/bin/env python3
"""Tải nguyên văn các nguồn từ Wikisource vào packs/<pack>/sources/<ma>/, ghi manifest.

Danh mục nằm ở packs/<pack>/sources/catalog.tsv (một dòng một tác phẩm):
  ma  wiki  goc  tac_pham  tac_gia  nam_soan  vung  loai  ngon_ngu  ban_quyen  loc
- goc: tên trang gốc trên Wikisource; tải trang gốc và mọi trang con "goc/...".
- loc: rỗng = lấy cả trang; nếu có danh sách từ khóa cách nhau bằng "|", chỉ giữ các đoạn
  (dòng) chứa một trong các từ ấy, kèm dòng tiêu đề gần nhất (dùng cho bộ biên niên khổng lồ).

Mỗi trang lưu thành một tệp .txt (wikitext thô). Manifest packs/<pack>/sources/<ma>/MANIFEST.tsv ghi
tên trang, revid, thời điểm sửa, số byte, sha256, ngày tải. Chạy lại thì chỉ tải trang có revid mới.

Dùng:  python3 -I packages/tools/historical/fetch-sources.py [ma ...]      (không đối số = mọi dòng trong danh mục)
        python3 -I packages/tools/historical/fetch-sources.py --pinned [ma ...]
--pinned: tải đúng revid đã ghi trong MANIFEST.tsv (oldid), không lấy bản mới nhất. So sha256 của
  từng tệp với manifest; chỉ ghi tệp khi khớp, không ghi lại manifest. Thiếu manifest thì bỏ qua tác phẩm.
Nhẹ tay với máy chủ: nghỉ giữa các lần gọi, lùi khi gặp 429.
"""
import argparse
import os
import csv, datetime, hashlib, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

GOC = Path(os.environ.get('HRLWM_PACK') or (Path(__file__).resolve().parent.parent.parent.parent / 'packs' / 'dai-viet-1516-1631')) / 'sources'
UA = {'User-Agent': 'historical-source-fetcher/1.0 (research; low request rate)'}
NGHI = 1.5


def lay(url, lan=9):
    cho = 4
    for _ in range(lan):
        time.sleep(NGHI)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504):
                time.sleep(cho); cho = min(cho * 2, 120); continue
            raise
        except (urllib.error.URLError, TimeoutError):
            time.sleep(cho); cho = min(cho * 2, 120)
    raise RuntimeError('hết lượt thử: ' + url)


def api(wiki, **p):
    p.update(format='json', formatversion=2)
    return json.loads(lay(f'https://{wiki}.wikisource.org/w/api.php?' + urllib.parse.urlencode(p)))


def trang_con(wiki, goc):
    r = api(wiki, action='query', titles=goc, redirects=1)
    pg = r['query']['pages'][0]
    if pg.get('missing'):
        return None, []
    ten, ns = pg['title'], pg['ns']
    ds, tiep = [ten], {}
    while True:
        r = api(wiki, action='query', list='allpages', apprefix=ten.split(':', 1)[-1] + '/',
                apnamespace=ns, aplimit=500, **tiep)
        ds += [x['title'] for x in r['query']['allpages']]
        if 'continue' not in r:
            break
        tiep = {'apcontinue': r['continue']['apcontinue']}
    return ten, ds


def noi_dung(wiki, ten_ds):
    for i in range(0, len(ten_ds), 50):
        r = api(wiki, action='query', prop='revisions', rvprop='content|ids|timestamp',
                rvslots='main', titles='|'.join(ten_ds[i:i + 50]))
        for pg in r['query']['pages']:
            if pg.get('missing') or not pg.get('revisions'):
                continue
            rv = pg['revisions'][0]
            yield pg['title'], rv['revid'], rv['timestamp'], rv['slots']['main']['content']


def mo_pages(wiki, ten, van, revid=None):
    """Trang chỉ ghép nội dung từ không gian Page: bằng <pages index=…/> thì wikitext thô rỗng chữ.
    Khi đó lấy bản đã dựng (action=parse), bỏ thẻ HTML, nối sau wikitext. Lưu ý: sửa ở trang Page:
    không đổi revid của trang này, nên lần chạy lại không tự biết; xóa tệp để tải lại."""
    if '<pages ' not in van:
        return van
    nguon = {'oldid': revid} if revid is not None else {'page': ten}
    html = api(wiki, action='parse', prop='text', **nguon)['parse']['text']
    html = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', html, flags=re.S)
    html = re.sub(r'<br\s*/?>|</p>|</div>|</li>|</tr>', '\n', html)
    chu = re.sub(r'<[^>]+>', '', html)
    chu = re.sub(r'&nbsp;|&#160;', ' ', chu).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    chu = re.sub(r'\n\s*\n+', '\n\n', chu).strip()
    return van.rstrip() + '\n\n<!-- nội dung đã dựng từ <pages> (action=parse) -->\n' + chu + '\n'


def ten_tep(goc, ten):
    duoi = ten[len(goc):].strip('/') or '_goc'
    return re.sub(r'[\\/:*?"<>|\s]+', '_', duoi)[:120] + '.txt'


def loc_doan(van, tu_khoa):
    """Giữ dòng chứa từ khóa, kèm dòng tiêu đề (== … == hoặc '''…''') gần nhất phía trên."""
    giu, tieu_de, da_in = [], None, None
    for d in van.split('\n'):
        if d.startswith('=') or d.startswith("'''"):
            tieu_de = d
        if any(k in d for k in tu_khoa):
            if tieu_de is not None and tieu_de != da_in and tieu_de != d:
                giu.append(tieu_de); da_in = tieu_de
            giu.append(d)
    return '\n'.join(giu)


def tai_url(dong, thu_muc):
    """wiki = 'url': goc là một URL văn bản thô (vd. archive.org *_djvu.txt), lưu thành van.txt."""
    b = lay(dong['goc'])
    (thu_muc / 'van.txt').write_bytes(b)
    hang = {'trang': dong['goc'], 'tep': 'van.txt', 'revid': '-', 'sua_luc': '-', 'byte': len(b),
            'sha256': hashlib.sha256(b).hexdigest(), 'tai_ngay': datetime.date.today().isoformat(),
            'url': dong['goc']}
    with (thu_muc / 'MANIFEST.tsv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(hang), delimiter='\t'); w.writeheader(); w.writerow(hang)
    print(f"{dong['ma']}: 1 tệp, {len(b)/1e6:.2f} MB", flush=True)


def tai(dong):
    ma, wiki, goc = dong['ma'], dong['wiki'], dong['goc']
    thu_muc = GOC / ma
    thu_muc.mkdir(parents=True, exist_ok=True)
    if wiki == 'url':
        return tai_url(dong, thu_muc)
    mf = thu_muc / 'MANIFEST.tsv'
    cu = {}
    if mf.exists():
        for r in csv.DictReader(mf.open(encoding='utf-8'), delimiter='\t'):
            cu[r['trang']] = r
    ten_goc, ds = trang_con(wiki, goc)
    if ten_goc is None:
        print(f'{ma}: không thấy trang {goc}', flush=True)
        return
    tu_khoa = [k for k in dong.get('loc', '').split('|') if k]
    hom_nay = datetime.date.today().isoformat()
    ra, moi = [], 0
    for ten, revid, ts, van in noi_dung(wiki, ds):
        van = mo_pages(wiki, ten, van)
        if tu_khoa:
            van = loc_doan(van, tu_khoa)
            if not van.strip():
                continue
        tep = ten_tep(ten_goc, ten)
        b = van.encode('utf-8')
        sha = hashlib.sha256(b).hexdigest()
        if not (cu.get(ten, {}).get('revid') == str(revid) and (thu_muc / tep).exists()):
            (thu_muc / tep).write_bytes(b); moi += 1
        ra.append({'trang': ten, 'tep': tep, 'revid': revid, 'sua_luc': ts, 'byte': len(b),
                   'sha256': sha, 'tai_ngay': cu.get(ten, {}).get('tai_ngay', hom_nay)
                   if cu.get(ten, {}).get('revid') == str(revid) else hom_nay,
                   'url': f'https://{wiki}.wikisource.org/w/index.php?oldid={revid}'})
    with mf.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(ra[0].keys()) if ra else ['trang'], delimiter='\t')
        w.writeheader(); w.writerows(sorted(ra, key=lambda r: r['trang']))
    tong = sum(r['byte'] for r in ra)
    print(f'{ma}: {len(ra)} trang, {tong/1e6:.2f} MB, {moi} tệp mới/đổi', flush=True)


def tai_ghim(dong):
    """--pinned: tải đúng revid ghi trong MANIFEST.tsv; so sha256 với manifest, chỉ ghi tệp khi khớp."""
    ma, wiki = dong['ma'], dong['wiki']
    if wiki == 'url':
        print(f'{ma}: nguồn URL không có revid, bỏ qua (--pinned)', flush=True)
        return
    thu_muc = GOC / ma
    mf = thu_muc / 'MANIFEST.tsv'
    if not mf.exists():
        print(f'{ma}: chưa có MANIFEST, không ghim được (chạy không --pinned trước)', flush=True)
        return
    dong_mf = list(csv.DictReader(mf.open(encoding='utf-8'), delimiter='\t'))
    tu_khoa = [k for k in dong.get('loc', '').split('|') if k]
    dat = sai = 0
    for i in range(0, len(dong_mf), 50):
        lo = dong_mf[i:i + 50]
        r = api(wiki, action='query', prop='revisions', rvprop='content|ids', rvslots='main',
                revids='|'.join(x['revid'] for x in lo))
        theo_rev = {}
        for pg in r['query']['pages']:
            for rv in pg.get('revisions', []):
                theo_rev[str(rv['revid'])] = rv['slots']['main']['content']
        for x in lo:
            van = theo_rev.get(x['revid'])
            if van is None:
                sai += 1; print(f"{ma}: không tải được revid {x['revid']} ({x['trang']})", flush=True); continue
            van = mo_pages(wiki, x['trang'], van, revid=int(x['revid']))
            if tu_khoa:
                van = loc_doan(van, tu_khoa)
            b = van.encode('utf-8')
            if hashlib.sha256(b).hexdigest() != x['sha256']:
                sai += 1; print(f"{ma}: sha256 không khớp manifest ({x['trang']}, revid {x['revid']})", flush=True); continue
            (thu_muc / x['tep']).write_bytes(b); dat += 1
    print(f'{ma}: ghim {dat} trang khớp manifest, {sai} lỗi', flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument('ma', nargs='*', help='mã tác phẩm (mặc định: mọi dòng trong catalog.tsv)')
    ap.add_argument('--pinned', action='store_true',
                    help='tải đúng revid trong MANIFEST.tsv thay vì bản mới nhất; so sha256')
    a = ap.parse_args()
    dm = list(csv.DictReader((GOC / 'catalog.tsv').open(encoding='utf-8'), delimiter='\t'))
    chon = set(a.ma)
    for d in dm:
        if d['ma'].startswith('#') or (chon and d['ma'] not in chon):
            continue
        try:
            (tai_ghim if a.pinned else tai)(d)
        except Exception as e:  # một tác phẩm hỏng không chặn các tác phẩm khác
            print(f"{d['ma']}: LỖI {e}", flush=True)


if __name__ == '__main__':
    main()
