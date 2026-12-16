import sqlite3, os
L = r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
E = r"C:\Games\IWD2_Atlas_Raw\spec_export"
db = sqlite3.connect(L)
print("== search no_writer_any_scope")
for (t,) in db.execute("select name from sqlite_master where type='table'").fetchall():
    cols = [c[1] for c in db.execute(f'pragma table_info("{t}")')]
    for c in cols:
        try:
            n = db.execute(f'select count(*) from "{t}" where "{c}"=?', ("no_writer_any_scope",)).fetchone()[0]
        except Exception:
            continue
        if n:
            print("TABLE", t, "COL", c, "ROWS", n, "COLS", cols)
            for r in db.execute(f'select * from "{t}" where "{c}"=? limit 120', ("no_writer_any_scope",)):
                print(r)
print("== context of 5 vars")
keys = ["markedgrouptimer","markedgroupcounter","sh_guards_sleep","villagers_dead","us_malison_sync"]
for root, _, fs in os.walk(E):
    for f in fs:
        if not f.upper().endswith((".BAF", ".D")): continue
        p = os.path.join(root, f)
        for i, s in enumerate(open(p, encoding="cp1251", errors="replace").read().splitlines()):
            if any(k in s.lower() for k in keys):
                print(os.path.relpath(p, E), i+1, s.strip())