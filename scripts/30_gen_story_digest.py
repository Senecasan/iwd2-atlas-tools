# usage: py 30_gen_story_digest.py [chapter 1..6] [atlas.db]
# Строит сжатые дайджесты диалогов главы из atlas.db (таблицы dlg_dialogs, dlg_states, dlg_transitions, dlg_vars).
# Без ИИ. Результат: story_digest_ch<N>.md (по ~1.5 КБ на диалог). Колонки журнала определяются автоматически.
import sqlite3, sys, re, os
ch = int(sys.argv[1]) if len(sys.argv) > 1 else 1
db = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
PREFIX = {1: ("10","11","12"), 2: ("20","21"), 3: ("30","31"), 4: ("40","41"),
          5: ("50","51","52","53"), 6: ("60","61","62","63","64","65","66","67")}
# Имена вида US*J/US*P (присоединение/выход NPC EE) идут отдельным блоком
c = sqlite3.connect(db); c.row_factory = sqlite3.Row
def cols(t): return [r[1] for r in c.execute(f'pragma table_info("{t}")')]
tc = cols("dlg_transitions"); sc = cols("dlg_states")
jcols = [x for x in tc if x.lower().startswith("journal")]
jtext = next((x for x in jcols if "text" in x.lower()), None)
jref = next((x for x in jcols if x != jtext), None)
def short(s, n):
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return s if len(s) <= n else s[:n-1] + "…"
dlgs = [r["dlg"] for r in c.execute("select dlg from dlg_dialogs order by dlg")]
want = [d for d in dlgs if d[:2] in PREFIX.get(ch, ())]
if ch == 0: want = [d for d in dlgs if d.upper().startswith("US")]
out = []
for d in want:
    layer = c.execute("select layer from dlg_dialogs where dlg=?", (d,)).fetchone()
    n_st = c.execute("select count(*) from dlg_states where dlg=?", (d,)).fetchone()[0]
    n_tr = c.execute("select count(*) from dlg_transitions where dlg=?", (d,)).fetchone()[0]
    lines = [r["text"] for r in c.execute(
        "select text from dlg_states where dlg=? and text is not null and length(text)>20 order by weight, state", (d,))]
    first = short(lines[0], 220) if lines else ""
    # характерные реплики: самые длинные из оставшихся (до 3)
    rest = sorted(set(lines[1:]), key=len, reverse=True)[:2]
    acts = [r["action"] or "" for r in c.execute("select action from dlg_transitions where dlg=?", (d,))]
    blob = " ".join(acts)
    xp = sorted(set(re.findall(r'AddXPVar\("([^"]+)"', blob, re.I)))
    items = sorted(set(x.strip() for x in re.findall(r'GiveItemCreate\("([^"]+)"', blob, re.I)))[:6]
    gold = re.findall(r'(?:GivePartyGold|TakePartyGold)\((\d+)\)', blob, re.I)
    conds = " ".join((r["cond"] or "") for r in c.execute("select cond from dlg_transitions where dlg=?", (d,)))
    skills = sorted(set(m.upper() for m in re.findall(r',\s*(\w+)\)\s*', " ".join(re.findall(r'CheckSkill\w+\([^)]*\)', conds)))))
    acc = [r[0] for r in c.execute("select distinct access from dlg_vars")]
    wacc = [a for a in acc if a and re.search(r"set|write|w$|^w", a, re.I)]
    sets = []
    if wacc:
        q = ",".join("?" * len(wacc))
        sets = [r["var"] for r in c.execute(
            f"select var, count(*) n from dlg_vars where dlg=? and access in ({q}) group by var order by n desc limit 8", (d, *wacc))]
    if not sets:  # запасной вариант: по имени функции записи
        sets = [r["var"] for r in c.execute(
            "select var, count(*) n from dlg_vars where dlg=? and (lower(fn) like 'set%' or lower(fn) like 'increment%' or lower(fn) like 'bit%') group by var order by n desc limit 8", (d,))]
    qv = [r["var"] for r in c.execute(
        "select var, count(*) n from dlg_vars where dlg=? and (var like '%Quest%' or var like '%Dead%' or var like '%Told%' or var like '%Know%') group by var order by n desc limit 6", (d,))]
    j = []
    if jtext:
        for r in c.execute(f"select distinct {jtext} t from dlg_transitions where dlg=? and {jtext} is not null and length({jtext})>3 limit 3", (d,)):
            j.append(short(r["t"], 160))
    out.append(f"## {d} ({layer[0] if layer else '?'}) — {n_st} сост., {n_tr} перех.")
    if first: out.append(f"- Первая реплика: {first}")
    for t in rest: out.append(f"- Реплика: {short(t, 170)}")
    if j: out.append("- Журнал: " + " | ".join(j))
    if sets: out.append("- Ставит переменные: " + ", ".join(sets))
    if qv: out.append("- Квестовые переменные: " + ", ".join(qv))
    if xp: out.append("- XP: " + ", ".join(xp))
    if items: out.append("- Предметы: " + ", ".join(items))
    if gold: out.append("- Золото: " + ", ".join(sorted(set(gold))))
    if skills: out.append("- Проверки навыков: " + ", ".join(skills))
    out.append("")
fn = f"story_digest_ch{ch}.md"
open(fn, "w", encoding="utf-8").write(f"# Дайджесты диалогов, глава {ch}\n\n" + "\n".join(out))
print("access:", acc, "| fn:", [r[0] for r in c.execute("select distinct fn from dlg_vars limit 40")])
print(fn, len(want), "диалогов,", os.path.getsize(fn), "байт; журнал:", jtext, jref)
