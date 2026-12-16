# us_tlkhist.py [db]   (только чтение)
# История dialog.tlk / dialogf.tlk по снимкам модели + даты снимков и файла.
import sqlite3, sys, os
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
c = sqlite3.connect(db)
print("export_snapshot:", [r[1] for r in c.execute("pragma table_info(export_snapshot)")])
for r in c.execute("select * from export_snapshot order by id"): print("  ", r)
print("dialog*.tlk в res_registry:")
for r in c.execute("select snapshot_id, resref, ext, layer, rel_path, size, substr(sha1,1,10) from res_registry where lower(resref) like 'dialog%' and lower(ext)='.tlk' order by snapshot_id, resref, layer"): print("  ", r)
for p in (r"C:\Games\Icewind Dale 2 (ReBuild)\dialog.tlk", r"C:\Games\Icewind Dale 2 (ReBuild)\dialogf.tlk"):
    if os.path.exists(p):
        import datetime
        s = os.stat(p); print("файл", p, s.st_size, datetime.datetime.fromtimestamp(s.st_mtime))
