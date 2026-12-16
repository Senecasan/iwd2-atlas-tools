# -*- coding: utf-8 -*-
"""Поиск подстрок во всех текстовых колонках всех таблиц базы (только чтение).
Запуск: py us_find_text.py "<база.db>" ШАБЛОН [ШАБЛОН ...]
Печатает по каждой таблице число совпадений и до 4 примеров на шаблон."""
import sqlite3, sys
if len(sys.argv) < 3:
    sys.exit(__doc__)
con = sqlite3.connect("file:%s?mode=ro" % sys.argv[1].replace("\\", "/"), uri=True)
cur = con.cursor()
tables = [r[0] for r in cur.execute("select name from sqlite_master where type='table'")]
for pat in sys.argv[2:]:
    print("\n##### шаблон: %s" % pat)
    like = "%" + pat.lower() + "%"
    for t in tables:
        cols = [r[1] for r in cur.execute('pragma table_info("%s")' % t) if (r[2] or "").upper() in ("", "TEXT", "VARCHAR", "CHAR")]
        if not cols:
            continue
        where = " or ".join('lower("%s") like ?' % c for c in cols)
        n = cur.execute('select count(*) from "%s" where %s' % (t, where), [like] * len(cols)).fetchone()[0]
        if not n:
            continue
        print("-- %s: %d совпадений" % (t, n))
        for row in cur.execute('select * from "%s" where %s limit 4' % (t, where), [like] * len(cols)):
            print("   " + " | ".join(str(v)[:70] for v in row if v not in (None, "")))
con.close()
