#!/usr/bin/env python3
# snapshot_check.py: проверка свежести цифровой карты после установки модов. Только чтение, ничего не меняет (кроме snapshot_stamp.json рядом со скриптом).
# Запуск: py snapshot_check.py
# Правила (по датам файлов):
#   1. override\*.dlg новее своего экспорта .D          -> перевыгрузить D из Near Infinity
#   2. override\*.dlg без экспорта .D                    -> выгрузить D
#   3. atlas.db старше самого нового D                   -> py 19_parse_dlg_deep.py && py 19b_import_dlg_to_db.py
#   4. atlas_links.db старше atlas.db                    -> цепочка 50 -> 51 -> 52 -> 53 -> 59 -> 61 -> merge -> 64 (в *_new, затем замена)
#   5. quest_edge.csv старше самого нового D             -> py run_all.py
#   6. WeiDU.log новее atlas_links.db или quest_edge.csv -> после последней установки карта не обновлялась
import argparse, datetime, glob, hashlib, json, os, sqlite3

ap = argparse.ArgumentParser()
ap.add_argument("--game", default=r"C:\Games\Icewind Dale 2 (ReBuild)")
ap.add_argument("--dexp", default=r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic")
ap.add_argument("--tools", default=r"C:\Games\IWD2_Atlas_Tools")
ap.add_argument("--edge", default=r"C:\Games\IWD2_Atlas_Tools\scripts\out_run\q84\quest_edge.csv")
a = ap.parse_args()

def mt(p):
    return os.path.getmtime(p) if os.path.exists(p) else None

def fmt(t):
    return datetime.datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S") if t else "нет файла"

issues = []
dexp = {}
for p in glob.glob(os.path.join(a.dexp, "*")):
    if p.lower().endswith(".d"):
        dexp[os.path.splitext(os.path.basename(p))[0].upper()] = mt(p)
newest_d = max(dexp.values()) if dexp else None

stale, missing = [], []
for p in glob.glob(os.path.join(a.game, "override", "*")):
    if not p.lower().endswith(".dlg"):
        continue
    r = os.path.splitext(os.path.basename(p))[0].upper()
    if r not in dexp:
        missing.append(r)
    elif mt(p) > dexp[r] + 60:
        stale.append((r, mt(p), dexp[r]))
if stale:
    issues.append("1. DLG новее экспорта D (перевыгрузить D): " + ", ".join("%s (dlg %s > D %s)" % (r, fmt(x), fmt(y)) for r, x, y in sorted(stale)))
if missing:
    issues.append("2. override\\*.dlg без экспорта D (выгрузить D): " + ", ".join(sorted(missing)))

atlas = os.path.join(a.tools, "atlas.db")
links = os.path.join(a.tools, "atlas_links.db")
weidu = os.path.join(a.game, "WeiDU.log")
t_atlas, t_links, t_edge, t_weidu = mt(atlas), mt(links), mt(a.edge), mt(weidu)

if newest_d and t_atlas and t_atlas < newest_d:
    issues.append("3. atlas.db (%s) старше самого нового D (%s): 19_parse_dlg_deep.py, затем 19b_import_dlg_to_db.py" % (fmt(t_atlas), fmt(newest_d)))
if t_atlas and t_links and t_links < t_atlas:
    issues.append("4. atlas_links.db (%s) старше atlas.db (%s): пересобрать цепочку 50 -> ... -> 64" % (fmt(t_links), fmt(t_atlas)))
if newest_d and t_edge and t_edge < newest_d:
    issues.append("5. quest_edge.csv (%s) старше самого нового D (%s): py run_all.py" % (fmt(t_edge), fmt(newest_d)))
if t_weidu:
    for name, t in (("atlas_links.db", t_links), ("quest_edge.csv", t_edge)):
        if t and t_weidu > t:
            issues.append("6. WeiDU.log (%s) новее %s (%s): после последней установки карта не обновлялась" % (fmt(t_weidu), name, fmt(t)))

counts = {}
if os.path.exists(atlas):
    c = sqlite3.connect("file:%s?mode=ro" % atlas.replace("\\", "/"), uri=True)
    for t in ("dlg_dialogs", "dlg_states", "dlg_transitions", "dlg_vars"):
        try:
            counts[t] = c.execute("select count(*) from %s" % t).fetchone()[0]
        except Exception as e:
            counts[t] = "ошибка: %s" % e
if os.path.exists(a.edge):
    with open(a.edge, encoding="utf-8-sig", errors="replace") as f:
        counts["quest_edge_rows"] = max(0, sum(1 for _ in f) - 1)

stamp = {
    "checked_at": fmt(datetime.datetime.now().timestamp()),
    "weidu_log_mtime": fmt(t_weidu),
    "weidu_log_sha1": hashlib.sha1(open(weidu, "rb").read()).hexdigest() if t_weidu else None,
    "newest_d_export": fmt(newest_d),
    "atlas_db": fmt(t_atlas), "atlas_links_db": fmt(t_links), "quest_edge_csv": fmt(t_edge),
    "counts": counts, "issues": len(issues),
}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshot_stamp.json"), "w", encoding="utf-8") as f:
    json.dump(stamp, f, ensure_ascii=False, indent=1)

print("Проверка свежести карты:", stamp["checked_at"])
for k in ("weidu_log_mtime", "newest_d_export", "atlas_db", "atlas_links_db", "quest_edge_csv"):
    print("  %-18s %s" % (k, stamp[k]))
print("  счётчики:", counts)
if issues:
    print("УСТАРЕЛО (%d):" % len(issues))
    for i in issues:
        print(" -", i)
else:
    print("OK: карта согласована с установкой по датам файлов.")
