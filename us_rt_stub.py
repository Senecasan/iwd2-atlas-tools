# -*- coding: utf-8 -*-
"""Только чтение. Есть ли у ключей RT одноимённые ITM-заглушки (items_stats), и какие.
py us_rt_stub.py "<atlas.db>" "<atlas_links.db>" > отчёт.txt"""
import sqlite3, sys, re, collections
if len(sys.argv) < 3: sys.exit(__doc__)
c = sqlite3.connect("file:%s?mode=ro" % sys.argv[1].replace("\\", "/"), uri=True)
c.execute("attach database 'file:%s?mode=ro' as b" % sys.argv[2].replace("\\", "/"))
keys = {}
for t, r in c.execute('select tbl, "row" from b.link_rt_rows'):
    keys.setdefault(str(r).upper(), set()).add(t)
items = {str(r[0]).upper(): r[1:] for r in c.execute("select resref, name_source, item_type, name from main.items_stats")}
world = set()
for t, f in (("link_cre_item", "item", "b"), ("are_container_items", "item_resref", "main"), ("are_ground_items", "item_resref", "main"), ("store_items", "item_resref", "main"))[:0] or ():
    pass
for t, f, s in (("link_cre_item", "item", "b"), ("are_container_items", "item_resref", "main"), ("are_ground_items", "item_resref", "main"), ("store_items", "item_resref", "main")):
    for (v,) in c.execute('select "%s" from %s."%s"' % (f, s, t)):
        if v: world.add(str(v).upper())
has = {k for k in keys if k in items}
no = sorted(k for k in keys if k not in items)
print("Ключей RT:", len(keys), "| с ITM-заглушкой в items_stats:", len(has), "| без:", len(no))
print("name_source у ключей с заглушкой:", dict(collections.Counter(items[k][0] for k in has)))
print("item_type у ключей с заглушкой:", dict(collections.Counter(items[k][1] for k in has)))
pre = lambda s: re.sub(r"\d.*$", "", s)[:6]
print("\nПрефиксы ключей С заглушкой:", dict(collections.Counter(pre(k) for k in has).most_common(15)))
print("Префиксы ключей БЕЗ заглушки:", dict(collections.Counter(pre(k) for k in no).most_common(15)))
used_no = sorted(k for k in no if k in world)
print("\nКлючи БЕЗ заглушки, но встречающиеся в мире (CRE/ARE/магазины): %d из %d" % (len(used_no), len(no)))
print(", ".join(used_no))
used_has = sorted(k for k in has if k in world)
print("Ключи С заглушкой в мире: %d" % len(used_has))
print("Пример заглушек:", [(k,) + tuple(items[k]) for k in sorted(has)[:8]])
