import sqlite3, os
E = r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"
L = r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
T = [("AR1001.BAF",26),("AR6001.BAF",82),("AR6010.BAF",4),("1000THMV.BAF",2),
     ("64ORRICC.BAF",54),("41LYSARS.BAF",62),("00BSORC0.BAF",4)]
rd = lambda p: open(p, encoding="cp1251", errors="replace").read().splitlines()
for f, n in T:
    ls = rd(os.path.join(E, f))
    print("=====", f, n)
    print("\n".join(ls[max(0, n-12):n+14]))
print("===== sacrificetimer")
for f in os.listdir(E):
    if f.upper().endswith((".BAF", ".D")):
        for i, s in enumerate(rd(os.path.join(E, f))):
            if "sacrificetimer" in s.lower(): print(f, i+1, s.strip())
db = sqlite3.connect(L)
print("===== link_cre")
for r in db.execute("select resref,death1,death2,death3,dialog from link_cre where resref like '10SWIFT%' "
                    "or resref like '00BSOR%' or death1 like '10SwiftH%' or death2 like '10SwiftH%' "
                    "or death3 like '10SwiftH%' or death1 like '%Bashshar%' or death2 like '%Bashshar%'"):
    print(r)