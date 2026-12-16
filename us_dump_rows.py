# -*- coding: utf-8 -*-
"""Только чтение. Печатает ВСЕ строки таблицы, где любая колонка содержит шаблон.
Использование: py us_dump_rows.py "<db>" <таблица> ШАБЛОН [ШАБЛОН ...]"""
import sqlite3, sys
if len(sys.argv) < 4:
    sys.exit(__doc__)
db, t, pats = sys.argv[1], sys.argv[2], sys.argv[3:]
c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
cols = [r[1] for r in c.execute('pragma table_info("%s")' % t)]
if not cols:
    sys.exit("нет таблицы " + t)
print("колонки:", " | ".join(cols))
for p in pats:
    where = " or ".join('"%s" like ?' % k for k in cols)
    rows = c.execute('select * from "%s" where %s' % (t, where), ["%" + p + "%"] * len(cols)).fetchall()
    print("\n##### %s: %d строк" % (p, len(rows)))
    for r in rows:
        print(" | ".join("" if v is None else str(v) for v in r))
