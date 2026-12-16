#!/usr/bin/env python3
# coverage_report.py: таблица покрытия атласа и экспорта (только чтение).
# Запуск: python coverage_report.py --db atlas.db --export "C:\Games\IWD2_Atlas_Raw" > coverage.txt
# Схема atlas.db заранее неизвестна [H], поэтому скрипт сам определяет колонки и печатает, что нашёл.
import argparse, os, sqlite3, collections, sys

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
        return [("ERR", str(e))]

def pick(cols, words):
    low = {c.lower(): c for c in cols}
    for w in words:
        for lc, c in low.items():
            if lc == w:
                return c
    for w in words:
        for lc, c in low.items():
            if w in lc:
                return c
    return None

tables = [r[0] for r in q("select name from sqlite_master where type='table' order by name")]
schema = {}
print("== A. Таблицы и колонки ==")
for t in tables:
    cols = [r[1] for r in q('pragma table_info("%s")' % t)]
    n = q('select count(*) from "%s"' % t)[0][0]
    schema[t] = cols
    print("%s: %s строк; колонки: %s" % (t, n, ", ".join(cols)[:200]))

def find_table(sub):
    return [t for t in tables if sub in t.lower()]

print("\n== B. Граф: узлы и рёбра по типам ==")
for sub in ("node", "edge"):
    for t in find_table(sub):
        c = pick(schema[t], ["type", "edge_type", "node_type", "kind", "rel"])
        if not c:
            print("%s: колонка типа не найдена" % t)
            continue
        rows = q('select "%s", count(*) from "%s" group by 1 order by 2 desc' % (c, t))
        print("%s по %s: %s" % (t, c, "; ".join("%s=%s" % r for r in rows[:25])))

print("\n== C. Переменные диалогов (dlg_vars) ==")
for t in find_table("dlg_vars"):
    cols = schema[t]
    nm = pick(cols, ["var", "name", "variable"])
    kd = pick(cols, ["kind", "op", "mode", "role", "usage"])
    print("колонка имени=%s, колонка роли=%s" % (nm, kd))
    if nm and kd:
        rows = q('select "%s", "%s" from "%s"' % (nm, kd, t))
        roles = collections.defaultdict(set)
        for v, k in rows:
            roles[v].add(str(k))
        kinds = collections.Counter(tuple(sorted(s)) for s in roles.values())
        print("уникальных переменных:", len(roles))
        for k, n in kinds.most_common(12):
            print("  роли %s: %d" % (k, n))
    elif nm:
        print("уникальных переменных:", q('select count(distinct "%s") from "%s"' % (nm, t))[0][0])

print("\n== D. Диалоги без привязки к существу ==")
st = find_table("dlg_states")
if st:
    dc = pick(schema[st[0]], ["dlg", "dialog", "resref", "file"])
    if dc:
        total = set(r[0] for r in q('select distinct "%s" from "%s"' % (dc, st[0])))
        print("диалогов в dlg_states: %d (колонка %s)" % (len(total), dc))
        bound = set()
        for t in find_table("edge"):
            tc = pick(schema[t], ["type", "edge_type", "kind", "rel"])
            if not tc:
                continue
            for sc in ("src", "source", "from", "dst", "target", "to"):
                pass
            cols = [c for c in schema[t]]
            for r in q('select * from "%s" where "%s" like ?' % (t, tc), ("%dialog%",)):
                for x in r:
                    if isinstance(x, str):
                        bound.add(x.upper().replace("DLG:", "").replace("DIALOG:", ""))
        tot_u = set(str(x).upper() for x in total)
        print("привязаны (по рёбрам has_dialog, грубо): %d; без привязки: %d" % (len(tot_u & bound), len(tot_u - bound)))
        print("первые 40 без привязки:", ", ".join(sorted(tot_u - bound)[:40]))
    else:
        print("колонка диалога не найдена")
else:
    print("dlg_states не найдена")

print("\n== E. Экспорт на диске ==")
if a.export and os.path.isdir(a.export):
    cnt = collections.Counter()
    for root, _, files in os.walk(a.export):
        rel = os.path.relpath(root, a.export).split(os.sep)[0]
        for f in files:
            cnt[(rel, os.path.splitext(f)[1].lower())] += 1
    for (d, e), n in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:60]:
        print("%s\t%s\t%d" % (d, e or "(без расширения)", n))
else:
    print("путь --export не задан или не найден")
con.close()
