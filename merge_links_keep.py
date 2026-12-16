#!/usr/bin/env python3
# merge_links_keep.py: копирует из старой atlas_links.db в новую таблицы, которые не пересобираются скриптами 50-61
# (история снимков ресурсов и ручные данные). Старая база открывается только на чтение; существующие таблицы новой не трогаются.
# Запуск: py merge_links_keep.py --old "C:\Games\IWD2_Atlas_Tools\atlas_links.db" --new "C:\Games\IWD2_Atlas_Tools\atlas_links_new.db"
import argparse, sqlite3

KEEP = ["res_registry", "export_snapshot", "res_conflicts", "res_game_layer",
        "link_var_waivers", "link_cre_embedded", "link_rt_rows"]

ap = argparse.ArgumentParser()
ap.add_argument("--old", required=True)
ap.add_argument("--new", required=True)
a = ap.parse_args()

old = sqlite3.connect("file:%s?mode=ro" % a.old.replace("\\", "/"), uri=True)
new = sqlite3.connect(a.new)
for t in KEEP:
    r = old.execute("select sql from sqlite_master where type='table' and name=?", (t,)).fetchone()
    if not r:
        print(t, "- нет в старой базе, пропуск")
        continue
    if new.execute("select 1 from sqlite_master where type='table' and name=?", (t,)).fetchone():
        print(t, "- уже есть в новой, пропуск")
        continue
    new.execute(r[0])
    cols = [c[1] for c in old.execute('pragma table_info("%s")' % t)]
    q = ",".join('"%s"' % c for c in cols)
    rows = old.execute('select %s from "%s"' % (q, t)).fetchall()
    new.executemany('insert into "%s"(%s) values(%s)' % (t, q, ",".join("?" * len(cols))), rows)
    for (s,) in old.execute("select sql from sqlite_master where type='index' and tbl_name=? and sql is not null", (t,)):
        new.execute(s)
    n_new = new.execute('select count(*) from "%s"' % t).fetchone()[0]
    print(t, "скопировано строк:", len(rows), "| в новой:", n_new)
new.commit()
print("готово")
