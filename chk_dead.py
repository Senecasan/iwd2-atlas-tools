import sqlite3, os
L = r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
E = r"C:\Games\IWD2_Atlas_Raw\spec_export"
names = ["53MALAVO","53KADRES","53VIIZRA","53VALAS","12KADENC","12GABLE","10MAGDR","60GERBAH","10SWIFT","12SWIFT"]
db = sqlite3.connect(L); q = ",".join("?" * len(names))
print("== link_cre")
for r in db.execute(f"select resref,death1,death2,death3,dialog from link_cre where resref in ({q})", names): print(r)
print("== link_are_actor")
for r in db.execute(f"select area,name,cre,x,y from link_are_actor where cre in ({q})", names): print(r)
print("== ENELIA/ENNELIA context")
for root, _, fs in os.walk(E):
    for f in fs:
        if f.upper() in ("31BRASTO.D", "3000BRSC.BAF"):
            p = os.path.join(root, f)
            if "2_logic" not in p and "bcs_decompiled" not in p: continue
            lines = open(p, encoding="cp1251", errors="replace").read().splitlines()
            for i, s in enumerate(lines):
                if "enelia" in s.lower() or "ennelia" in s.lower():
                    print("--", p, i + 1)
                    print("\n".join(lines[max(0, i - 3): i + 4]))