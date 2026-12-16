import struct, os, sqlite3, sys
RAW = r'C:\Games\IWD2_Atlas_Raw'
WANT = ('00GBAG01.ITM','00RG04.ITM','00RTHF03.ITM','00PBAG01.ITM','00RTAVE1.ITM')
found = {}
for r, _, fs in os.walk(RAW):
    for n in fs:
        if n.upper() in WANT:
            found[n.upper()] = os.path.join(r, n)
for n in WANT:
    p = found.get(n)
    if not p:
        print(n, "НЕ НАЙДЕН в RAW_DIR"); continue
    b = open(p, 'rb').read()
    u, i = struct.unpack_from('<II', b, 8)
    print(n, b[:8], 'unid=%08X id=%08X' % (u, i))
c = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'atlas.db'))
print("Сироты на земле:", c.execute('select location,item_resref from are_ground_items where item_resref not in (select resref from items_stats)').fetchall())
