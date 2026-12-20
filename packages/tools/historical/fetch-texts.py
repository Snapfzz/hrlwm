#!/usr/bin/env python3
"""Tải tệp văn bản thuần (Project Gutenberg .txt, archive.org _djvu.txt…) vào packs/<pack>/sources/van-ban/, chỉ giữ đoạn chạm Đông Dương.

Danh mục: packs/<pack>/sources/van-ban/danh-muc.tsv, cột: ma  url  tac_pham  nam  ban_quyen
Đoạn = khối cách nhau bằng dòng trống; giữ đoạn chứa từ khóa (TU_KHOA, có ranh giới từ), kèm số thứ tự đoạn để dẫn chỗ.
MANIFEST.tsv: ma, url, số đoạn giữ, số byte, sha256 tệp gốc, ngày tải. Tệp gốc không lưu vào repo.

Dùng: python3 -I packages/tools/historical/fetch-texts.py [ma ...]
"""
import os
import csv, datetime, hashlib, re, sys, time, urllib.request
from pathlib import Path

GOC = Path(os.environ.get('HRLWM_PACK') or (Path(__file__).resolve().parent.parent.parent.parent / 'packs' / 'dai-viet-1516-1631')) / 'sources' / 'van-ban'
UA = {'User-Agent': 'historical-source-fetcher/1.0 (research; low request rate)'}
TU_KHOA = re.compile(r'\bcochin[\s-]*chin|\bcauchin|\bcochinchin|\bton[qk]u?in\b|\btun[qk]u?in\b|\btonchin|\bcambo[iy]a\b|\bcambod|'
                     r'\bcamboja|\bchampa\b|\bciampa\b|\bquinam\b|\bfaifo\b|\bannam\b|\banam\b|\blanchang|\blaos\b|\bsinoa\b|\bkeccio\b|\bcachao\b', re.I)


def main():
    if {'-h', '--help'} & set(sys.argv[1:]):
        print(__doc__.strip())
        return
    ds = list(csv.DictReader(open(GOC / 'danh-muc.tsv', encoding='utf-8'), delimiter='\t'))
    chon = set(sys.argv[1:])
    mf = GOC / 'MANIFEST.tsv'
    cu = {r['ma']: r for r in csv.DictReader(open(mf, encoding='utf-8'), delimiter='\t')} if mf.exists() else {}
    for r in ds:
        if chon and r['ma'] not in chon:
            continue
        time.sleep(2)
        raw = urllib.request.urlopen(urllib.request.Request(r['url'], headers=UA), timeout=120).read()
        van = raw.decode('utf-8', 'replace').replace('\r\n', '\n')
        doan = re.split(r'\n\s*\n', van)
        giu = [f'[đoạn {i}]\n{d.strip()}' for i, d in enumerate(doan) if TU_KHOA.search(d)]
        dau = f"# {r['tac_pham']} ({r['nam']})\n# {r['url']}\n# Bản quyền: {r['ban_quyen']}\n\n"
        out = dau + '\n\n'.join(giu) + '\n'
        (GOC / f"{r['ma']}.txt").write_text(out, encoding='utf-8')
        cu[r['ma']] = dict(ma=r['ma'], url=r['url'], doan=len(giu), byte=len(out.encode()),
                           sha256=hashlib.sha256(raw).hexdigest(), ngay_tai=datetime.date.today().isoformat())
        print(f"{r['ma']}: {len(giu)} đoạn / {len(doan)}", flush=True)
    with open(mf, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['ma', 'url', 'doan', 'byte', 'sha256', 'ngay_tai'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        for k in sorted(cu):
            w.writerow(cu[k])


if __name__ == '__main__':
    main()
