# -*- coding: utf-8 -*-
"""Покрытие CRE: сколько CRE из актёров ARE отсутствует в link_cre (нет разобранного файла CRE).
Запуск: py us_cre_coverage.py "C:\\Games\\IWD2_Atlas_Tools\\atlas_links.db"   (только чтение)"""
import sqlite3, sys
if len(sys.argv) < 2:
    sys.exit(__doc__)
con = sqlite3.connect("file:%s?mode=ro" % sys.argv[1].replace("\\", "/"), uri=True)
cur = con.cursor()
n_cre = cur.execute("select count(*) from link_cre").fetchone()[0]
n_act = cur.execute("select count(*) from link_are_actor").fetchone()[0]
print("link_cre: %d строк; link_are_actor: %d строк" % (n_cre, n_act))
dist = cur.execute("select count(distinct upper(cre)) from link_are_actor where cre is not null and cre<>''").fetchone()[0]
miss = cur.execute("select count(distinct upper(a.cre)) from link_are_actor a left join link_cre c on upper(c.resref)=upper(a.cre) "
                   "where a.cre is not null and a.cre<>'' and c.resref is null").fetchone()[0]
print("различных CRE в актёрах ARE: %d; из них нет в link_cre: %d" % (dist, miss))
print("\nпо областям (актёров всего | CRE нет в link_cre):")
for a in ("AR5300", "AR6051", "AR6001", "AR1200", "AR1000"):
    r = cur.execute("select count(*), sum(case when c.resref is null then 1 else 0 end) from link_are_actor x "
                    "left join link_cre c on upper(c.resref)=upper(x.cre) where x.area=?", (a,)).fetchone()
    print(a, "|", r[0], "|", r[1])
print("\nпримеры отсутствующих CRE (до 15):")
for r in cur.execute("select distinct upper(a.cre) from link_are_actor a left join link_cre c on upper(c.resref)=upper(a.cre) "
                     "where a.cre is not null and a.cre<>'' and c.resref is null order by 1 limit 15"):
    print(r[0])
con.close()
