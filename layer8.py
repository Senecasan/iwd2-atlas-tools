import sqlite3
db = sqlite3.connect(r"C:\Games\IWD2_Atlas_Tools\atlas_links.db")
sid = db.execute("select max(id) from export_snapshot").fetchone()[0]
names = ["10BROGAN","12NOLAN","20NEWKAT","41INGRAT","41LYSAR","41NATE","60NATHA2","63NEWZAM"]
for n in names:
    print("==", n)
    for rel, src, lay in db.execute("select rel_path,game_source,game_layer from res_game_layer where resref=? and ext='.d'", (n,)):
        sha = db.execute("select sha1,size from res_registry where snapshot_id=? and rel_path=?", (sid, rel)).fetchone()
        print("  ", rel, "|", src, "|", lay, "|", sha)
    print("   dlg:", db.execute("select layer,rel_path from res_registry where snapshot_id=? and resref=? and ext='.dlg'", (sid, n)).fetchall())