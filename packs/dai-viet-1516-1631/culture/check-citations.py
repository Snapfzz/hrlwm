#!/usr/bin/env python3
"""Kiểm tra mọi trích dẫn trong culture-catalog.tsv: cột `trich` phải là chuỗi có thật
ở dòng `nguon` (đường dẫn tương đối trong sources/, dạng tệp:dòng, dòng đếm từ 1).

Dùng:  python3 -I packs/dai-viet-1516-1631/culture/check-citations.py
In ra các dòng lỗi; không có lỗi thì in 'ok'. Thoát mã 1 nếu có lỗi.
"""
import csv, pathlib, sys

VH = pathlib.Path(__file__).resolve().parent
NGUON = VH.parent / 'sources'
LOAI = {'mon_an', 'nguyen_lieu', 'cay_trong', 'do_uong', 'do_dung', 'gom_su', 'trang_phuc', 'vu_khi',
        'tien_te', 'kien_truc', 'lang_tam', 'chua_dinh_den', 'thanh_quach', 'tranh_tuong', 'dieu_khac',
        'thu_phap', 'am_nhac', 'ca_hat', 'san_khau', 'le_tuc', 'tin_nguong', 'tro_choi', 'nghe_thu_cong',
        'cho_bua', 'chu_viet', 'xung_ho', 'lich_phap', 'y_duoc'}
DO_TIN = {'nguon_goc', 'hoc_thuat', 'pho_bien'}

loi = []
with (VH / 'culture-catalog.tsv').open(encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        ma = r['ma']
        if r['loai'] not in LOAI:
            loi.append(f'{ma}: loai lạ {r["loai"]}')
        if r['do_tin'] not in DO_TIN:
            loi.append(f'{ma}: do_tin lạ {r["do_tin"]}')
        if r['do_tin'] == 'nguon_goc' and not (r['nguon'] and r['trich']):
            loi.append(f'{ma}: nguon_goc thiếu nguon/trich')
        if not r['nguon']:
            continue
        duong, _, dong = r['nguon'].rpartition(':')
        tep = NGUON / duong
        if not tep.exists():
            loi.append(f'{ma}: thiếu tệp {duong}')
            continue
        dong_van = tep.read_text(encoding='utf-8', errors='ignore').split('\n')
        if not r['trich'] or r['trich'] not in dong_van[int(dong) - 1]:
            loi.append(f'{ma}: không thấy trích tại {r["nguon"]}')

print('\n'.join(loi) if loi else 'ok')
sys.exit(1 if loi else 0)
