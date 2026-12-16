#!/usr/bin/env python3
# 50_build_links.py: строит связи диалогов в НОВОМ файле atlas_links.db. atlas.db открывается только на чтение.
# Запуск: py 50_build_links.py --db "C:\Games\IWD2_Atlas_Tools\atlas.db" --out "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > links_report.txt
import argparse, os, re, sqlite3, collections

ap = argparse.ArgumentParser()
ap.add_argument("--db", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()

src = sqlite3.connect("file:%s?mode=ro" % a.db.replace("\\", "/"), uri=True)
if os.path.exists(a.out):
    os.remove(a.out)
dst = sqlite3.connect(a.out)
dst.executescript("""
create table link_dlg_var(dlg text, place text, var text, scope text, access text, fn text);
create table link_dlg_effect(dlg text, state text, idx text, kind text, arg1 text, arg2 text, arg3 text, raw text);
create table link_dlg_journal(dlg text, state text, idx text, journal_kind text, strref text);
create table link_dlg_goto(dlg text, state text, idx text, target_type text, target_dlg text, target_state text);
create index i_v on link_dlg_var(var); create index i_e on link_dlg_effect(kind, arg1);
""")

# 1. переменные: имя приводится к верхнему регистру, scope к верхнему
n = 0
for dlg, var, scope, access, fn, place in src.execute("select dlg,var,scope,access,fn,place from dlg_vars"):
    dst.execute("insert into link_dlg_var values(?,?,?,?,?,?)",
                (dlg, place, (var or "").strip().upper(), (scope or "").upper(), access, fn))
    n += 1
print("link_dlg_var:", n)

# 2. действия переходов: разбор вызовов вида Name(arg,arg,...), включая вложенные
call_re = re.compile(r"\b([A-Za-z_]\w*)\(")

def split_args(s):
    out, depth, cur, q = [], 0, "", False
    for ch in s:
        if ch == '"':
            q = not q
        if not q:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                out.append(cur.strip()); cur = ""; continue
        cur += ch
    out.append(cur.strip())
    return out

def calls(text):
    for m in call_re.finditer(text):
        i, depth, q = m.end(), 1, False
        j = i
        while j < len(text) and depth:
            ch = text[j]
            if ch == '"':
                q = not q
            elif not q:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
            j += 1
        yield m.group(1), split_args(text[i:j - 1])

KIND = {
    "addxpvar": "xp_var", "addexperienceparty": "xp_party", "addexperienceplayer": "xp_player",
    "giveitemcreate": "item_create", "giveitem": "item_give", "takepartyitem": "item_take",
    "takepartyitemnum": "item_take", "takepartygold": "gold_take", "givepartygold": "gold_give",
    "givegoldforce": "gold_give", "destroyitem": "item_destroy", "startstore": "store",
    "createcreature": "spawn", "createcreatureobject": "spawn", "changeenemyally": "ea_change",
    "reputationset": "rep_set", "incrementglobal": "var_inc", "setglobal": "var_set",
    "setglobaltimer": "timer_set", "startdialogueNoSet".lower(): "dialog_start", "setdialog": "dialog_set",
    "moveToarea".lower(): "area_move", "joinparty": "join", "leaveparty": "leave", "destroyself": "destroy_self",
    "attack": "attack", "enemy": "ea_change", "ally": "ea_change", "dialogue": "dialog_start",
}
hist = collections.Counter()
kinds = collections.Counter()
rows = src.execute("select dlg,state,idx,action from dlg_transitions where action is not null and action<>''").fetchall()
for dlg, state, idx, action in rows:
    for fn, args in calls(action):
        hist[fn] += 1
        k = KIND.get(fn.lower())
        if not k:
            continue
        args = (args + ["", "", ""])[:3]
        kinds[k] += 1
        dst.execute("insert into link_dlg_effect values(?,?,?,?,?,?,?,?)",
                    (dlg, str(state), str(idx), k, args[0].strip('"'), args[1].strip('"'), args[2].strip('"'), fn))

# 3. журнал и переходы между диалогами
for dlg, state, idx, jk, js, tt, td, ts in src.execute(
        "select dlg,state,idx,journal_kind,journal_strref,target_type,target_dlg,target_state from dlg_transitions"):
    if js not in (None, ""):
        dst.execute("insert into link_dlg_journal values(?,?,?,?,?)", (dlg, str(state), str(idx), jk, str(js)))
    if td not in (None, "") or tt not in (None, ""):
        dst.execute("insert into link_dlg_goto values(?,?,?,?,?,?)", (dlg, str(state), str(idx), tt, td, str(ts)))
dst.commit()

print("\nlink_dlg_effect по видам:", dict(kinds.most_common()))
# 3b. AddJournalEntry from D actions [US tools fix 2026-12-06]
import re as _re
_aj = _re.compile(r'AddJournalEntry\(\s*#?(\d+)', _re.I)
n_aj = 0
for _dlg, _st, _ix, _act in src.execute("select dlg,state,idx,action from dlg_transitions where action like '%AddJournalEntry%'"):
    for _m in _aj.finditer(_act or ''):
        dst.execute('insert into link_dlg_journal values(?,?,?,?,?)', (_dlg, str(_st), str(_ix), 'ADDJOURNALENTRY', _m.group(1)))
        n_aj += 1
dst.commit()
print('link_dlg_journal AddJournalEntry rows:', n_aj)
print("link_dlg_journal:", dst.execute("select count(*) from link_dlg_journal").fetchone()[0])
print("link_dlg_goto:", dst.execute("select count(*) from link_dlg_goto").fetchone()[0],
      "; внешних (target_dlg отличается):",
      dst.execute("select count(*) from link_dlg_goto where target_dlg<>'' and upper(target_dlg)<>upper(dlg)").fetchone()[0])
print("\nвсе функции в действиях (топ 70):")
print("; ".join("%s=%d" % x for x in hist.most_common(70)))

# 4. сводка по переменным: кто пишет, кто читает
print("\nпеременные: записи/чтения по диалогам")
q = dst.execute("""select var,
   sum(case when access='write' then 1 else 0 end), sum(case when access='read' then 1 else 0 end),
   count(distinct dlg) from link_dlg_var group by var""").fetchall()
w_only = [r for r in q if r[1] > 0 and r[2] == 0]
r_only = [r for r in q if r[2] > 0 and r[1] == 0]
print("всего %d; только пишутся в диалогах %d; только читаются в диалогах %d" % (len(q), len(w_only), len(r_only)))
print("топ-15 только читаемых (писатель вне диалогов):", ", ".join(r[0] for r in sorted(r_only, key=lambda r: -r[2])[:15]))
print("топ-15 только пишущихся:", ", ".join(r[0] for r in sorted(w_only, key=lambda r: -r[1])[:15]))
dst.close(); src.close()
