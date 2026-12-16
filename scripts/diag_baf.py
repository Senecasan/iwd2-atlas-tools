# py diag_baf.py ИМЯ1 [ИМЯ2 ...]  — печатает целые IF..END-блоки BAF (корень RAW_DIR), где встречается имя переменной
import os, re, sys
RAW = r'C:\Games\IWD2_Atlas_Raw'
names = [n.lower() for n in (sys.argv[1:] or ['CagedFury_dead', '41XhaanPlayerKnowsLock', '41PlayerSawDais'])]
for fn in sorted(os.listdir(RAW)):
    if not fn.upper().endswith('.BAF'):
        continue
    b = open(os.path.join(RAW, fn), 'rb').read()
    try: t = b.decode('utf-8')
    except UnicodeDecodeError: t = b.decode('cp1251', 'replace')
    for blk in re.findall(r'IF\s.*?\nEND', t, re.S):
        low = blk.lower()
        hit = [n for n in names if n in low]
        if hit:
            print(f"=== {fn}  [{', '.join(hit)}]")
            print(blk.strip()[:1200])
            print()
