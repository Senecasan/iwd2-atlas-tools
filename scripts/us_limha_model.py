import sqlite3, sys
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
c = sqlite3.connect(db)
P = "50LIMHA%"
cols = ["cre","scr_override","scr_team","scr_combat","scr_special1","scr_special2","scr_special3","scr_movement"]
w = " or ".join(f"{k} like ?" for k in cols)
print("== link_are_actor: Лима ==")
for r in c.execute(f"select area,idx,name,cre,scr_override,scr_team,scr_combat,scr_special1,scr_special2,scr_special3,scr_movement from link_are_actor where {w}", [P]*len(cols)):
    print(r)
print("== link_var_usage: колонки ==")
cn = [r[1] for r in c.execute("pragma table_info(link_var_usage)")]
print(cn)
vc = "var" if "var" in cn else cn[0]
for pat in ("%LIMHA_SPARED%", "LIHMA_OUTSIDE", "%LIMHA%"):
    print("--", pat)
    for r in c.execute(f"select * from link_var_usage where upper({vc}) like upper(?)", (pat,)):
        print(r)
print("== любые строки link_var_usage от скриптов 50LIMHA0/1 ==")
for r in c.execute("select * from link_var_usage where upper(src_name) like '50LIMHA%'" if "src_name" in cn else "select 1 where 0"):
    print(r)
print("== типы источников ==")
for k in cn:
    if "type" in k or "kind" in k or "src" in k:
        print(k, c.execute(f"select {k},count(*) from link_var_usage group by {k} limit 15").fetchall())
