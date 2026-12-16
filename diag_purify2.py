# usage: py diag_purify2.py [atlas.db]
import sqlite3, sys, re
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
c = sqlite3.connect(db)
print("--- имена (hex последнего символа) ---")
for (v,) in c.execute("select distinct var from dlg_vars where var like 'SH_Purify_Pool%'"):
    print(repr(v), len(v), v[-1].encode('cp1251').hex())
def show(dlg, state, idx):
    r = c.execute("select cond, action, target_dlg, target_state from dlg_transitions where dlg=? and state=? and idx=?", (dlg,state,idx)).fetchone()
    s = c.execute("select trigger from dlg_states where dlg=? and state=?", (dlg,state)).fetchone()
    print("=== %s s%d.%d\n state trigger: %r\n cond: %r\n action: %r\n target: %r" % (dlg,state,idx,s[0] if s else None,r[0],r[1],r[2:]))
for d,s,i in [("64ORRICK",20,1),("64ORRICK",52,6),("67TORAL",19,0),("67TORAL",26,0)]:
    show(d,s,i)
for (st,) in c.execute("select distinct state from dlg_states where dlg='67TORAL' and state in (26,31,43)"):
    r = c.execute("select trigger from dlg_states where dlg='67TORAL' and state=?", (st,)).fetchone()
    print("67TORAL s%d trigger: %r" % (st, r[0]))
