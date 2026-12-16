# -*- coding: utf-8 -*-
"""usage: py 36_graph_links.py TERM1 TERM2 ... [atlas.db]
1) типы рёбер graph_edges; 2) рёбра, где source/target содержит TERM; 3) области актёров ARE, у которых cre_ref начинается с TERM.
Вывод короткий (до 60 строк на блок)."""
import sqlite3, sys
args = sys.argv[1:]
db = next((a for a in args if a.lower().endswith('.db')), r"C:\Games\IWD2_Atlas_Tools\atlas.db")
terms = [a.upper() for a in args if not a.lower().endswith('.db')]
c = sqlite3.connect(db)
print('== типы рёбер:', c.execute('select type,count(*) from graph_edges group by type order by 2 desc').fetchall())
print('== рёбра с терминами:')
seen = set()
for t in terms:
    for r in c.execute("select source,target,type from graph_edges where upper(source) like ? or upper(target) like ? limit 60", (f'%{t}%', f'%{t}%')):
        if r not in seen:
            seen.add(r); print('  ', r)
print('== актёры ARE (cre_ref -> области):')
for t in terms:
    rows = c.execute("select cre_ref, group_concat(distinct location) from are_actors where upper(cre_ref) like ? group by cre_ref limit 60", (f'{t}%',)).fetchall()
    for r in rows: print('  ', r)
