# -*- coding: utf-8 -*-
"""21_audit_dlg_defects.py — поиск кандидатов в дефекты диалогов (только чтение БД и BAF).
Запуск: py 21_audit_dlg_defects.py [DB_PATH] [RAW_DIR] [OUT_DIR]
Результат: OUT_DIR\\defects_dlg.md и defects_dlg.csv. Все пункты — КАНДИДАТЫ [H]; перед правкой нужен [V] или сверка с файлом."""
import sqlite3, os, re, sys, csv, collections

DB  = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
RAW = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Raw"
OUT = sys.argv[3] if len(sys.argv) > 3 else r"C:\Games\IWD2_Atlas_Tools\reports"
os.makedirs(OUT, exist_ok=True)

def vis(s):
    return "".join(ch if ord(ch) >= 32 else chr(0x2400 + ord(ch)) for ch in (s or ""))

c = sqlite3.connect(DB)
rows = []   # (код, важность, dlg, место, описание)
def add(code, sev, dlg, place, text):
    rows.append((code, sev, dlg, place, text))

# --- имена переменных из BAF (корень RAW_DIR) ---
baf_vars = collections.defaultdict(set)   # name.lower -> {файлы}
VRE = re.compile(r'"([^"\r\n]+)"\s*,\s*"([^"\r\n]*)"')
for fn in os.listdir(RAW):
    if fn.upper().endswith('.BAF'):
        b = open(os.path.join(RAW, fn), 'rb').read()
        try: t = b.decode('utf-8')
        except UnicodeDecodeError: t = b.decode('cp1251', 'replace')
        for m in VRE.finditer(t):
            baf_vars[m.group(1).lower()].add(fn.upper())

# --- 1. переменные: читаются без писателя / пишутся без читателя ---
acc = collections.defaultdict(lambda: {'r': [], 'w': []})
for dlg, var, scope, access, fn, place in c.execute("select dlg,var,scope,access,fn,place from dlg_vars"):
    acc[var]['r' if access == 'read' else 'w'].append((dlg, place))
for var, a in acc.items():
    ext = baf_vars.get(var.lower())
    if a['r'] and not a['w']:
        add('VAR_READ_NO_WRITER', 'med' if not ext else 'low', a['r'][0][0], a['r'][0][1],
            f"{vis(var)}: читается в диалогах ({len(a['r'])}), писателя в диалогах нет; BAF: {sorted(ext) if ext else 'нет'}")
    if a['w'] and not a['r']:
        add('VAR_WRITE_NO_READER', 'low' if not ext else 'info', a['w'][0][0], a['w'][0][1],
            f"{vis(var)}: пишется ({len(a['w'])}), читателя в диалогах нет; BAF: {sorted(ext) if ext else 'нет'}")

# --- 2. «близнецы» имён: регистр, управляющие символы, подчёркивания ---
def norm(v):
    return re.sub(r'[\x00-\x1f_\s]', '', v).lower()
groups = collections.defaultdict(list)
for var in acc:
    groups[norm(var)].append(var)
for k, vs in groups.items():
    if len(vs) > 1:
        first = acc[vs[0]]['r'] + acc[vs[0]]['w']
        case_only = len({v.lower() for v in vs}) == 1
        add('VAR_TWINS_CASE' if case_only else 'VAR_TWINS', 'low' if case_only else 'high', first[0][0] if first else '', first[0][1] if first else '',
            ("различие только регистра [H: движок регистр не различает]: " if case_only else "близнецы имён: ") + " | ".join(vis(v) for v in vs))

incoming = collections.Counter()
for d_, tt_, td_, ts_ in c.execute("select dlg,target_type,target_dlg,target_state from dlg_transitions"):
    if tt_ == 'goto': incoming[(d_, ts_)] += 1
    elif tt_ == 'extern': incoming[(td_, ts_)] += 1
# --- 3. противоречивые условия (простые конъюнкции Global/GlobalLT/GlobalGT) ---
CRE = re.compile(r'(?<![!\w])(Global|GlobalLT|GlobalGT)\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*(-?\d+)\s*\)')
def constraints(text):
    if not text or 'Or(' in text or '!' in text:
        return None
    d = {}
    for fn, v, s, n in CRE.findall(text):
        n = int(n)
        lo, hi = d.get((v, s), (-10**9, 10**9))
        if fn == 'Global': lo, hi = max(lo, n), min(hi, n)
        elif fn == 'GlobalGT': lo = max(lo, n + 1)
        else: hi = min(hi, n - 1)
        d[(v, s)] = (lo, hi)
    return d
def merge(a, b):
    out = dict(a)
    for k, (lo, hi) in b.items():
        l0, h0 = out.get(k, (-10**9, 10**9))
        out[k] = (max(l0, lo), min(h0, hi))
    return out
states = {(d, s): (w, t) for d, s, w, t in c.execute("select dlg,state,weight,trigger from dlg_states")}
for (d, s), (w, t) in states.items():
    st = constraints(t)
    if st is not None and any(lo > hi for lo, hi in st.values()):
        add('STATE_CONTRADICTION', 'high', d, f"s{s}", "триггер состояния сам себе противоречит: " + vis(t.replace("\n", " "))[:200])
for d, s, i, cond, rs, tg_t, tg_d, tg_s in c.execute("select dlg,state,idx,cond,reply_strref,target_type,target_dlg,target_state from dlg_transitions"):
    st = constraints(states[(d, s)][1]) if (d, s) in states else None
    ct = constraints(cond)
    if st is None or ct is None or not ct:
        continue
    m = merge(st, ct)
    bad = [k for k, (lo, hi) in m.items() if lo > hi]
    if bad:
        n_in = incoming[(d, s)]
        add('REPLY_UNREACHABLE', 'high' if n_in == 0 else 'low', d, f"s{s}.{i}",
            f"входящих переходов: {n_in} ("+("состояние входное, триггер проверяется всегда" if n_in == 0 else "при входе по GOTO триггер не проверяется — вероятно ложное срабатывание")+f"); условие реплики несовместимо с триггером состояния по {vis(bad[0][0])}: "
            f"триггер {vis(states[(d, s)][1].strip())[:120]} / условие {vis(cond.strip())[:120]}")

# --- 4. висячие цели, мёртвые состояния ---
have = set(states)
for d, s, i, tt, td, ts in c.execute("select dlg,state,idx,target_type,target_dlg,target_state from dlg_transitions"):
    if tt == 'goto':
        k = (d, ts)
    elif tt == 'extern':
        k = (td, ts)
    else:
        continue
    if k not in have:
        add('DANGLING_TARGET', 'info' if k[0] == 'NONE' else 'high', d, f"s{s}.{i}", f"переход ведёт в несуществующее состояние {k[0]} {k[1]} [в загруженных файлах]")
for (d, s), (w, t) in states.items():
    if not (t or '').strip() and incoming[(d, s)] == 0:
        add('DEAD_STATE', 'med', d, f"s{s}", "состояние без триггера и без входящих переходов")

# --- 5. «глотающий» переход NPC без реплики и без условия не последний ---
trs = collections.defaultdict(list)
for d, s, i, cond, rs, act, jk, js, jt, tt, td, ts in c.execute(
        "select dlg,state,idx,cond,reply_strref,action,journal_kind,journal_strref,journal_text,target_type,target_dlg,target_state from dlg_transitions order by dlg,state,idx"):
    trs[(d, s)].append(dict(i=i, cond=(cond or '').strip(), rs=rs, act=(act or '').strip(), jk=jk, js=js, jt=jt, tt=tt, td=td, ts=ts))
for (d, s), lst in trs.items():
    for k, t in enumerate(lst[:-1]):
        if t['rs'] is None and not t['cond']:
            add('SHADOWING', 'med', d, f"s{s}.{t['i']}", f"безусловный переход без реплики не последний — следующие ({len(lst)-k-1}) не сработают [H: правило первого подходящего перехода NPC]")
            break
    for t in lst:
        if t['js'] is not None and not (t['jt'] or '').strip():
            add('JOURNAL_NO_TEXT', 'med', d, f"s{s}.{t['i']}", f"journal strref {t['js']}: текст пуст в экспорте")

# --- 6. асимметрия среди «сестёр»: в ОДНОМ состоянии одна и та же реплика (reply_strref) ведёт в разные цели по разным условиям,
#        у одной из сестёр есть XP/журнал, у другой нет DO и журнала (образец: 41XHAAN s10.0 и s10.1) ---
for (d, s), lst in trs.items():
    by = collections.defaultdict(list)
    for t in lst:
        if t['rs'] is not None:
            by[t['rs']].append(t)
    for rs, ts_ in by.items():
        rich = [t for t in ts_ if t['js'] is not None or 'AddXP' in t['act']]
        plain = [t for t in ts_ if t['js'] is None and not t['act']]
        if rich and plain:
            for t in plain:
                add('ASYM_SIBLING', 'med', d, f"s{s}.{t['i']}",
                    f"реплика #{rs} без DO/журнала (→ {t['td'] or d} s{t['ts']}); сестра(ы) {[f's{s}.{r['i']}' for r in rich]} имеют XP/журнал; условия: {vis(t['cond'])[:80]} / {vis(rich[0]['cond'])[:80]}")

sev_ord = {'high': 0, 'med': 1, 'low': 2, 'info': 3}
rows.sort(key=lambda r: (sev_ord[r[1]], r[0], r[2], r[3]))
with open(os.path.join(OUT, 'defects_dlg.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['code', 'severity', 'dlg', 'place', 'text'])
    for r in rows: w.writerow(r)
cnt = collections.Counter((r[0], r[1]) for r in rows)
with open(os.path.join(OUT, 'defects_dlg.md'), 'w', encoding='utf-8') as f:
    f.write("# Кандидаты в дефекты диалогов (все [H], нужна сверка/[V])\n\n| код | важн. | кол-во |\n|---|---|---|\n")
    for (k, sv), n in sorted(cnt.items(), key=lambda x: (sev_ord[x[0][1]], x[0][0])):
        f.write(f"| {k} | {sv} | {n} |\n")
    cur = None
    for code, sev, d, place, text in rows:
        if sev in ('low', 'info'):
            continue
        if code != cur:
            f.write(f"\n## {code} ({sev})\n"); cur = code
        f.write(f"- `{d}` {place}: {text}\n")
print("Кандидатов:", len(rows))
for (k, sv), n in sorted(cnt.items(), key=lambda x: (sev_ord[x[0][1]], x[0][0])):
    print(f"  {sv:5} {k:22} {n}")
print("Отчёт:", os.path.join(OUT, 'defects_dlg.md'))
