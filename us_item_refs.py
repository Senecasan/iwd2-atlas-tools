# -*- coding: utf-8 -*-
"""Только чтение. Сверка предметов из D/BAF с таблицами атласа + проверка целостности items_stats.
Использование: py us_item_refs.py "<atlas.db>" "<atlas_links.db>" "<папка 2_logic>" > отчёт.txt
Таблицы ищутся в обеих БД автоматически."""
import sqlite3, sys, os, re, collections
if len(sys.argv) < 4:
    sys.exit(__doc__)
d1, d2, folder = sys.argv[1], sys.argv[2], sys.argv[3]
c = sqlite3.connect("file:%s?mode=ro" % d1.replace("\\", "/"), uri=True)
c.execute("attach database 'file:%s?mode=ro' as b" % d2.replace("\\", "/"))
have = {}
for sch in ("main", "b"):
    for (t,) in c.execute("select name from %s.sqlite_master where type in ('table','view')" % sch):
        have.setdefault(t, sch)
def q(t):
    return '%s."%s"' % (have[t], t) if t in have else None
def col(t, field):
    if t not in have:
        print("!! нет таблицы", t)
        return set()
    return {str(r[0]).upper() for r in c.execute('select "%s" from %s' % (field, q(t))) if r[0]}
print("Таблицы: " + ", ".join("%s:%s" % (t, "atlas.db" if have[t] == "main" else "atlas_links.db") for t in ("items_stats", "link_cre_item", "are_container_items", "are_ground_items", "store_items", "link_rt_rows") if t in have))
known = col("items_stats", "resref")
where = collections.defaultdict(set)
for name, t, f in (("cre", "link_cre_item", "item"), ("container", "are_container_items", "item_resref"),
                   ("ground", "are_ground_items", "item_resref"), ("store", "store_items", "item_resref"), ("rt", "link_rt_rows", "item")):
    for r in col(t, f):
        where[r].add(name)
print("\n### Целостность items_stats")
if "items_stats" in have:
    n = c.execute("select count(*), count(distinct upper(resref)) from %s" % q("items_stats")).fetchone()
    print("строк %d, уникальных resref %d" % n)
    print("пустое имя:", c.execute("select count(*) from %s where name is null or trim(name)=''" % q("items_stats")).fetchone()[0])
    print("name_source:", c.execute("select name_source, count(*) from %s group by 1 order by 2 desc" % q("items_stats")).fetchall())
    print("item_type (топ 8):", c.execute("select item_type, count(*) from %s group by 1 order by 2 desc limit 8" % q("items_stats")).fetchall())
used = set().union(*[col(t, f) for t, f in (("link_cre_item", "item"), ("are_container_items", "item_resref"), ("are_ground_items", "item_resref"), ("store_items", "item_resref"), ("link_rt_rows", "item"))])
miss_used = sorted(r for r in used if r not in known and r)
print("предметов в мире (у существ/в контейнерах/магазинах/на земле/в таблицах добычи) без строки в items_stats: %d" % len(miss_used))
print(", ".join(miss_used))
if "res_registry" in have:
    try:
        itm = {os.path.splitext(str(r[0]))[0].upper() for r in c.execute("select resref from %s where lower(ext)='.itm'" % q("res_registry"))}
        print("ITM-файлов в res_registry:", len(itm), "| не в items_stats:", len(itm - known))
        print("--- ITM из res_registry, которых нет в items_stats (строки реестра):")
        rows = c.execute("select * from %s where lower(ext)='.itm'" % q("res_registry")).fetchall()
        for r in rows:
            if str(r[1]).upper() not in known:
                print(" | ".join(str(x) for x in r[:6]))
    except Exception as e:
        print("res_registry без resref/ext:", e)
FN = r'(PartyHasItemIdentified|PartyHasItem|HasItemEquiped|HasItem|Contains|GiveItemCreate|GiveItem|TakePartyItemNum|TakePartyItemAll|TakePartyItemRange|TakePartyItem|CreateItemNumGlobal|CreateItem|TakeItemReplace|TakeItemListParty|DestroyItem|UseItem)'
rx = re.compile(FN + r'\s*\(\s*"([^"]+)"(?:\s*,\s*"([^"]+)")?', re.I)
refs = collections.defaultdict(lambda: collections.defaultdict(set))
for fn in os.listdir(folder):
    if not fn.lower().endswith((".baf", ".d")):
        continue
    txt = open(os.path.join(folder, fn), encoding="utf-8", errors="replace").read()
    for m in rx.finditer(txt):
        f = m.group(1)
        args = (m.group(2), m.group(3)) if f.lower() == "takeitemreplace" else (m.group(2),)
        for s in args:
            if s and re.fullmatch(r"[0-9A-Za-z_]{3,8}", s) and s.upper() not in ("LOCALS", "GLOBAL", "MYAREA"):
                refs[s.upper()][f.lower()].add(os.path.splitext(fn)[0].upper())
print("\nУникальных resref в D/BAF:", len(refs))
missing = sorted(r for r in refs if r not in known)
print("\n### Нет в items_stats (%d):" % len(missing))
for r in missing:
    print(r, "|", ",".join(sorted(refs[r])), "|", ",".join(sorted({d for v in refs[r].values() for d in v}))[:120])
print("\n### Выдаются диалогами/скриптами, но нигде не лежат в мире (%s):" % "награды")
for r in sorted(refs):
    if r in known and not where.get(r) and any(k.startswith(("give", "create")) for k in refs[r]):
        print(r, "|", ",".join(sorted(refs[r])), "|", ",".join(sorted({d for v in refs[r].values() for d in v}))[:120])
