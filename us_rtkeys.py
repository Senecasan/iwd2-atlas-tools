import sqlite3,sys
db=sqlite3.connect("file:C:/Games/IWD2_Atlas_Tools/atlas_links.db?mode=ro",uri=True)
cols=[r[1] for r in db.execute("PRAGMA table_info(link_rt_rows)")]
print("columns:",cols)
tot=db.execute("select count(*) from link_rt_rows").fetchone()[0]
print("total rows:",tot)
pats=["USRT13_R","USPNHFHB","UFHFPN25","USHFPN25","USRT%\\_R","USRT%\\_V","USPNHF%","USHFPN%","UFHFPN%"]
for p in pats:
    where=" or ".join("upper(%s) like upper(?) escape '\\'"%c for c in cols)
    rows=db.execute("select * from link_rt_rows where "+where,[p]*len(cols)).fetchall()
    print("== %s : %d rows"%(p,len(rows)))
    for r in rows: print("  ",r)
