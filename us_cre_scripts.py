# -*- coding: utf-8 -*-
"""ТОЛЬКО ЧТЕНИЕ. Слоты скриптов, диалог и EA у указанных CRE из link_cre; где CRE стоит в ARE (link_are_actor).
Использование: py us_cre_scripts.py "<atlas_links.db>" USGEOF USVREK USVUNA USSERS USXHAA USEMMA"""
import sqlite3, sys
if len(sys.argv) < 3:
    sys.exit(__doc__)
c = sqlite3.connect("file:%s?mode=ro" % sys.argv[1].replace("\\", "/"), uri=True)
for r in sys.argv[2:]:
    r = r.upper()
    print("=== CRE", r)
    rows = c.execute("select resref,path,ea,dialog,scr_override,scr_special3,scr_special2,scr_combat,scr_movement,scr_team,scr_special1 from link_cre where upper(resref)=?", (r,)).fetchall()
    if not rows:
        print("  в link_cre нет")
    for x in rows:
        print("  path=%s ea=%s dialog=%s" % (x[1], x[2], x[3]))
        print("  override=%s special3=%s special2=%s combat=%s movement=%s team=%s special1=%s" % tuple(x[4:]))
    for a in c.execute("select area,idx,name,dialog,scr_override,scr_team,scr_special1 from link_are_actor where upper(cre)=?", (r,)):
        print("  ARE %s #%s %s dialog=%s override=%s team=%s special1=%s" % a)
