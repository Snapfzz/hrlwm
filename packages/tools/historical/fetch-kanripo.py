#!/usr/bin/env python3
"""Tải văn bản chữ Hán từ Kanseki Repository (github.com/kanripo, CC BY-SA 4.0) vào packs/<pack>/sources/kanripo/.

Danh mục: packs/<pack>/sources/kanripo/danh-muc.tsv, cột: kr  ten  toan_van  ghi
- kr: mã Kanripo (KR2i0020…), cũng là tên repo; mỗi quyển là tệp <kr>_<nnn>.txt trên nhánh master.
- toan_van: 1 = giữ toàn văn mọi quyển; 0 = chỉ giữ cửa sổ ±3 dòng quanh dòng chứa từ khóa Đại Việt (TU_KHOA),
  gộp cửa sổ chồng nhau, giữ mốc trang <pb:...> để dẫn chỗ.

Mỗi tác phẩm thành <kr>.txt (đầu tệp: tên, bản nền, URL repo, commit). MANIFEST.tsv ghi kr, tên, commit, số quyển,
số đoạn giữ, số byte, sha256 của văn bản gốc ghép, ngày tải. Chạy lại: commit không đổi thì bỏ qua.

Dùng: GITHUB_TOKEN=$(gh auth token) python3 -I packages/tools/historical/fetch-kanripo.py [kr ...]
"""
import os
import csv, datetime, hashlib, json, os, re, sys, time, urllib.error, urllib.request
from pathlib import Path

GOC = Path(os.environ.get('HRLWM_PACK') or (Path(__file__).resolve().parent.parent.parent.parent / 'packs' / 'dai-viet-1516-1631')) / 'sources' / 'kanripo'
UA = {'User-Agent': 'historical-source-fetcher/1.0 (research; low request rate)'}
TU_KHOA = re.compile('安南|交阯|交趾|莫登庸|莫方瀛|莫福海|莫宏瀷|莫茂洽|莫敬|莫正中|黎寧|黎維|黎惟|黎譓|黎譽|鄭檢|阮潢|阮淦|都統使司|鎮南關|欽州|思明府')
CUA_SO = 3


def lay(url, lan=6):
    cho = 4
    h = dict(UA)
    # API GitHub không xác thực chỉ có 60 lượt/giờ; đặt GITHUB_TOKEN (vd. `gh auth token`) để có 5000. Chỉ gửi tới api.github.com.
    if url.startswith('https://api.github.com/') and os.environ.get('GITHUB_TOKEN'):
        h['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    for _ in range(lan):
        time.sleep(0.3)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(cho); cho *= 2
        except (urllib.error.URLError, TimeoutError):
            time.sleep(cho); cho *= 2
    raise RuntimeError('hết lượt thử: ' + url)


def commit(kr):
    r = json.loads(lay(f'https://api.github.com/repos/kanripo/{kr}/commits/master'))
    return r['sha']


def ds_quyen(kr, sha):
    r = json.loads(lay(f'https://api.github.com/repos/kanripo/{kr}/git/trees/{sha}'))
    return sorted(x['path'] for x in r['tree'] if re.fullmatch(rf'{kr}_\d+\.txt', x['path']))


def sach(dong):
    return dong.replace('¶', '').rstrip()


def loc(van):
    dong = van.split('\n')
    trang, giu = '', []
    moc = []
    for i, d in enumerate(dong):
        m = re.search(r'<pb:([^>]+)>', d)
        if m:
            trang = m.group(1)
        moc.append(trang)
    trung = [i for i, d in enumerate(dong) if TU_KHOA.search(d)]
    khoang = []
    for i in trung:
        a, b = max(0, i - CUA_SO), min(len(dong), i + CUA_SO + 1)
        if khoang and a <= khoang[-1][1]:
            khoang[-1][1] = b
        else:
            khoang.append([a, b])
    for a, b in khoang:
        than = '\n'.join(sach(re.sub(r'<pb:[^>]+>', '', d)) for d in dong[a:b])
        giu.append(f'[{moc[a]}]\n{than.strip()}')
    return giu


def mot(kr, ten, toan_van):
    sha = commit(kr)
    tep = ds_quyen(kr, sha)
    goc_ghep, phan, doan = b'', [], 0
    for t in tep:
        raw = lay(f'https://raw.githubusercontent.com/kanripo/{kr}/{sha}/{t}')
        goc_ghep += raw
        van = raw.decode('utf-8')
        van = '\n'.join(d for d in van.split('\n') if not d.startswith(('#', '# -*-')))
        if toan_van:
            phan.append(f'=== {t}\n' + '\n'.join(sach(re.sub(r'<pb:([^>]+)>', r'[\1]', d)) for d in van.split('\n')))
            doan += 1
        else:
            g = loc(van)
            if g:
                phan.append(f'=== {t}\n' + '\n\n'.join(g))
                doan += len(g)
    dau = f'# {ten}\n# Kanseki Repository {kr}, CC BY-SA 4.0\n# https://github.com/kanripo/{kr} commit {sha}\n\n'
    return sha, len(tep), doan, hashlib.sha256(goc_ghep).hexdigest(), dau + '\n\n'.join(phan) + '\n'


def ghi_manifest(mf, cu):
    with open(mf, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['kr', 'ten', 'commit', 'quyen', 'doan', 'byte', 'sha256', 'ngay_tai'],
                           delimiter='\t', lineterminator='\n')
        w.writeheader()
        for k in sorted(cu):
            w.writerow(cu[k])


def main():
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        return
    ds = list(csv.DictReader(open(GOC / 'danh-muc.tsv', encoding='utf-8'), delimiter='\t'))
    chon = set(sys.argv[1:])
    mf = GOC / 'MANIFEST.tsv'
    cu = {r['kr']: r for r in csv.DictReader(open(mf, encoding='utf-8'), delimiter='\t')} if mf.exists() else {}
    hom_nay = datetime.date.today().isoformat()
    for r in ds:
        kr = r['kr']
        if chon and kr not in chon:
            continue
        if kr in cu and cu[kr]['commit'] == commit(kr) and (GOC / f'{kr}.txt').exists():
            print(f'{kr}: không đổi'); continue
        sha, nq, doan, h, van = mot(kr, r['ten'], r['toan_van'] == '1')
        (GOC / f'{kr}.txt').write_text(van, encoding='utf-8')
        cu[kr] = dict(kr=kr, ten=r['ten'], commit=sha, quyen=nq, doan=doan, byte=len(van.encode()),
                      sha256=h, ngay_tai=hom_nay)
        ghi_manifest(mf, cu)  # ghi sau từng tác phẩm để dừng giữa chừng không mất
        print(f'{kr} {r["ten"]}: {nq} quyển, {doan} đoạn, {len(van.encode())/1e6:.2f} MB', flush=True)


if __name__ == '__main__':
    main()
