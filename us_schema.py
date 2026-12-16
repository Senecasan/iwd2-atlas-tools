import sqlite3,sys
out=open(sys.argv[1],"w",encoding="utf-8")
for name in ("atlas.db","atlas_links.db"):
    db=sqlite3.connect("file:C:/Games/IWD2_Atlas_Tools/%s?mode=ro"%name,uri=True)
    out.write("=== %s ===\n"%name)
    for (t,) in db.execute("select name from sqlite_master where type in ('table','view') order by name"):
        cols=[r[1] for r in db.execute('PRAGMA table_info("%s")'%t)]
        n=db.execute('select count(*) from "%s"'%t).fetchone()[0]
        out.write("%s (%d rows): %s\n"%(t,n,", ".join(cols)))
out.close(); print("done")
