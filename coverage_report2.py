#!/usr/bin/env python3
# coverage_report2.py: уточняющие запросы к atlas.db (только чтение).
# Запуск: py coverage_report2.py --db "C:\Games\IWD2_Atlas_Tools\atlas.db" --export "C:\Games\IWD2_Atlas_Raw" > coverage2.txt
import argparse, os, sqlite3, collections, re

ap = argparse.ArgumentParser()
ap.add_argument("--db", required=True)
ap.add_argument("--export", default="")
a = ap.parse_args()
con = sqlite3.connect("file:%s?mode=ro" % a.db.replace("\\", "/"), uri=True)
cur = con.cursor()

def q(sql, args=()):
    try:
        return cur.execute(sql, args).fetchall()
    except Exception as e:
        return [("ERR", str(e)[:150])]

def norm(x):
    return re.sub(r"^[a-z_]+:", "", str(x).strip(), flags=re.I).upper()

def head(t):
    print("\n== %s ==" % t)

head("1. dlg_vars: access / fn / place")
for col in ("access", "fn", "place", "scope"):
    r = q('select "%s", count(*) from dlg_vars group by 1 order by 2 desc limit 12' % col)
    print(col, ":", "; ".join("%s=%s" % x for x in r))
acc = collections.defaultdict(set)
for v, ac in q("select lower(var), access from dlg_vars"):
    acc[v].add(str(ac))
pat = collections.Counter(tuple(sorted(s)) for s in acc.values())
print("уникальных (без учёта регистра):", len(acc))
for k, n in pat.most_common(10):
    print("  access %s: %d" % (k, n))

head("2. Рёбра: тип ребра, тип источника, тип цели")
for r in q("""select e.type, coalesce(s.type,'?'), coalesce(t.type,'?'), count(*)
              from graph_edges e left join graph_nodes s on s.id=e.source left join graph_nodes t on t.id=e.target
              group by 1,2,3 order by 4 desc limit 20"""):
    print(r)

head("3. Узлы типа quest: примеры")
for r in q("select id,label,degree,substr(coalesce(extra,''),1,80) from graph_nodes where type='quest' order by degree desc limit 6"):
    print(r)

head("4. Диалоги: две цепочки")
print("dlg_dialogs:", q("select count(*) from dlg_dialogs")[0][0],
      "| dialogues:", q("select count(*) from dialogues")[0][0],
      "| graph dialog:", q("select count(*) from graph_nodes where type='dialog'")[0][0])
print("parse_status:", q("select parse_status,count(*) from dialogues group by 1"))
print("layer:", q("select layer,count(*) from dlg_dialogs group by 1"))
gdl = set(norm(r[0]) for r in q("select id from graph_nodes where type='dialog'"))
gdl |= set(norm(r[0]) for r in q("select label from graph_nodes where type='dialog'") if r[0])
alld = [r[0].upper() for r in q("select dlg from dlg_dialogs")]
miss = [d for d in alld if d not in gdl]
print("диалогов нет среди узлов графа:", len(miss), "; по префиксу:",
      dict(collections.Counter(d[:2] for d in miss).most_common(12)))

head("5. Журнал, XP, предметы в переходах (только текст, не рёбра)")
print("переходов:", q("select count(*) from dlg_transitions")[0][0])
print("с journal_strref:", q("select count(*) from dlg_transitions where journal_strref is not null and journal_strref<>''")[0][0])
for kw in ("AddXP", "GiveItem", "SetGlobal", "TakePartyItem", "AddJournal", "ReputationInc", "GiveGold", "StartStore", "CreateCreature"):
    print(kw, q("select count(*) from dlg_transitions where action like ?", ("%" + kw + "%",))[0][0])

head("6. ARE: актёры и регионы")
print("актёров:", q("select count(*) from are_actors")[0][0], "; уникальных CRE:", q("select count(distinct cre_ref) from are_actors")[0][0])
print("актёров с CRE не из creatures_stats:", q("select count(*) from are_actors where upper(cre_ref) not in (select upper(resref) from creatures_stats)")[0][0])
print("регионов с target_area:", q("select count(*) from are_regions where target_area is not null and target_area<>''")[0][0], "из", q("select count(*) from are_regions")[0][0])
print("locations с area_script:", q("select count(*) from locations where area_script is not null and area_script<>''")[0][0], "из", q("select count(*) from locations")[0][0])

head("7. Файлы экспорта против базы")
if a.export and os.path.isdir(a.export):
    def names(sub, ext):
        d = os.path.join(a.export, sub)
        if not os.path.isdir(d):
            return set()
        return set(os.path.splitext(f)[0].upper() for f in os.listdir(d) if f.lower().endswith(ext))
    for sub in ("spec_export", "override"):
        itm = names(sub, ".itm")
        have = set(r[0].upper() for r in q("select resref from items_stats"))
        m = sorted(itm - have)
        print("%s ITM: файлов %d, нет в items_stats %d; примеры: %s" % (sub, len(itm), len(m), ", ".join(m[:15])))
    baf = names("spec_export", ".baf")
    sc = set(norm(r[0]) for r in q("select id from graph_nodes where type='script'"))
    sc |= set(norm(r[0]) for r in q("select label from graph_nodes where type='script'") if r[0])
    m = sorted(baf - sc)
    print("BAF: файлов %d, нет среди узлов script %d; примеры: %s" % (len(baf), len(m), ", ".join(m[:15])))
    pats = ("AREA", "WORLDMAP", "WMAP", "ALLEG", "EA.", "FACTION", "REPUTAT", "JOURNAL", "QUEST")
    found = []
    for root, _, fs in os.walk(a.export):
        for f in fs:
            u = f.upper()
            if any(p in u for p in pats) and not u.endswith((".PNG", ".MOS", ".BAF", ".BCS", ".D", ".CRE")):
                found.append(os.path.relpath(os.path.join(root, f), a.export))
    print("файлы с именами карты/фракций/репутации:", "; ".join(sorted(found)[:30]))
else:
    print("--export не задан")
con.close()
