#!/usr/bin/env python3
# 73_find_item.py: где в игре предмет (по resref): контейнеры, земля, носители CRE (и где они стоят), магазины, награды диалогов, действия скриптов.
#   py 73_find_item.py --db atlas.db --links atlas_links.db --item 00POTN04 --item USHFPN04 [--out items.md]
import argparse, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--links", required=True)
ap.add_argument("--item", action="append", required=True); ap.add_argument("--out"); a = ap.parse_args()
A = sqlite3.connect(a.db); L = sqlite3.connect(a.links)
def q(c, sql, args=()):
    try: return c.execute(sql, args).fetchall()
    except Exception as e: return []
out = []
def p(s=""): out.append(s)
class Cut(list): pass
def cut(rows, n):
    c = Cut(rows[:n]); c.total = len(rows); return c
def table(head, rows):
    _table0(head, rows)
    if getattr(rows, "total", len(rows)) > len(rows): p("… показано %d из %d (ПОКАЗАНЫ НЕ ВСЕ: увеличьте --max)" % (len(rows), rows.total))
def _table0(head, rows):
    p("| " + " | ".join(head) + " |"); p("|" + "---|" * len(head))
    for r in rows: p("| " + " | ".join(str(x if x not in (None, "") else "") for x in r) + " |")
p("# Где предмет"); p("Только чтение БД. Метки: [F] из БД, [?] не найдено/неизвестно.")
for it in a.item:
    it = it.upper(); p("\n## %s" % it)
    st = q(A, "select name,name_source,item_type,price,weight,effects from items_stats where upper(resref)=?", (it,))
    p("items_stats (name, name_source, item_type, price, weight, effects): " + (str(st[0])[:400] if st else "нет в items_stats [?]"))
    r = q(A, "select location,container_name from are_container_items where upper(item_resref)=?", (it,)); p("\n### Контейнеры ARE [F] (%d)" % len(r)); table(["область", "контейнер"], cut(r, 40))
    r = q(A, "select location,x,y from are_ground_items where upper(item_resref)=?", (it,)); p("\n### На земле [F] (%d)" % len(r)); table(["область", "x", "y"], cut(r, 40))
    r = q(L, "select cre,slot from link_cre_item where upper(item)=?", (it,)); rows = []
    for cre, slot in r:
        pl = q(L, "select area,name from link_are_actor where cre=?", (cre,)); rows.append((cre, slot, "; ".join("%s/%s" % x for x in pl[:4]) or "не размещён в ARE [?]"))
    p("\n### Носят существа [F link_cre_item] (%d)" % len(r)); table(["CRE", "слот", "где стоит"], cut(rows, 40))
    r = q(A, "select store_resref,quantity,price,action from store_items where upper(item_resref)=?", (it,)); p("\n### Магазины [F] (%d)" % len(r)); table(["магазин", "кол-во", "цена", "действие"], cut(r, 40))
    r = q(L, "select dlg,state,idx,kind,arg1,arg2,arg3 from link_dlg_effect where upper(arg1)=? and kind like 'item%'", (it,)); p("\n### Диалоги: выдача/изъятие [F link_dlg_effect] (%d)" % len(r)); table(["диалог", "состояние", "реплика", "вид", "arg1 (сырой)", "arg2", "arg3"], cut(r, 40))
    r = q(L, "select script,block,kind,fn,arg1,arg2,arg3 from link_script_effect where upper(arg1)=? or upper(arg2)=? or upper(arg3)=?", (it, it, it)); p("\n### Скрипты [F link_script_effect] (%d)" % len(r)); table(["скрипт", "блок", "kind", "fn", "arg1", "arg2", "arg3"], cut(r, 40))
    r = q(L, "select script,block,kind,fn,arg1 from link_script_ref where upper(arg1)=?", (it,)); p("\n### Ссылки скриптов [F link_script_ref] (%d)" % len(r)); table(["скрипт", "блок", "kind", "fn", "arg1"], cut(r, 40))
    # через заглушки случайной добычи (нужен 75_rt_resolve.py)
    rt = q(L, "select tbl,row,count(*) from link_rt_rows where upper(item)=? group by tbl,row", (it,))
    p("\n### Через заглушки RT_* [F link_rt_rows; подмена движком [H]] (%d)" % len(rt)); rows = []
    for tbl, row, n in rt:
        tot = q(L, "select count(*) from link_rt_rows where tbl=? and row=?", (tbl, row))[0][0]
        cont = q(A, "select location,container_name from are_container_items where upper(item_resref)=?", (row,))
        cre = q(L, "select cre,slot from link_cre_item where upper(item)=?", (row,))
        sto = q(A, "select store_resref from store_items where upper(item_resref)=?", (row,))
        rows.append((tbl, row, "%d из %d ячеек" % (n, tot), len(cont), ", ".join(sorted({c[0] for c in cont})[:8]), len(cre), len(sto), ", ".join(sorted({x[0] for x in sto})[:8])))
    table(["таблица", "заглушка", "предмет в ячейках", "контейнеров", "области", "слотов CRE", "магазинов", "магазины"], cut(rows, 40))
txt = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt); print("записано", a.out)
else: print(txt)
