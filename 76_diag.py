import sqlite3, argparse, sys
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("--db", required=True)
ap.add_argument("--links", required=True)
a = ap.parse_args()

def conn(p):
    c = sqlite3.connect("file:%s?mode=ro" % p.replace("\\", "/"), uri=True)
    return c

for name, p in (("atlas.db", a.db), ("atlas_links.db", a.links)):
    c = conn(p)
    print("##", name)
    tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table' order by 1")]
    print("таблиц:", len(tabs))
    for t in tabs:
        if t.startswith(("link_rt", "link_dlg_effect", "items_stats")):
            n = c.execute('select count(*) from "%s"' % t).fetchone()[0]
            cols = [r[1] for r in c.execute('pragma table_info("%s")' % t)]
            print("-", t, n, cols)
    print("link_rt_rows есть:", "link_rt_rows" in tabs)

L = conn(a.links)
tabs = [r[0] for r in L.execute("select name from sqlite_master where type='table'")]
if "link_dlg_effect" in tabs:
    cols = [r[1] for r in L.execute("pragma table_info(link_dlg_effect)")]
    print("\n## link_dlg_effect: item_take, диалог 10REIG (сырые строки)")
    for r in L.execute("select * from link_dlg_effect where upper(dlg)='10REIG' and kind like 'item%' limit 12") if "dlg" in cols else []:
        print(r)
    if "dlg" not in cols:
        print("колонки:", cols, "- нет 'dlg', нужно показать схему")
    print("\n## 30ENNELI / 40YURST: item_take")
    if "dlg" in cols:
        for d in ("30ENNELI", "40YURST", "60GERBA2"):
            for r in L.execute("select * from link_dlg_effect where upper(dlg)=? and kind='item_take' limit 4", (d,)):
                print(r)
