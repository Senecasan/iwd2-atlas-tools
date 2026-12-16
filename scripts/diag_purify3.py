# usage: py diag_purify3.py [atlas.db]
import sqlite3, sys
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
c = sqlite3.connect(db)
for st, idx, cond, tgt in c.execute("select state, idx, cond, target_state from dlg_transitions where dlg='20RIKI' and cond like '%SH_Purify_Pool%' order by state, idx"):
    print("20RIKI s%d.%d -> %s\n   cond: %r" % (st, idx, tgt, cond))
for (st, trig) in c.execute("select state, trigger from dlg_states where dlg='20RIKI' and trigger like '%SH_Purify_Pool%'"):
    print("20RIKI state s%d trigger: %r" % (st, trig))
