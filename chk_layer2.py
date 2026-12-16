import sqlite3
db = sqlite3.connect(r"C:\Games\IWD2_Atlas_Tools\atlas_links.db")
names = ("AR1200", "AR5300")
for t in ("res_game_layer", "res_current"):
    cols = [c[1] for c in db.execute(f'pragma table_info("{t}")')]
    print("==", t, cols)
    for r in db.execute(f'select * from "{t}"'):
        if any(isinstance(v, str) and v.upper() in names for v in r):
            print(r)