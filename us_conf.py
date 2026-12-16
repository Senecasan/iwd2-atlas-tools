# us_conf.py [db] [RESREF ...]   (только чтение)
# Показывает res_conflicts и res_registry (слой, размер, sha1) по ресурсам: отличается ли override от BIF.
import sqlite3, sys
a = sys.argv[1:]
db = r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
if a and a[0].lower().endswith(".db"): db = a.pop(0)
names = [x.upper() for x in (a or ["50LIMHA","50LIMHA1","60ATALA","50THVARA","60MADAE","20NEWEMM","USWISH","USGEOFD","50HANNU","11ULBREC","41SWAVE1"])]
c = sqlite3.connect(db)
for t in ("res_conflicts", "res_registry"):
    print(t, [r[1] for r in c.execute(f"pragma table_info({t})")])
for n in names:
    print("==", n)
    for r in c.execute("select * from res_conflicts where upper(resref)=?", (n,)): print("  conflict", r)
    for r in c.execute("select snapshot_id,resref,ext,layer,rel_path,size,substr(sha1,1,10) from res_registry where upper(resref)=? order by snapshot_id desc, ext, layer", (n,)): print("  reg", r)
