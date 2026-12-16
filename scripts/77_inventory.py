#!/usr/bin/env python3
# 77_inventory.py: инвентарь магазина (--store) / существа (--cre) / существ области (--area) с разворотом заглушек RT_* (нужен 75_rt_resolve.py).
#   py 77_inventory.py --db atlas.db --links atlas_links.db --store 11OSWALD [--store ...] | --cre 10MAGDR | --area AR1001 [--out inv.md]
import argparse, collections, sqlite3, sys
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--links", required=True)
ap.add_argument("--store", action="append", default=[]); ap.add_argument("--cre", action="append", default=[]); ap.add_argument("--area", action="append", default=[]); ap.add_argument("--out"); a = ap.parse_args()
if not (a.store or a.cre or a.area): sys.exit("нужен --store, --cre или --area")
A = sqlite3.connect(a.db); L = sqlite3.connect(a.links)
def q(c, sql, args=()):
    try: return c.execute(sql, args).fetchall()
    except Exception: return []
out = []
def p(s=""): out.append(s)
def table(head, rows):
    p("| " + " | ".join(head) + " |"); p("|" + "---|" * len(head))
    for r in rows: p("| " + " | ".join(str(x if x not in (None, "") else "") for x in r) + " |")
nm = {r[0].upper(): (r[1], r[2], r[3]) for r in q(A, "select resref,coalesce(name,''),price,item_type from items_stats")}
rt = collections.defaultdict(lambda: collections.defaultdict(list))
for t, r, it in q(L, "select tbl,row,item from link_rt_rows"): rt[r.upper()][t].append(it)
if not rt: p("ВНИМАНИЕ: link_rt_rows пуста/нет: сначала 75_rt_resolve.py; заглушки не развёрнуты [?]\n")
def nice(res):
    n = nm.get(res.upper()); return "%s «%s»" % (res, n[0]) if n and n[0] else res
def variants(res):
    d = rt.get(res.upper())
    if not d: return ""
    grp = collections.OrderedDict()
    for t in sorted(d):
        c = collections.Counter(d[t]); tx = ", ".join("%s%s" % (nice(k), " x%d" % n if n > 1 else "") for k, n in c.most_common(6)); grp.setdefault(tx, []).append(t)
    return " ; ".join("%s: %s" % ("=".join(ts), tx) for tx, ts in grp.items())
def inv(rows, head):
    rows2 = [r + (variants(r[0]),) for r in rows]; ns = sum(1 for r in rows2 if r[-1])
    p("предметов %d, заглушек RT %d [F; подмена движком [H]]" % (len(rows), ns))
    table(head + ["варианты RT_*"], [(nice(r[0]),) + tuple(r[1:]) for r in rows2])
p("# Инвентарь с разворотом заглушек RT_*"); p("Метки: [F] из БД, [H] подмена заглушки движком не проверена, [?] неизвестно.")
for s in a.store:
    s = s.upper(); p("\n## Магазин %s" % s)
    inv(q(A, "select item_resref,quantity,price,action from store_items where upper(store_resref)=?", (s,)), ["предмет", "кол-во", "цена (в магазине)", "действие"]); p()
for c in a.cre:
    c = c.upper(); p("\n## CRE %s" % c)
    pl = q(L, "select area,name from link_are_actor where upper(cre)=?", (c,)); p("стоит: " + ("; ".join("%s/%s" % x for x in pl[:6]) or "не размещён в ARE [?]"))
    inv(q(L, "select item,slot from link_cre_item where upper(cre)=?", (c,)), ["предмет", "слот"]); p()
for ar in a.area:
    ar = ar.upper(); p("\n## Область %s: инвентарь существ" % ar)
    cres = collections.Counter(r[0].upper() for r in q(L, "select cre from link_are_actor where upper(area)=? and cre is not null and cre!=''", (ar,)))
    for c, n in sorted(cres.items()):
        rows = q(L, "select item,slot from link_cre_item where upper(cre)=?", (c,))
        if not rows: continue
        p("\n### %s (экземпляров в области: %d)" % (c, n)); inv(rows, ["предмет", "слот"])
    p()
txt = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt); print("записано", a.out)
else: print(txt)
