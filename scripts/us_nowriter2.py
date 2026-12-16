# us_nowriter2.py [db] [out.txt]   (только чтение)
# Разбор «пишутся без читателя» (и сводка по «читаются без писателя») по классам. Классы — эвристика по имени/fn [H].
import sqlite3, sys, re, collections, io
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Raw\us_nowriter2.txt"
c = sqlite3.connect(db)
cols = lambda t: [r[1] for r in c.execute(f"pragma table_info({t})")]
buf = io.StringIO()
def P(*a):
    print(*a, file=buf)
rows = c.execute("select var, src_type, upper(src), access, fn from link_var_usage").fetchall()
by = {}
for v, st, s, a, fn in rows:
    d = by.setdefault(v, {"read": [], "write": []})
    d.setdefault(a, []).append((st, s, fn or ""))
nr = {v: d for v, d in by.items() if d["write"] and not d["read"]}
nw = {v: d for v, d in by.items() if d["read"] and not d["write"]}
P(f"переменных {len(by)}; пишут без читателя {len(nr)}; читают без писателя {len(nw)}")
reg = {}
if "link_var_registry" in [r[0] for r in c.execute("select name from sqlite_master")]:
    rc = cols("link_var_registry")
    for r in c.execute("select * from link_var_registry"):
        reg[r[rc.index("var")]] = dict(zip(rc, r))
def name(v):  # имя без возможного префикса области
    return v.split(".", 1)[-1] if "." in v else v
def cls(v, d):
    n = name(v).upper(); fns = {f for _, _, f in d["write"]}
    if any("TIMER" in f.upper() for f in fns): return "T таймер"
    if re.search(r"(^|_)(DEAD|DEATH|KILL|KILLED|SLAIN)($|_)|DEAD$|KILLED$", n): return "D смерть/убийство"
    if re.search(r"(^|_)(VISITED|SEEN|ENTERED|TALKED|MET)($|_)|VISITED$", n): return "V посещение/встреча"
    if re.search(r"JOURNAL|QUEST|XP|XPGIVEN|REWARD|DONE|COMPLETE|SOLVED|FINISHED", n): return "Q квест/награда/журнал"
    if re.match(r"US", n): return "U префикс US"
    return "O прочее"
g = collections.defaultdict(list)
for v, d in nr.items(): g[cls(v, d)].append(v)
P("\n## КЛАССЫ «пишут без читателя»")
for k in sorted(g): P(f"{k}: {len(g[k])}")
P("\n## fn писателей (счёт по переменным)")
cf = collections.Counter(f for d in nr.values() for f in {x[2] for x in d["write"]})
P(dict(cf.most_common(15)))
P("\n## источники писателей (тип)")
cs = collections.Counter(st for d in nr.values() for st in {x[0] for x in d["write"]})
P(dict(cs))
P("\n## в link_var_registry (если есть): статусы для этих переменных")
cst = collections.Counter((reg.get(v) or {}).get("status", "нет в реестре") for v in nr)
P(dict(cst))
for k in sorted(g):
    P(f"\n## {k} ({len(g[k])}): var | писатели (тип:ресурс:fn)")
    for v in sorted(g[k]):
        w = sorted(set(d for d in by[v]["write"]))[:3]
        P(v, "|", "; ".join(f"{a}:{b}:{f}" for a, b, f in w))
open(out, "w", encoding="utf-8").write(buf.getvalue())
print("готово:", out, "| строк:", buf.getvalue().count("\n"))
