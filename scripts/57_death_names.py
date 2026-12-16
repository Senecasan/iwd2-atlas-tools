#!/usr/bin/env python3
# 57_death_names.py: чьё имя движок использует для <NAME>_DEAD: имя скрипта CRE (0x394) или имя актёра ARE?
# Берёт все размещённые CRE с f_dead=1 и смотрит, какую из двух переменных реально читают скрипты/диалоги.
#   py 57_death_names.py --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > names_report.txt
import argparse, collections, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); a = ap.parse_args()
db = sqlite3.connect("file:%s?mode=ro" % a.links.replace("\\", "/"), uri=True)
Q = lambda s, p=(): db.execute(s, p).fetchall()
U = lambda x: (x or "").strip().upper()
reads = set(U(r[0]) for r in Q("select var from link_var_usage where access='read'"))
writes = set(U(r[0]) for r in Q("select var from link_var_usage where access='write'"))
cre = {U(r[0]): r for r in Q("select resref,death1,death2,death3,f_dead from link_cre")}
cls = collections.defaultdict(list)
for area, name, cr in Q("select area,name,cre from link_are_actor"):
    r = cre.get(U(cr))
    if not r or not r[4]:
        continue
    an, sn = U(name), U(r[1])
    va, vs = an + "_DEAD", sn + "_DEAD"
    ra, rs = va in reads, vs in reads
    if an == sn:
        k = "имя актёра = имя скрипта" + (", читается" if ra else ", не читается")
    elif an == "":
        k = "имя актёра пустое" + (", читается %s_DEAD по скрипту" % "" if rs else ", не читается")
    elif ra and not rs:
        k = "читается ТОЛЬКО по имени актёра ARE"
    elif rs and not ra:
        k = "читается ТОЛЬКО по имени скрипта CRE"
    elif ra and rs:
        k = "читаются ОБЕ"
    else:
        k = "не читается ни одна"
    cls[k].append("%s/%s: актёр %s, скрипт %s" % (area, cr, name, r[1]))
print("размещённые CRE с f_dead=1 по классам:")
for k, v in sorted(cls.items(), key=lambda kv: -len(kv[1])):
    print("  %s: %d" % (k, len(v)))
for k in ("читается ТОЛЬКО по имени актёра ARE", "читается ТОЛЬКО по имени скрипта CRE", "читаются ОБЕ"):
    print("\n-- %s (%d) --" % (k, len(cls.get(k, []))))
    for x in cls.get(k, [])[:40]:
        print("  " + x)
