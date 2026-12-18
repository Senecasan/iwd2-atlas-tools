#!/usr/bin/env python3
# atlas_refresh.py: read-only обновление Atlas после установки модов.
# 1) снимок override + dialog.tlk + chitin.key + WeiDU.log (sha1, кэш по размеру+mtime);
# 2) разница с прошлым снимком: добавлено / изменено / удалено, по типам;
# 3) компоненты WeiDU.log, добавленные/удалённые с прошлого снимка;
# 4) пересбор только изменённых CRE в atlas_cre.db.
# Ограничение [F]: слой BIF не сканируется (ресурсы в BIF мод может поменять только через override). Атрибуция «файл ← компонент» приблизительна [I].
# Запуск: py atlas_refresh.py --game "C:\Games\Icewind Dale 2 (ReBuild)" --state atlas_state.db --db atlas_cre.db [--report refresh_report.md]
import argparse, hashlib, os, re, sqlite3, sys, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas_build as B

ap = argparse.ArgumentParser()
ap.add_argument("--game", required=True); ap.add_argument("--state", required=True); ap.add_argument("--db", required=True)
ap.add_argument("--report", default="")
a = ap.parse_args()
ov = os.path.join(a.game, "override")
st = sqlite3.connect(a.state)
st.executescript("""
create table if not exists snapshot(id integer primary key autoincrement, taken text, n_files int);
create table if not exists file(snap int, name text, size int, mtime real, sha1 text);
create table if not exists weidu(snap int, line text);
create index if not exists i_f on file(snap, name);
""")
prev = st.execute("select max(id) from snapshot").fetchone()[0]
cache = {}
if prev:
    for n, sz, mt, h in st.execute("select name,size,mtime,sha1 from file where snap=?", (prev,)): cache[n] = (sz, mt, h)

def sha(p): 
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""): h.update(ch)
    return h.hexdigest()

cur = {}
paths = [(f, os.path.join(ov, f)) for f in os.listdir(ov) if os.path.isfile(os.path.join(ov, f))]
for extra in ("dialog.tlk", "chitin.key"):
    p = os.path.join(a.game, extra)
    if os.path.exists(p): paths.append(("@" + extra, p))
rehashed = 0
for n, p in paths:
    s_ = os.stat(p); k = n.upper()
    if k in cache and cache[k][0] == s_.st_size and abs(cache[k][1] - s_.st_mtime) < 1e-3: cur[k] = (s_.st_size, s_.st_mtime, cache[k][2])
    else: cur[k] = (s_.st_size, s_.st_mtime, sha(p)); rehashed += 1
wl = []
wp = os.path.join(a.game, "WeiDU.log")
if os.path.exists(wp): wl = [l.rstrip("\r\n") for l in open(wp, encoding="cp1251", errors="replace") if l.strip()]
wl_set = collections.Counter(wl)

old = {k: v[2] for k, v in cache.items()}
new = {k: v[2] for k, v in cur.items()}
added = sorted(set(new) - set(old)); removed = sorted(set(old) - set(new)); changed = sorted(k for k in new if k in old and new[k] != old[k])
old_wl = collections.Counter(l for (l,) in st.execute("select line from weidu where snap=?", (prev,))) if prev else collections.Counter()
wl_add = sorted((wl_set - old_wl).elements()); wl_del = sorted((old_wl - wl_set).elements())

cur_id = None
def by_ext(keys):
    c = collections.Counter(os.path.splitext(k)[1].lower() or "?" for k in keys)
    return ", ".join(f"{e}: {n}" for e, n in sorted(c.items())) or "—"

out = []
out.append(f"# Отчёт обновления Atlas ({time.strftime('%Y-%m-%d %H:%M')})\n")
out.append(f"Игра: `{a.game}`. Сканировано файлов: {len(cur)} (перехешировано {rehashed}). Предыдущий снимок: {prev or 'нет (первый запуск)'}.\n")
if not prev:
    out.append("Первый снимок: разницы нет. Базовое состояние сохранено.\n")
else:
    out.append("## Файлы override [F]\n| Что | Всего | По типам |\n|---|---|---|")
    out.append(f"| добавлено | {len(added)} | {by_ext(added)} |\n| изменено | {len(changed)} | {by_ext(changed)} |\n| удалено | {len(removed)} | {by_ext(removed)} |\n")
    for title, keys in (("Добавлено", added), ("Изменено", changed), ("Удалено", removed)):
        if keys: out.append(f"**{title} (первые 40):** " + ", ".join(keys[:40]) + (" …" if len(keys) > 40 else "") + "\n")
    out.append("## Компоненты WeiDU.log [F]")
    out.append("Добавлено: " + ("\n- " + "\n- ".join(wl_add) if wl_add else "—"))
    out.append("Удалено: " + ("\n- " + "\n- ".join(wl_del) if wl_del else "—"))
    out.append("\nСвязь «файл ← компонент»: приблизительная, по совпадению во времени [I]. Точно — `WeiDU --change-log <файл>` (показывает только изменённые ресурсы, не новые) [F форум G3].\n")

# инкрементальный пересбор CRE
db = sqlite3.connect(a.db)
if not db.execute("select 1 from sqlite_master where name='cre'").fetchone(): db.executescript(B.SCHEMA)
ctx = B.load_ctx(ov)
todo = [k[:-4] for k in (added + changed) if k.endswith(".CRE")]
gone = [k[:-4] for k in removed if k.endswith(".CRE")]
# изменения таблиц-справочников => пересбор всех CRE (индексы спеллов/CR)
tables_changed = [k for k in added + changed if k in ("LISTSPLL.2DA","LISTINNT.2DA","LISTSONG.2DA","LISTSHAP.2DA","MONCRATE.2DA")]
if tables_changed or not prev or not db.execute("select count(*) from cre").fetchone()[0]:
    todo = [f[:-4].upper() for f in os.listdir(ov) if f.upper().endswith(".CRE")]
    out.append(f"Полный пересбор CRE: {'изменились справочники ' + ', '.join(tables_changed) if tables_changed else 'пустая база/первый запуск'}.\n")
n_ok = 0
for r in sorted(set(todo) | set(gone)):
    for t in ("cre", "cre_resist", "cre_class", "cre_spell", "cre_item", "cre_effect"): db.execute(f"delete from {t} where resref=?", (r,))
for r in sorted(set(todo)):
    fp = next((os.path.join(ov, f) for f in os.listdir(ov) if f.upper() == r + ".CRE"), None)
    if fp and B.ingest(db, ctx, r, open(fp, "rb").read()): n_ok += 1
db.commit()
out.append(f"## CRE в базе\nПересобрано: {n_ok}; удалено: {len(gone)}; всего в базе: {db.execute('select count(*) from cre').fetchone()[0]}.\n")
if prev and (set(todo) & set(k[:-4] for k in changed)):
    out.append("Изменённые CRE (поля до/после не сохраняются; сравнение по sha1 файла) [I]: " + ", ".join(sorted(set(todo) & set(k[:-4] for k in changed))[:40]) + "\n")

# сохранить снимок
cur_id = st.execute("insert into snapshot(taken,n_files) values(?,?)", (time.strftime("%Y-%m-%dT%H:%M:%S"), len(cur))).lastrowid
st.executemany("insert into file values(?,?,?,?,?)", [(cur_id, k, *v) for k, v in cur.items()])
st.executemany("insert into weidu values(?,?)", [(cur_id, l) for l in wl])
st.commit()
txt = "\n".join(out)
print(txt)
if a.report: open(a.report, "w", encoding="utf-8").write(txt)
