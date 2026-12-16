#!/usr/bin/env python3
# 56_death_vars.py (v2): связывает *_DEAD с полями CRE по правилу движка (iwd2r CGameSprite::sub_6F5330).
# death1 = имя скрипта (0x394), f_dead = флаг 0x29D, f_kill = флаг 0x29E, death2 = death variable (0x2AA), death3 = kill variables "A:B" (0x2CA).
# Только чтение. Запуск (после 52_parse_cre.py):
#   py 56_death_vars.py --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > death_report.txt
import argparse, collections, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); a = ap.parse_args()
db = sqlite3.connect("file:%s?mode=ro" % a.links.replace("\\", "/"), uri=True)
Q = lambda s, p=(): db.execute(s, p).fetchall()
U = lambda x: (x or "").strip().upper()

reads, writes = collections.defaultdict(set), collections.defaultdict(set)
for v, t, s, ac in Q("select var,src_type,src,access from link_var_usage"):
    (writes if ac == "write" else reads)[v.upper()].add("%s:%s" % (t, s))

rows = Q("select resref,death1,death2,death3,f_dead,f_kill from link_cre")
print("== 1. Флаги (проверка смещений 0x29D/0x29E) ==")
print("f_dead:", dict(collections.Counter(r[4] for r in rows)), "| f_kill:", dict(collections.Counter(r[5] for r in rows)))
print("CRE с f_kill=1 (ожидание по форуму G3: почти только 20CARCWL):", [r[0] for r in rows if r[5]][:15])
print("f_dead=1 и пустое имя скрипта:", [r[0] for r in rows if r[4] and not U(r[1])][:10])
print("death2 непустой: %d; из них оканчивается _DEAD: %d" % (
    sum(1 for r in rows if U(r[2])), sum(1 for r in rows if U(r[2]).endswith("_DEAD"))))
print("death3 непустой: %d; примеры: %s" % (sum(1 for r in rows if U(r[3])), [(r[0], r[3]) for r in rows if U(r[3])][:6]))

by_script = collections.defaultdict(list)   # <script>_DEAD при f_dead=1
by_dv = collections.defaultdict(list)       # death variable
by_kv = collections.defaultdict(list)       # kill variables
by_script_off = collections.defaultdict(list)  # <script>_DEAD при f_dead=0
for res, sn, d2, d3, fd, fk in rows:
    if U(sn):
        (by_script if fd else by_script_off)[U(sn) + "_DEAD"].append(res)
    if U(d2):
        by_dv[U(d2)].append(res)
    for part in U(d3).split(":"):
        if part:
            by_kv[part].append(res)

nw = sorted(v for v in reads if v not in writes and v.endswith("_DEAD"))
print("\n== 2. Читаемые *_DEAD без писателя в скриптах/диалогах: %d ==" % len(nw))
cl = collections.defaultdict(list)
for v in nw:
    if v in by_script: k = "A: имя скрипта + флаг=1"
    elif v in by_dv: k = "B: death variable CRE"
    elif v in by_kv: k = "C: kill variable CRE"
    elif v in by_script_off: k = "D: имя скрипта есть, но ФЛАГ=0 (переменная не ставится)"
    else: k = "E: не объяснено"
    cl[k].append(v)
for k in sorted(cl):
    print("%s: %d" % (k, len(cl[k])))
for k in sorted(cl):
    if k[0] in "DE":
        print("\n-- %s --" % k)
        for v in cl[k]:
            core = v[:-5]
            near = [r[0] + "/" + (r[1] or "") for r in rows if core and (core in U(r[1]) or U(r[1]) in core and U(r[1])) ][:3]
            print("  %s | читают: %s | рядом по имени скрипта: %s | D-вариант: %s" % (
                v, ",".join(sorted(reads[v]))[:60], near, by_script_off.get(v, [])[:3]))

print("\n== 3. Кандидаты главы 1 ==")
for v in ("10SWIFTH_DEAD", "10SWIFT_DEAD", "12GABLE_DEAD", "12KADENC_DEAD", "MAGDR_DEAD", "BLACK_GEOFFREY_DEAD", "60GERBASH_DEAD", "41ZACK_DEAD"):
    print("%s: читают %s; писатели %s; script+флаг1 %s; флаг0 %s; death var %s" % (
        v, sorted(reads.get(v, []))[:4], sorted(writes.get(v, []))[:3], by_script.get(v, [])[:3],
        by_script_off.get(v, [])[:3], by_dv.get(v, [])[:3]))

print("\n== 4. Двойные писатели: переменная пишется и скриптом, и CRE ==")
both = [v for v in reads if v in writes and (v in by_script or v in by_dv)]
print(len(both), both[:15])

# ---- v3: разбор необъяснённых (E) через имя актёра ARE и «странные» имена переменных ----
import re
actors = collections.defaultdict(list)
for area, name, cre in Q("select area,name,cre from link_are_actor where name<>''"):
    actors[U(name)].append((area, cre))
crerow = {r[0].upper(): r for r in rows}
print("\n== 5. Необъяснённые (E): актёр ARE с таким именем и флаг его CRE ==")
cnt = collections.Counter()
for v in cl.get("E: не объяснено", []):
    core = v[:-5]
    ac = actors.get(core, [])
    if not ac:
        cnt["нет актёра с таким именем"] += 1
        print("  %-30s актёра нет" % v)
        continue
    for area, cre in ac[:2]:
        r = crerow.get(U(cre))
        fd = r[4] if r else None
        cnt["актёр ARE есть, f_dead=%s" % fd] += 1
        print("  %-30s актёр %s/%s | имя скрипта CRE %s | f_dead=%s | death var %r | kill %r" % (
            v, area, cre, r[1] if r else None, fd, r[2] if r else None, r[3] if r else None))
print("итого:", dict(cnt))

print("\n== 6. Death/kill variable с пробелами или недопустимыми символами (кандидаты на опечатки) ==")
for res, sn, d2, d3, fd, fk in rows:
    for lab, x in (("death2", d2), ("death3", d3)):
        for part in (x or "").split(":"):
            if part and re.search(r"[^A-Za-z0-9_]", part):
                print("  %s %s = %r -> ожидалась бы переменная %r; читается ли такая: %s" % (
                    res, lab, part, part.upper(), part.upper() in reads))

print("\n== 7. Группа C (kill variable) и B (death variable): кто пишет ==")
for k in sorted(cl):
    if k[0] in "BC":
        print("  %s: %s" % (k, ", ".join("%s<-%s" % (v, (by_kv if k[0] == "C" else by_dv)[v][0]) for v in cl[k][:12])))
