#!/usr/bin/env python3
# 75_rt_resolve.py: слой «случайная добыча»: заглушки-предметы (строки RT_NORM / RT_FURY / RNDTRES) -> варианты. Пишет link_rt_rows(tbl,row,col,item) в atlas_links.db
# и проверяет гипотезу: безымянные предметы в контейнерах/CRE/магазинах (name_source=noname) = заглушки из этих таблиц.
#   py 75_rt_resolve.py --export "C:\Games\IWD2_Atlas_Raw" --db atlas.db --links atlas_links.db > rt_report.txt
import argparse, collections, os, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--export", required=True); ap.add_argument("--db", required=True); ap.add_argument("--links", required=True)
ap.add_argument("--table", action="append", default=["RT_NORM", "RT_FURY", "RNDTRES"]); a = ap.parse_args()
def find(name):
    best = None
    for root, _, fs in os.walk(a.export):
        for f in fs:
            if f.upper() == name.upper() + ".2DA":
                pth = os.path.join(root, f)
                if best is None or ("override" in pth.lower() and "override" not in best.lower()): best = pth
    return best
L = sqlite3.connect(a.links); A = sqlite3.connect(a.db)
L.executescript("drop table if exists link_rt_rows; create table link_rt_rows(tbl text,row text,col int,item text); create index i_rt on link_rt_rows(row); create index i_rti on link_rt_rows(item);")
rows_all = {}
for t in a.table:
    pth = find(t)
    if not pth: print("%s: файл не найден [?]" % t); continue
    lines = [l.split() for l in open(pth, "rb").read().decode("cp1251", "replace").splitlines() if l.strip()]
    default = lines[1][0] if len(lines) > 1 and len(lines[1]) == 1 else ""
    start = 3 if default != "" else 2
    n = 0; rows = {}
    for l in lines[start:]:
        row = l[0].upper(); cells = [(i + 1, c) for i, c in enumerate(l[1:]) if c not in ("*", default)]
        rows[row] = cells
        L.executemany("insert into link_rt_rows values(?,?,?,?)", [(t, row, i, c) for i, c in cells]); n += len(cells)
    rows_all[t] = rows
    print("%s: строк %d, непустых ячеек %d, строк с 1 вариантом %d, с 2+ вариантами %d, пустых строк %d" % (t, len(rows), n, sum(1 for v in rows.values() if len(v) == 1), sum(1 for v in rows.values() if len(v) > 1), sum(1 for v in rows.values() if not v)))
L.commit()
ph = {r for rows in rows_all.values() for r in rows}
def q(c, sql): 
    try: return c.execute(sql).fetchall()
    except Exception: return []
noname = {r[0].upper() for r in q(A, "select resref from items_stats where name_source='noname'")}
used = collections.Counter()
for (it,) in q(A, "select item_resref from are_container_items"): used[("контейнеры", it.upper())] += 1
for (it,) in q(L, "select item from link_cre_item"): used[("CRE", it.upper())] += 1
for (it,) in q(A, "select item_resref from store_items"): used[("магазины", it.upper())] += 1
print("\nПроверка гипотезы (безымянные предметы = заглушки RT):")
for kind in ("контейнеры", "CRE", "магазины"):
    items = {k[1] for k in used if k[0] == kind}
    nn = items & noname; inrt = nn & ph
    print("- %s: разных предметов %d, безымянных %d, из них строк RT %d (%.0f%%); заглушек RT среди всех: %d" % (kind, len(items), len(nn), len(inrt), 100.0 * len(inrt) / len(nn) if nn else 0, len(items & ph)))
miss = sorted({k[1] for k in used if k[1] in noname and k[1] not in ph})
print("безымянные, не найденные как строки RT (%d): %s" % (len(miss), miss[:40]))
named_ph = sorted({k[1] for k in used if k[1] in ph and k[1] not in noname})
print("строки RT с обычным названием (предмет и заглушка одновременно) (%d): %s" % (len(named_ph), named_ph[:40]))
top = collections.Counter()
for (k, it), n in used.items():
    if it in ph: top[it] += n
print("\nсамые частые заглушки (контейнеры+CRE+магазины):")
for it, n in top.most_common(15):
    outs = {t: [c for _, c in rows.get(it, [])] for t, rows in rows_all.items() if it in rows}
    print("- %s ×%d: %s" % (it, n, "; ".join("%s: %d вариантов, уникальных %d" % (t, len(v), len(set(x.upper() for x in v))) for t, v in outs.items())))
