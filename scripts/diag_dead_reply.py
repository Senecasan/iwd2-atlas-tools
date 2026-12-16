# usage: py diag_dead_reply.py [atlas.db]
import sqlite3, sys
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
c = sqlite3.connect(db)
for d, s, i in [("10HEDRON",34,5),("10REIG",16,1),("11CAHLHY",0,5),("60ISELOR",49,1),("61NHEERO",1,1)]:
    r = c.execute("select layer,source from dlg_dialogs where dlg=?", (d,)).fetchone()
    st = c.execute("select weight,trigger,from_refs from dlg_states where dlg=? and state=?", (d,s)).fetchone()
    t = c.execute("select cond,target_dlg,target_state from dlg_transitions where dlg=? and state=? and idx=?", (d,s,i)).fetchone()
    print("=== %s s%d.%d  layer/source=%s" % (d,s,i,r)); print("STATE trigger/from_refs:", st); print("REPLY cond/target:", t)
