#!/usr/bin/env python3
"""us_2da_parse.py: все 2DA игры (override поверх BIF) -> atlas_2da.db. Read-only по игре.
  py us_2da_parse.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --out C:\\Games\\IWD2_Atlas_Tools\\atlas_2da.db [--only RT_NORM,RT_FURY]
Таблицы: da_file(res,layer,has_bif,size,ver,default_val,n_cols,n_rows,err), da_cell(res,row_idx,row_label,col_idx,col_name,val)
  (val пустое/"*" сохраняется как есть; ячейки с кавычками — без кавычек), meta.
Формат: строка 1 «2DA V1.0», строка 2 значение по умолчанию, строка 3 имена колонок, далее «метка значения…» [F, IESDP 2DA]."""
import argparse, os, re, sqlite3, sys, time
SCHEMA = "1"
TOK = re.compile(r'"[^"]*"|\S+')


def parse_2da(text):
    ls = [l for l in text.replace('\r', '').split('\n')]
    while ls and not ls[-1].strip(): ls.pop()
    if len(ls) < 3 or not ls[0].strip().upper().startswith('2DA'): raise ValueError('не 2DA')
    ver = ls[0].strip(); dflt = ls[1].strip()
    cols = [t.strip('"') for t in TOK.findall(ls[2])]
    rows = []
    for l in ls[3:]:
        if not l.strip(): continue
        t = [x.strip('"') for x in TOK.findall(l)]
        rows.append((t[0], t[1:]))
    return ver, dflt, cols, rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--game'); ap.add_argument('--out'); ap.add_argument('--only')
    a = ap.parse_args()
    if not (a.game and a.out): sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import us_key_index, us_bcs_parse as bp
    kres = us_key_index.parse(os.path.join(a.game, 'chitin.key'))
    jobs, bifs = {}, {}
    for r, e, b, i in kres:
        if e == '2DA': bifs.setdefault(b, []).append((r, i))
    for b, lst in bifs.items():
        for r, i in lst: jobs[r] = ['BIF', (b, i), 1]
    od = os.path.join(a.game, 'override')
    for fn in os.listdir(od):
        if fn.lower().endswith('.2da'):
            r = os.path.splitext(fn)[0].upper(); had = r in jobs
            jobs[r] = ['override', os.path.join(od, fn), 1 if had else 0]
    if a.only:
        keep = {x.strip().upper() for x in a.only.split(',')}; jobs = {k: v for k, v in jobs.items() if k in keep}
    tmp = a.out + '.new'
    if os.path.exists(tmp): os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""
create table da_file(res text primary key, layer text, has_bif int, size int, ver text, default_val text, n_cols int, n_rows int, err text);
create table da_cell(res text, row_idx int, row_label text, col_idx int, col_name text, val text);
create index i_dc on da_cell(res, row_label); create index i_dv on da_cell(val);
create table meta(k text primary key, v text);""")
    cache = {}; t0 = time.time(); nerr = 0; ncell = 0
    for b, lst in bifs.items():
        p = bp.ci_path(a.game, b)
        if not p: print('нет BIF:', b); continue
        d, e = bp.read_bif(p, [i for r, i in lst if jobs.get(r, [0, 0])[1] == (b, i)])
        if e: print(e)
        cache[b] = d
    for r, (lay, src, hb) in sorted(jobs.items()):
        data = cache.get(src[0], {}).get(src[1]) if lay == 'BIF' else open(src, 'rb').read()
        if data is None:
            db.execute('insert into da_file values(?,?,?,?,?,?,?,?,?)', (r, lay, hb, 0, '', '', 0, 0, 'нет данных в BIF')); nerr += 1; continue
        try:
            ver, dflt, cols, rows = parse_2da(data.decode('cp1251', 'replace'))
        except ValueError as e:
            db.execute('insert into da_file values(?,?,?,?,?,?,?,?,?)', (r, lay, hb, len(data), '', '', 0, 0, str(e))); nerr += 1; continue
        db.execute('insert into da_file values(?,?,?,?,?,?,?,?,?)', (r, lay, hb, len(data), ver, dflt, len(cols), len(rows), ''))
        cells = []
        for ri, (lab, vals) in enumerate(rows):
            for ci, v in enumerate(vals):
                cells.append((r, ri, lab, ci, cols[ci] if ci < len(cols) else '', v))
        db.executemany('insert into da_cell values(?,?,?,?,?,?)', cells); ncell += len(cells)
    db.execute("insert into meta values('schema',?)", (SCHEMA,)); db.commit(); db.close()
    bak = r'C:\Games\IWD2_Atlas_Backups'
    if os.path.exists(a.out) and os.path.isdir(bak):
        import shutil; shutil.copy2(a.out, os.path.join(bak, os.path.basename(a.out) + '.' + time.strftime('%Y%m%d_%H%M%S')))
    os.replace(tmp, a.out)
    print('2DA: %d (BIF %d, override %d); ячеек %d; ошибок %d; %.1f с' % (len(jobs), sum(1 for v in jobs.values() if v[0] == 'BIF'), sum(1 for v in jobs.values() if v[0] == 'override'), ncell, nerr, time.time() - t0))


if __name__ == '__main__':
    main()
