# -*- coding: utf-8 -*-
"""Только чтение. Проверка гипотезы: «предметы» USAH*/USRTHF*/00RTHF*/... — это имена СТРОК таблиц случайной добычи (RT_NORM/RT_FURY).
Использование: py us_rt_check.py "<atlas.db>" "<atlas_links.db>" "<папка 2_logic>" > отчёт.txt"""
import sqlite3, sys, os, re, collections
if len(sys.argv) < 4:
    sys.exit(__doc__)
d1, d2, folder = sys.argv[1:4]
c = sqlite3.connect("file:%s?mode=ro" % d1.replace("\\", "/"), uri=True)
c.execute("attach database 'file:%s?mode=ro' as b" % d2.replace("\\", "/"))
have = {}
for sch in ("main", "b"):
    for (t,) in c.execute("select name from %s.sqlite_master where type in ('table','view')" % sch):
        have.setdefault(t, sch)
def S(t, f):
    return {str(r[0]).upper() for r in c.execute('select "%s" from %s."%s"' % (f, have[t], t)) if r[0]}
known = S("items_stats", "resref")
rows = S("link_rt_rows", "row")
tbls = sorted({r[0] for r in c.execute('select distinct tbl from %s."link_rt_rows"' % have["link_rt_rows"])})
print("Таблицы RT:", tbls, "| строк-ключей:", len(rows))
world = set()
for t, f in (("link_cre_item", "item"), ("are_container_items", "item_resref"), ("are_ground_items", "item_resref"), ("store_items", "item_resref")):
    world |= S(t, f)
miss = sorted(w for w in world if w not in known)
cls = collections.defaultdict(list)
for w in miss:
    if w in rows: cls["строка RT (не предмет)"].append(w)
    elif w.startswith("00C"): cls["врождённый 00C*"].append(w)
    else: cls["иное"].append(w)
print("\n### Мир: resref без строки в items_stats: %d" % len(miss))
for k, v in cls.items():
    print("%s: %d" % (k, len(v)))
print("иное:", ", ".join(cls["иное"]))
vals = S("link_rt_rows", "item")
res = collections.defaultdict(list)
for v in sorted(vals):
    if v in known: res["есть в items_stats"].append(v)
    elif "00" + v in known: res["есть с префиксом 00"].append(v)
    elif v in rows: res["ссылка на другую строку RT"].append(v)
    else: res["нет нигде"].append(v)
print("\n### Значения в таблицах RT (уникальных %d):" % len(vals))
for k, v in res.items():
    print("%s: %d" % (k, len(v)))
print("нет нигде:", ", ".join(res["нет нигде"]))
rx = re.compile(r'(GiveItemCreate|CreateItem|GiveItem|PartyHasItem|TakePartyItem\w*|HasItem\w*|DestroyItem|Contains)\s*\(\s*"([^"]+)"', re.I)
dl = collections.defaultdict(set)
for fn in os.listdir(folder):
    if fn.lower().endswith((".baf", ".d")):
        for m in rx.finditer(open(os.path.join(folder, fn), encoding="utf-8", errors="replace").read()):
            dl[m.group(2).upper()].add(os.path.splitext(fn)[0].upper())
hit = sorted(r for r in dl if r in rows)
print("\n### Resref из D/BAF, которые являются строками RT: %d из %d" % (len(hit), len(dl)))
for r in hit:
    print(r, "|", ",".join(sorted(dl[r]))[:100])
