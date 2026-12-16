# -*- coding: utf-8 -*-
"""usage: py 35_find_dialog_actors.py 20NEWDER 20DERETH ... [atlas.db]
Ищет во ВСЕХ таблицах atlas.db колонки с 'dial'/'dlg' в имени и печатает строки, где значение = один из диалогов.
Показывает, какие CRE/актёры ARE и где (область) запускают нужные диалоги. Максимум 60 строк на таблицу."""
import sqlite3, sys, os
args = sys.argv[1:]
db = next((a for a in args if a.lower().endswith('.db')), r"C:\Games\IWD2_Atlas_Tools\atlas.db")
terms = [a.upper() for a in args if not a.lower().endswith('.db')]
c = sqlite3.connect(db)
tabs = [r[0] for r in c.execute("select name from sqlite_master where type in ('table','view')")]
ph = ",".join("?" * len(terms))
for t in tabs:
    cols = [r[1] for r in c.execute(f'pragma table_info("{t}")')]
    for col in cols:
        if not any(k in col.lower() for k in ('dial', 'dlg')): continue
        if t.startswith('dlg_'): continue   # сами таблицы диалогов не нужны
        try:
            rows = c.execute(f'select * from "{t}" where upper("{col}") in ({ph}) limit 60', terms).fetchall()
        except Exception as e:
            print(t, col, 'ошибка', e); continue
        if rows:
            print(f'== {t}.{col} ({len(rows)} строк); колонки: {cols}')
            for r in rows: print('  ', tuple(str(x)[:40] for x in r))
print('готово; таблиц:', len(tabs))
