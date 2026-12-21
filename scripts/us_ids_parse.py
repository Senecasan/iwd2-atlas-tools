#!/usr/bin/env python3
"""us_ids_parse.py: все IDS игры (override поверх BIF) -> atlas_ids.db. Read-only по игре.
  py us_ids_parse.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --out C:\\Games\\IWD2_Atlas_Tools\\atlas_ids.db
Таблицы: ids_file(res,layer,has_bif,size,n_syms,enc,err), ids_sym(res,val,name,raw), meta.
Формат: необязательная первая строка «IDS V1.0» или число записей; далее «значение имя» (значение 0x.. или десятичное);
для trigger/action.ids имя содержит сигнатуру «Имя(тип:арг*...)». Зашифрованный файл (первые 2 байта FF FF) расшифровывается XOR-ключом 64 байта [IESDP]; если результат не текст — ошибка, не молчание."""
import argparse, os, re, sqlite3, sys, time
SCHEMA = "1"
KEY = bytes.fromhex("88a88fba8ad3b9f5edb1cfeaaae4b5fbeb82f990cac9b5e7dc8eb7acee f7e0ca8eeaca80cec5adb7c4d08493d5f0ebc8b49dccafa595ba9987d29de391ba90ca".replace(" ", ""))


def decode(data):
    enc = 0
    if data[:2] == b'\xff\xff':
        enc = 1; data = bytes(b ^ KEY[i % 64] for i, b in enumerate(data[2:]))
    t = data.decode('cp1251', 'replace').replace('\r', '')
    return t, enc


def parse_ids(text):
    syms = []; ls = text.split('\n'); start = 0
    if ls and (ls[0].strip().upper().startswith('IDS') or re.fullmatch(r'\s*\d+\s*', ls[0])): start = 1
    for l in ls[start:]:
        s = l.strip()
        if not s or s.startswith('//'): continue
        p = s.split(None, 1)
        if len(p) < 2: continue
        try: v = int(p[0], 16) if p[0].lower().startswith('0x') else int(p[0], 10)
        except ValueError: raise ValueError('не IDS: строка «%s»' % s[:40])
        syms.append((v, p[1].strip(), s))
    return syms


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--game'); ap.add_argument('--out'); a = ap.parse_args()
    if not (a.game and a.out): sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import us_key_index, us_bcs_parse as bp
    kres = us_key_index.parse(os.path.join(a.game, 'chitin.key'))
    jobs, bifs = {}, {}
    for r, e, b, i in kres:
        if e == 'IDS': bifs.setdefault(b, []).append((r, i))
    for b, lst in bifs.items():
        for r, i in lst: jobs[r] = ['BIF', (b, i), 1]
    od = os.path.join(a.game, 'override')
    for fn in os.listdir(od):
        if fn.lower().endswith('.ids'):
            r = os.path.splitext(fn)[0].upper(); had = r in jobs
            jobs[r] = ['override', os.path.join(od, fn), 1 if had else 0]
    tmp = a.out + '.new'
    if os.path.exists(tmp): os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""
create table ids_file(res text primary key, layer text, has_bif int, size int, n_syms int, enc int, err text);
create table ids_sym(res text, val int, name text, raw text);
create index i_is on ids_sym(res, val); create index i_in on ids_sym(name);
create table meta(k text primary key, v text);""")
    cache = {}; t0 = time.time(); nerr = 0; nsym = 0
    for b, lst in bifs.items():
        p = bp.ci_path(a.game, b)
        if not p: print('нет BIF:', b); continue
        d, e = bp.read_bif(p, [i for r, i in lst if jobs.get(r, [0, 0])[1] == (b, i)])
        if e: print(e)
        cache[b] = d
    for r, (lay, src, hb) in sorted(jobs.items()):
        data = cache.get(src[0], {}).get(src[1]) if lay == 'BIF' else open(src, 'rb').read()
        if data is None:
            db.execute('insert into ids_file values(?,?,?,?,?,?,?)', (r, lay, hb, 0, 0, 0, 'нет данных в BIF')); nerr += 1; continue
        text, enc = decode(data)
        try: syms = parse_ids(text)
        except ValueError as e:
            db.execute('insert into ids_file values(?,?,?,?,?,?,?)', (r, lay, hb, len(data), 0, enc, str(e))); nerr += 1; continue
        db.execute('insert into ids_file values(?,?,?,?,?,?,?)', (r, lay, hb, len(data), len(syms), enc, ''))
        db.executemany('insert into ids_sym values(?,?,?,?)', [(r, v, n, raw) for v, n, raw in syms]); nsym += len(syms)
    db.execute("insert into meta values('schema',?)", (SCHEMA,)); db.commit(); db.close()
    bak = r'C:\Games\IWD2_Atlas_Backups'
    if os.path.exists(a.out) and os.path.isdir(bak):
        import shutil; shutil.copy2(a.out, os.path.join(bak, os.path.basename(a.out) + '.' + time.strftime('%Y%m%d_%H%M%S')))
    os.replace(tmp, a.out)
    print('IDS: %d (BIF %d, override %d); символов %d; ошибок %d; %.1f с' % (len(jobs), sum(1 for v in jobs.values() if v[0] == 'BIF'), sum(1 for v in jobs.values() if v[0] == 'override'), nsym, nerr, time.time() - t0))


if __name__ == '__main__':
    main()
