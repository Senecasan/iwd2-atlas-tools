# -*- coding: utf-8 -*-
"""Сколько актёров ARE со встроенным CRE (embedded=1) в областях, где читаются AR*_KILL_*.
Запуск: py us_embedded_check.py "C:\\Games\\IWD2_Atlas_Tools\\atlas_links.db"   (только чтение)"""
import sqlite3, sys
AREAS = ("AR5300", "AR6051", "AR6001")
if len(sys.argv) < 2:
    sys.exit(__doc__)
con = sqlite3.connect("file:%s?mode=ro" % sys.argv[1].replace("\\", "/"), uri=True)
cur = con.cursor()
print("area | всего актёров | со встроенным CRE (embedded=1) | cre пустой")
for a in AREAS:
    r = cur.execute("select count(*), sum(case when embedded=1 then 1 else 0 end), "
                    "sum(case when cre is null or cre='' then 1 else 0 end) "
                    "from link_are_actor where area=?", (a,)).fetchone()
    print(a, "|", r[0], "|", r[1], "|", r[2])
print("\nпримеры встроенных (до 8 на область): area | idx | name | cre | embedded")
for a in AREAS:
    for row in cur.execute("select area, idx, name, cre, embedded from link_are_actor "
                           "where area=? and embedded=1 limit 8", (a,)):
        print(" | ".join(str(v) for v in row))
con.close()
