import sqlite3
D = r"C:\Games\IWD2_Atlas_Tools"
o = sqlite3.connect(D + r"\atlas_links.db")
n = sqlite3.connect(D + r"\atlas_links_new.db")
q = "select name from sqlite_master where type='table'"
a = {r[0] for r in o.execute(q)}
b = {r[0] for r in n.execute(q)}
print("только в старой:", sorted(a - b))
print("только в новой:", sorted(b - a))
for t in sorted(a & b):
    print(t, o.execute(f"select count(*) from [{t}]").fetchone()[0],
          n.execute(f"select count(*) from [{t}]").fetchone()[0])