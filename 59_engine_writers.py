#!/usr/bin/env python3
# 59_engine_writers.py: слой «писатели движка». Добавляет в link_var_usage записи о переменных, которые ставит сам движок при смерти существа.
# Правило [F iwd2r CGameSprite::sub_6F5330; V по сейву 2026-11-20]:
#   death variable (CRE 0x2AA)  -> GLOBAL var = 1 (fn=death_var)
#   kill variables (CRE 0x2CA, "A:B") -> каждая +1 (fn=kill_var)
#   флаг CRE 0x29D = 1 -> <m_scriptName>_DEAD = 1; для актёра ARE имя актёра перезаписывает имя скрипта (fn=flag_dead_actor_name),
#   для CRE, не стоящего ни в одной ARE, берётся имя скрипта CRE (fn=flag_dead_script_name_unplaced, [H]: создание скриптом).
# Идемпотентен: перед вставкой удаляет свои прежние строки. Запуск (после 52 и 53):
#   py 59_engine_writers.py --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > engine_writers_report.txt
import argparse, collections, difflib, re, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); a = ap.parse_args()
db = sqlite3.connect(a.links)
U = lambda x: (x or "").strip().upper()
db.execute("delete from link_var_usage where src_type in ('cre','are_actor')")

def counts():
    w, r = set(), set()
    for v, ac in db.execute("select var, access from link_var_usage"):
        (w if ac == "write" else r).add(U(v))
    return w, r
w0, r0 = counts()
no_w_before = sorted(v for v in r0 if v not in w0)

placed = collections.defaultdict(list)
for area, name, cre in db.execute("select area,name,cre from link_are_actor where cre<>''"):
    placed[U(cre)].append((area, (name or "").strip()))
n = collections.Counter()
def add(var, st, src, fn):
    if not var:
        return
    db.execute("insert into link_var_usage values(?,?,?,?,?,?)", (var, st, src, "write", fn, 1))
    n[fn] += 1
for res, sn, d2, d3, fd in db.execute("select resref,death1,death2,death3,f_dead from link_cre").fetchall():
    add(U(d2), "cre", res, "death_var")
    for part in U(d3).split(":"):
        add(part, "cre", res, "kill_var")
    if fd:
        if U(res) in placed:
            for area, name in placed[U(res)]:
                if name:
                    add(U(name) + "_DEAD", "are_actor", "%s:%s" % (area, res), "flag_dead_actor_name")
        elif U(sn):
            add(U(sn) + "_DEAD", "cre", res, "flag_dead_script_name_unplaced")
db.commit()
print("добавлено записей писателей движка:", dict(n))

w1, r1 = counts()
no_w = sorted(v for v in r1 if v not in w1)
ENG = lambda v: v.endswith("_VISITED") or v.endswith("_REVEALED") or v.startswith("KILL_") or (v.startswith("TEAM_") and v.endswith("_ENEMY"))
eng = [v for v in no_w if ENG(v)]
rest = [v for v in no_w if not ENG(v)]
print("\nчитаются без писателя: было %d, стало %d (из них движок по имени/суффиксу: %d, остаток: %d)" % (
    len(no_w_before), len(no_w), len(eng), len(rest)))
print("снято движком:", len(set(no_w_before) - set(no_w)))

pref = collections.Counter(re.match(r"[0-9]{2}|[A-Z]+", v).group(0) if re.match(r"[0-9]{2}|[A-Z]+", v) else "?" for v in rest)
print("остаток по префиксам:", dict(pref.most_common(12)))

written = sorted(w1)
print("\n== Остаток: читаются без писателя; ближайшее похожее имя среди записываемых (подсказка на опечатку) ==")
for v in rest:
    cm = difflib.get_close_matches(v, written, n=2, cutoff=0.82)
    rd = sorted(set("%s:%s" % (t, s) for t, s in db.execute("select src_type,src from link_var_usage where var=? and access='read'", (v,))))[:3]
    print("- %s | читают: %s | похожие писатели: %s" % (v, ", ".join(rd), cm or "-"))
