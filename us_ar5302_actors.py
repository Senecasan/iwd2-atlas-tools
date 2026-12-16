# Read-only: lists AR5302 actors (ARE) joined with CRE data from atlas_links.db.
# Usage: py us_ar5302_actors.py C:\Games\IWD2_Atlas_Tools\atlas_links.db > C:\Games\us_ar5302_actors.txt
import sqlite3, sys
db = sys.argv[1]
c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
cols = [r[1] for r in c.execute("pragma table_info(link_cre)")]
want = [x for x in ("ea","general","race","class","dialog","scr_override","scr_special1","scr_special2","scr_special3","scr_combat","scr_movement","scr_team") if x in cols]
sel = ",".join("c.%s AS cre_%s" % (x, x) for x in want)
sql = ("select a.idx,a.name,a.cre,a.dialog,a.scr_override,a.scr_special1,a.scr_special2,a.scr_special3,"
       "a.scr_combat,a.scr_movement,a.scr_team,a.flags,a.difficulty" + ("," + sel if sel else "") +
       " from link_are_actor a left join link_cre c on c.resref=a.cre where a.area='AR5302' order by a.idx")
cur = c.execute(sql)
print(" | ".join(d[0] for d in cur.description))
for r in cur:
    print(" | ".join("" if v is None else str(v) for v in r))
