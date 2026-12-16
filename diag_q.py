# py diag_q.py — где и как используются SH_Purify_Pool* и 52Svaltid_Sersa* в БД Атласа
import sqlite3
c = sqlite3.connect('../atlas.db')
def vis(s): return "".join(ch if ord(ch) >= 32 or ch == "\n" else chr(0x2400 + ord(ch)) for ch in (s or "")).replace("\n", " ⏎ ")
for pat in ('%SH_Purify_Pool%', '%52Svaltid_Sersa%'):
    print("=== transitions", pat)
    for r in c.execute("select dlg,state,idx,cond,action,journal_strref from dlg_transitions where cond like ? or action like ? order by dlg,state,idx", (pat, pat)):
        print(r[0], f"s{r[1]}.{r[2]}", "| cond:", vis(r[3])[:110], "| act:", vis(r[4])[:110], "| J:", r[5])
    print("=== states", pat)
    for r in c.execute("select dlg,state,trigger from dlg_states where trigger like ? order by dlg,state", (pat,)):
        print(r[0], f"s{r[1]}", vis(r[2])[:130])
