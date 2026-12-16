import sqlite3, sys
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
c = sqlite3.connect(db)
for r in c.execute("select dlg, length(var), access, fn, place from dlg_vars where var like 'SH_Purify_Pool%' order by dlg, length(var)"):
    print(r)