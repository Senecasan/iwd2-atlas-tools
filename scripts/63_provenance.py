#!/usr/bin/env python3
# 63_provenance.py: происхождение ресурсов. Обходит экспорт, считает SHA1, определяет слой по пути, пишет в atlas_links.db:
#   export_snapshot(id, created_at, root, n_files, total_bytes)
#   res_registry(snapshot_id, resref, ext, layer, rel_path, size, sha1)
#   res_conflicts(resref, ext, n_variants, layers, paths)  : один ресурс+расширение с разным содержимым в разных местах
# Идемпотентен по снимкам: каждый запуск добавляет новый снимок (старые остаются). Графику и звук пропускает.
# v3 (13.12): таблица snapshot_state(snapshot_id,key,value): sha1/размер/дата dialog.tlk, dialogf.tlk, chitin.key, WeiDU.log и строки WeiDU.log (установленные компоненты).
#   py 63_provenance.py --export "C:\Games\IWD2_Atlas_Raw" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > provenance_report.txt
import argparse, collections, datetime, hashlib, os, sqlite3, sys
ap = argparse.ArgumentParser(); ap.add_argument("--export", required=True); ap.add_argument("--links", required=True)
ap.add_argument("--max-mb", type=int, default=200)
ap.add_argument("--game", default=r"C:\Games\Icewind Dale 2 (ReBuild)", help="корень игры: из него в снимок пишется состояние (WeiDU.log, dialog.tlk)")
a = ap.parse_args()
SKIP = {".bam", ".mos", ".wav", ".png", ".bmp", ".tis", ".wbm", ".mve", ".acm", ".plt", ".pvrz", ".ogg", ".jpg", ".gif", ".wed"}
def layer(rel):
    parts = [p.lower() for p in rel.replace("\\", "/").split("/")]
    if "override" in parts[:-1]:
        return "override"
    if parts[0] == "spec_export":
        return "spec_export/" + (parts[1] if len(parts) > 2 else "")
    return "root" if len(parts) == 1 else parts[0]
db = sqlite3.connect(a.links)
db.executescript("""create table if not exists export_snapshot(id integer primary key autoincrement, created_at text, root text, n_files int, total_bytes int);
create table if not exists res_registry(snapshot_id int, resref text, ext text, layer text, rel_path text, size int, sha1 text);
create index if not exists i_rr on res_registry(snapshot_id, resref, ext);
create table if not exists snapshot_state(snapshot_id int, key text, value text);
drop table if exists res_conflicts;
create table res_conflicts(resref text, ext text, n_variants int, layers text, paths text);""")
rows = []; tot = 0; n = 0
for root, _, fs in os.walk(a.export):
    for f in fs:
        stem, ext = os.path.splitext(f); ext = ext.lower()
        if ext in SKIP:
            continue
        p = os.path.join(root, f)
        try:
            size = os.path.getsize(p)
            if size > a.max_mb * 1024 * 1024:
                sha = "SKIPPED_BIG"
            else:
                h = hashlib.sha1()
                with open(p, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                sha = h.hexdigest()
        except Exception as e:
            continue
        rel = os.path.relpath(p, a.export)
        rows.append((stem.upper(), ext, layer(rel), rel, size, sha)); tot += size; n += 1
        if n % 5000 == 0:
            print("...", n, file=sys.stderr)
cur = db.execute("insert into export_snapshot(created_at,root,n_files,total_bytes) values(?,?,?,?)",
                 (datetime.datetime.now().isoformat(timespec="seconds"), a.export, n, tot))
sid = cur.lastrowid
db.executemany("insert into res_registry values(?,?,?,?,?,?,?)", [(sid,) + r for r in rows]); db.commit()
def _sha(p):
    h = hashlib.sha1()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
st = []
for nm in ("dialog.tlk", "dialogf.tlk", "chitin.key", "WeiDU.log"):
    p = os.path.join(a.game, nm)
    if os.path.isfile(p):
        s_ = os.stat(p)
        st.append((sid, nm, "size=%d sha1=%s mtime=%s" % (s_.st_size, _sha(p), datetime.datetime.fromtimestamp(s_.st_mtime).isoformat(timespec="seconds"))))
    else:
        st.append((sid, nm, "ОТСУТСТВУЕТ"))
wl = os.path.join(a.game, "WeiDU.log")
if os.path.isfile(wl):
    for i, ln in enumerate(open(wl, encoding="utf-8", errors="replace").read().splitlines()):
        if ln.startswith("~"):
            st.append((sid, "weidu_log:%03d" % i, ln))
db.executemany("insert into snapshot_state values(?,?,?)", st); db.commit()
print("состояние игры записано: %d строк (%s)" % (len(st), a.game))
print("снимок %d: файлов %d, байт %d" % (sid, n, tot))
print("по слоям:", dict(collections.Counter(r[2] for r in rows).most_common(12)))
g = collections.defaultdict(list)
for stem, ext, lay, rel, size, sha in rows:
    if lay.startswith('spec_export_old'):  # архив состояния «до компонентов»: не конфликт
        continue
    g[(stem, ext)].append((lay, rel, sha))
conf = []
for (stem, ext), lst in g.items():
    if len(set(x[2] for x in lst)) > 1:
        conf.append((stem, ext, len(set(x[2] for x in lst)), ",".join(sorted(set(x[0] for x in lst))), ";".join(x[1] for x in lst)[:300]))
db.executemany("insert into res_conflicts values(?,?,?,?,?)", conf); db.commit()
print("ресурсов с разным содержимым в разных местах: %d" % len(conf))
byext = collections.Counter(c[1] for c in conf)
print("по расширениям:", dict(byext.most_common(10)))
print("\nПримеры (override против другого слоя), до 25:")
shown = 0
for c in conf:
    if "override" in c[3] and shown < 25 and c[1] in (".dlg", ".cre", ".are", ".bcs", ".itm", ".spl", ".d", ".baf"):
        print("- %s%s: слои %s" % (c[0], c[1], c[3])); shown += 1
