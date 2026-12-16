# us_nowriter.py [db]   (только чтение)
# Переменные по link_var_usage: читают без писателя / пишут без читателя.
# Для каждого читателя-скрипта/диалога показывает, назначен ли он где-то (ARE-актёр: scr_*, dialog; иначе "?").
import sqlite3, sys
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
c = sqlite3.connect(db)
def cols(t): return [r[1] for r in c.execute(f"pragma table_info({t})")]
tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
print("ТАБЛИЦЫ:", {t: cols(t) for t in tabs})
ac = cols("link_are_actor")
scr_cols = [x for x in ac if x.startswith("scr_")] + [x for x in ("dialog",) if x in ac]
assigned = {}
for col in scr_cols:
    for (v, a) in c.execute(f"select upper({col}), group_concat(distinct area) from link_are_actor where {col} is not null and {col}<>'' and upper({col})<>'NONE' group by upper({col})"):
        assigned.setdefault(v, set()).add(a)
rows = c.execute("select upper(var), src_type, upper(src), access from link_var_usage").fetchall()
byvar = {}
for v, st, s, a in rows:
    byvar.setdefault(v, {"read": [], "write": []})[a].append((st, s))
nw = {v: d for v, d in byvar.items() if d["read"] and not d["write"]}
nr = {v: d for v, d in byvar.items() if d["write"] and not d["read"]}
print(f"\nПеременных: {len(byvar)}; читают без писателя: {len(nw)}; пишут без читателя: {len(nr)}")
print("\n## ЧИТАЮТ БЕЗ ПИСАТЕЛЯ: var | читатели (тип:ресурс[ARE-назначение])")
for v in sorted(nw):
    r = []
    for st, s in sorted(set(nw[v]["read"])):
        a = assigned.get(s)
        r.append(f"{st}:{s}" + (f"[ARE:{','.join(sorted(a))[:30]}]" if a else ""))
    print(v, "|", "; ".join(r[:6]), "…" if len(r) > 6 else "")
print("\n## ПИШУТ БЕЗ ЧИТАТЕЛЯ: var | писатели")
for v in sorted(nr):
    print(v, "|", "; ".join(f"{st}:{s}" for st, s in sorted(set(nr[v]["write"]))[:6]))
