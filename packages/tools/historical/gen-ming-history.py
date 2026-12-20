"""Extract dated source observations. python3 gen-ming-history.py /path/to/html [--check]
Cache m16 ... m23 from https://zh.wikisource.org/wiki/明史/卷16 etc.
Only the pinned transcription is accepted. No network needed for --check.
"""
from pathlib import Path
import html, re, sys
from collections import Counter

revs = [2594631,2594632,2594633,2594635,2594636,2594637,2594638,2594639]
# regnal years inclusive, base year, reign
eras = [(11,16,1505,'正德'),(1,21,1521,'嘉靖'),(22,45,1521,'嘉靖'),
        (1,6,1566,'隆慶'),(1,24,1572,'萬曆'),(25,48,1572,'萬曆'),
        (1,7,1620,'天啟'),(1,4,1627,'崇禎')]
digits = '〇一二三四五六七八九'
def han(n):
    if n < 10: return digits[n]
    return (digits[n//10] if n>=20 else '')+'十'+(digits[n%10] if n%10 else '')
months = ['正']+[han(n) for n in range(2,13)]
days = ['甲乙丙丁戊己庚辛壬癸'[i%10]+'子丑寅卯辰巳午未申酉戌亥'[i%12] for i in range(60)]
yr = re.compile(r'^(?:正德|嘉靖|隆慶|萬曆|天啟|崇禎)?(元|[一二三四五六七八九十]+)年[春夏]')
mo = re.compile(r'^[春夏秋冬]?(閏?)(正|[一二三四五六七八九十]+)月')
topics = {
 'relief':r'[振賑].{0,18}[饑飢荒災水旱蝗民糧]|[饑飢災荒旱].{0,12}[振賑]',
 'tax':r'免.{0,30}[糧賦稅租]|蠲|停徵|減賦',
 'quake':r'地震','flood':r'大水|水災|河決|決口|江溢|河溢',
 'dry':r'旱|祈雨|禱雨','food':r'饑|飢|蝗|大荒','sky':r'日有食|月有食',
 'weather':r'大雨|大雪|大風|雨雹|隕霜|雨雪|大疫|疾疫',
 'ritual':r'享太廟|祀天地|祀天於|祀地於|祭天|謁陵|釋奠|親耕',
 'school':r'經筵|會試|鄉試|進士|講學|國子監',
}
polities = set('安南 琉球 暹羅 占城 朝鮮 日本 真臘 爪哇 滿剌加 緬甸 蘇祿'.split())
def observations(folder,n):
    raw=(folder/f'm{n}').read_text(encoding='utf8')
    if f'oldid={revs[n-16]}' not in raw: raise ValueError(f'revision {n}')
    raw=re.sub('<style.*?</style>','',raw,flags=re.S)
    lo,hi,base,era=eras[n-16]
    years={'元':1,**{han(i):i for i in range(2,49)}}
    active=0
    for block in re.findall('<p>(.*?)</p>',raw,re.S):
        p=html.unescape(re.sub('<[^>]*>','',block)).strip()
        p=re.sub(r'\[\d+\]','',p)
        if p.startswith(('贊曰','光宗崇天','此清朝作品','校勘記')): break
        y=yr.match(p)
        if y:
            v=years[y[1]]
            if v<lo: continue
            if v>hi: break
            if v != (active+1 if active else lo): raise ValueError((n,v,active))
            active=v
            p=p[y.end():]
        if not active: continue
        m=mo.match(p)
        annual=p.startswith(('是年，','是歲，'))
        if m:
            month=('閏' if m[1] else '')+m[2]
            if m[2] not in months: raise ValueError(p)
            p=p[m.end():]
        elif annual: month='-'
        else: continue
        for clause in p.split('。'):
            clause=clause.strip().lstrip('，')
            if clause.startswith(('」','「')) or not clause or len(clause)>85 or not re.fullmatch('[一-鿿，、：「」；]+',clause): continue
            if re.match('^(閏?[正一二三四五六七八九十]+月|是[春夏秋冬]|先是)',clause): continue
            day=clause[:2] if clause[:2] in days and not annual else '-'
            if annual and clause.startswith(('是年，','是歲，')): clause=clause[3:]
            if annual and re.fullmatch('[一-鿿、]+入貢',clause):
                for key in clause[:-2].split('、'):
                    if key in polities:
                        yield (n,base+active,'-','-','tribute',key)
                continue
            kind=next((k for k,v in topics.items() if re.search(v,clause)),None)
            if kind and not re.search('斬|殺|攻|兵|寇|軍|將|戰|賊|砲|銃|槍|大風翔',clause):
                yield (n,base+active,month,day,kind,clause if day=='-' else clause[2:])
    if active!=hi: raise ValueError((n,active,hi))
def main():
    if {'-h','--help'} & set(sys.argv[1:]):
        print(__doc__.strip()); return
    rows=[r for n in range(16,24) for r in observations(Path(sys.argv[1]),n)]
    if len(set(rows))!=len(rows): raise ValueError([r for r,c in Counter(rows).items() if c>1])
    data=''.join('\t'.join(map(str,r))+'\n' for r in rows)
    dst=Path(__file__).resolve().parent.parent.parent.parent / 'packages/formal' / 'packs' / 'dai-viet-1516-1631' / 'DaiViet' / 'ming-history.tsv'
    if '--check' in sys.argv:
        if data.encode('utf8')!=dst.read_bytes(): raise ValueError('source drift')
    else: dst.write_text(data,encoding='utf8')
    print(Counter(r[4] for r in rows),len(rows),len(data.encode()))
if __name__=='__main__': main()
