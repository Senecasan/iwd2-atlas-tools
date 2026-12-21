#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_manifest.py - ТОЛЬКО ЧТЕНИЕ игры. Манифест сборки Atlas -> atlas_manifest.db.
Пишет: версию схемы, дату, путь игры, sha1/размер/mtime chitin.key, dialog.tlk, WeiDU.log, компоненты из WeiDU.log,
число строк в таблицах всех atlas_*.db в --dir.
Запись:   py repo\\scripts\\us_manifest.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --dir C:\\Games\\IWD2_Atlas_Tools
Проверка: py repo\\scripts\\us_manifest.py --game ... --dir ... --check   (база устарела? игра изменилась после сборки?)
"""
import argparse, datetime, glob, hashlib, os, re, sqlite3, sys
SCHEMA = "1"
FILES = ("chitin.key", "dialog.tlk", "dialogf.tlk", "WeiDU.log")
def fp(path):
    if not os.path.isfile(path): return None
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""): h.update(ch)
    st = os.stat(path)
    return h.hexdigest(), st.st_size, datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")
def components(log):
    out = []
    if not os.path.isfile(log): return out
    for raw in open(log, "rb"):
        try: ln = raw.decode("utf-8")  # WeiDU.log смешанный: часть строк UTF-8, часть cp1251 (посуточно по строке)
        except UnicodeDecodeError: ln = raw.decode("cp1251", errors="replace")
        m = re.match(r"~([^~]+)~\s+#(\d+)\s+#(\d+)\s*(?://\s*(.*))?", ln.strip())
        if m: out.append((os.path.basename(m.group(1)).upper(), int(m.group(3)), (m.group(4) or "").strip()))
    return out
def counts(d):
    res = []
    for f in sorted(glob.glob(os.path.join(d, "atlas*.db"))):
        if os.path.basename(f) == "atlas_manifest.db": continue
        if not re.fullmatch(r"atlas(_(cre|ext|links|spl|bif|bcs|dlg|are|2da|ids|lua))?\.db", os.path.basename(f)):
            res.append((os.path.basename(f), "_backup_file", os.path.getsize(f))); continue  # старые копии не считаем
        c = sqlite3.connect("file:%s?mode=ro" % f.replace("\\", "/"), uri=True)
        for (t,) in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'").fetchall():
            res.append((os.path.basename(f), t, c.execute('select count(*) from "%s"' % t).fetchone()[0]))
        res.append((os.path.basename(f), "_file", os.path.getsize(f)))
    return res
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--dir", required=True); ap.add_argument("--check", action="store_true")
    a = ap.parse_args(); mp = os.path.join(a.dir, "atlas_manifest.db")
    cur = {f: fp(os.path.join(a.game, f)) for f in FILES}
    if a.check:
        if not os.path.isfile(mp): sys.exit("СТОП: манифеста нет (запустите без --check)")
        db = sqlite3.connect(mp); kv = dict(db.execute("select k, v from manifest").fetchall()); bad = 0
        print("Сборка:", kv.get("built_at"), "| схема", kv.get("schema"), "| игра", kv.get("game_path"))
        for f in FILES:
            old = kv.get("sha1:" + f); new = cur[f][0] if cur[f] else None
            st = "совпадает" if old == new else "ИЗМЕНИЛСЯ"; bad += old != new
            print(f"- {f}: {st}")
        gm = max((cur[f][2] for f in FILES if cur[f]), default="")
        print("\nВозраст баз (mtime базы < mtime последнего файла игры = данные могли устареть) [F]:")
        for k, v in sorted(kv.items()):
            if k.startswith("dbmtime:"): print(f"- {k[8:]}: {v}" + ("  <-- старше игры" if v < gm else ""))
        print("\nВЫВОД: " + ("база актуальна по хешам [F]" if not bad else f"изменено файлов: {bad} — пересобрать (atlas_refresh/rebuild) [F]"))
        return
    db = sqlite3.connect(mp)
    db.executescript("drop table if exists manifest; drop table if exists components; drop table if exists table_counts;"
                     "create table manifest(k text primary key, v text); create table components(tp2 text, comp int, name text); create table table_counts(db text, tbl text, n int);")
    kv = {"schema": SCHEMA, "built_at": datetime.datetime.now().isoformat(timespec="seconds"), "game_path": a.game, "tools": os.path.dirname(os.path.abspath(__file__))}
    for f, v in cur.items():
        if v: kv["sha1:" + f], kv["size:" + f], kv["mtime:" + f] = v[0], str(v[1]), v[2]
    db.executemany("insert into manifest values(?,?)", kv.items())
    comp = components(os.path.join(a.game, "WeiDU.log")); db.executemany("insert into components values(?,?,?)", comp)
    for f in ("atlas", "atlas_cre", "atlas_ext", "atlas_links", "atlas_spl", "atlas_bif", "atlas_bcs", "atlas_dlg", "atlas_are", "atlas_2da", "atlas_ids", "atlas_lua"):
        q = os.path.join(a.dir, f + ".db")
        if os.path.isfile(q): db.execute("insert into manifest values(?,?)", ("dbmtime:" + f + ".db", datetime.datetime.fromtimestamp(os.path.getmtime(q)).isoformat(timespec="seconds")))
    cn = counts(a.dir); db.executemany("insert into table_counts values(?,?,?)", cn); db.commit()
    print(f"манифест: схема {SCHEMA}; файлов хеш: {sum(1 for v in cur.values() if v)}/{len(FILES)}; компонентов WeiDU: {len(comp)}; таблиц: {len(cn)} -> {mp}")
if __name__ == "__main__": main()
