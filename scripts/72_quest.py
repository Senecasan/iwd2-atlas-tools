#!/usr/bin/env python3
# 72_quest.py: черновик карточки квеста по переменной-ядру (шаблон спеки: выдача, участники, переменные, автомат состояний, журнал, награды, гейты, открытые вопросы).
# Всё собирается из БД; тексты и значения берутся из диалогов (SetGlobal/IncrementGlobal в действиях) и условий (Global* в триггерах).
#   py 72_quest.py --db atlas.db --links atlas_links.db --var Reig_Quest [--also Know_Arm --also ...] --out q_reig.md
import argparse, collections, datetime, re, sqlite3, sys
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--links", required=True)
ap.add_argument("--var", required=True); ap.add_argument("--also", action="append", default=[]); ap.add_argument("--out"); ap.add_argument("--max", type=int, default=40)
a = ap.parse_args()
A = sqlite3.connect(a.db); L = sqlite3.connect(a.links)
def q(c, sql, args=()):
    try: return c.execute(sql, args).fetchall()
    except Exception: return []
out = []
def p(s=""): out.append(s)
class Cut(list): pass
def cutrows(rows, n):
    c = Cut(rows[:n]); c.total = len(rows); return c
def table(head, rows):
    _table0(head, rows)
    if getattr(rows, "total", len(rows)) > len(rows): p("… показано %d из %d (ПОКАЗАНЫ НЕ ВСЕ: увеличьте --max)" % (len(rows), rows.total))
def _table0(head, rows):
    p("| " + " | ".join(head) + " |"); p("|" + "---|" * len(head))
    for r in rows: p("| " + " | ".join(str(x if x not in (None, "") else "") for x in r).replace("\n", " ") + " |")
def cut(s, n=70): s = (s or "").replace("\n", " ").replace("|", "/"); return s if len(s) <= n else s[:n] + "..."
_gl = {r[0]: r[1] for r in q(L, "select rel_path,game_layer from res_game_layer")}
prov = {(r[0], r[1]): (_gl.get(r[3], r[2] + "(папка экспорта)"), r[4]) for r in q(L, "select resref,ext,layer,rel_path,sha1 from res_current")}
def layer(n, exts):
    for e in exts:
        if (n.upper(), e) in prov: return "%s %s" % (prov[(n.upper(), e)][0], prov[(n.upper(), e)][1][:6])
    return "нет"
VARS = [a.var] + a.also
SET = lambda v: re.compile(r'(SetGlobal|IncrementGlobal|IncrementGlobalOnce|ChangeGlobal)\(\s*"%s"\s*,\s*"([^"]*)"\s*,\s*(-?\d+)' % re.escape(v), re.I)
GET = lambda v: re.compile(r'(!?)(Global\w*)\(\s*"%s"\s*,\s*"([^"]*)"\s*,\s*(-?\d+)' % re.escape(v), re.I)
p("# Черновик карточки квеста: %s" % a.var.upper()); p("Построен %s из БД Atlas. Метки: [F] из БД, [I] вывод, [H] гипотеза, [?] неизвестно. Это черновик: проверка по игре не проводилась." % datetime.datetime.now().strftime("%Y-%m-%d %H:%M")); p()
v = a.var; rg = q(L, "select status,n_read,n_write,n_engine_write,note from link_var_registry where var=?", (v.upper(),))
p("## 1. Переменная-ядро"); p("реестр: %s" % (("статус %s | читателей %s | писателей %s | писателей движка %s | %s" % rg[0]) if rg else "нет в реестре [?]"))
sc = q(L, "select scope,access,count(*) from link_var_scoped where var=? group by 1,2", (v.upper(),)); p("области: " + ", ".join("%s/%s ×%d" % x for x in sc)); p()
# --- запись (диалоги) ---
wrows = q(A, "select dlg,state,idx,cond,text,action,journal_kind,journal_strref,journal_text from dlg_transitions where upper(action) like ?", ("%" + v.upper() + "%",))
rx = SET(v); states = collections.defaultdict(list)   # value -> list of dict
for dlg, st, idx, cond, text, act, jk, js, jt in wrows:
    for m in rx.finditer(act or ""):
        eff = q(L, "select kind,arg1,arg2,arg3 from link_dlg_effect where dlg=? and state=? and idx=?", (dlg, st, idx))
        states[(m.group(2).upper(), m.group(3), m.group(1))].append(dict(dlg=dlg, st=st, idx=idx, cond=cond, text=text, js=js, jt=jt, jk=jk, eff=eff))
# --- запись (скрипты) ---
srows = q(L, "select script,block,fn,scope from link_script_var where var=? and access='write'", (v.upper(),))
sv = q(L, "select script,block,kind,arg1,arg2,arg3 from link_script_effect where upper(arg1)=? and kind='var_set'", (v.upper(),))
# --- чтение ---
cr = GET(v); reads = collections.defaultdict(list)    # (neg,fn,value) -> places
for dlg, st, cond in [(r[0], "s%s" % r[1], r[2]) for r in q(A, "select dlg,state,trigger from dlg_states where upper(trigger) like ?", ("%" + v.upper() + "%",))] + [(r[0], "s%s.%s" % (r[1], r[2]), r[3]) for r in q(A, "select dlg,state,idx,cond from dlg_transitions where upper(cond) like ?", ("%" + v.upper() + "%",))]:
    for m in cr.finditer(cond or ""): reads[(m.group(1), m.group(2), m.group(3).upper(), m.group(4))].append("dlg:%s %s" % (dlg, st))
sread = q(L, "select script,block,fn,scope from link_script_var where var=? and access='read'", (v.upper(),))
p("## 2. Автомат состояний [F dlg_transitions.action, link_dlg_effect]")
rows = []; allvals = set()
for (scope, val, fn), lst in sorted(states.items(), key=lambda x: (x[0][1].lstrip("-").zfill(6), x[0][0])):
    allvals.add(val)
    wr = "; ".join("%s:%s.%s" % (d["dlg"], d["st"], d["idx"]) for d in lst[:3]) + (" (+%d)" % (len(lst) - 3) if len(lst) > 3 else "")
    js = sorted({d["js"] for d in lst if d["js"] not in (None, "")}); side = collections.Counter()
    for d in lst:
        for k, a1, a2, a3 in d["eff"]:
            if k == "var_set" and str(a1).upper() == v.upper(): continue
            side["%s:%s" % (k, ",".join(x for x in (a1, a2) if x))] += 1
    cnd = sorted({cut(d["cond"], 60) for d in lst if d["cond"]})
    rows.append((fn, scope, val, len(lst), wr, cut(" | ".join(cnd[:2]), 100), ",".join(str(x) for x in js) or "", cut(next((d["jt"] for d in lst if d["jt"]), ""), 60), cut("; ".join("%s×%d" % kv for kv in side.most_common(6)), 90)))
table(["функция", "область", "значение", "записей", "где (диалог:состояние.реплика)", "условие реплики", "журнал strref", "текст журнала", "побочные эффекты"], cutrows(rows, a.max * 2)); p()
if srows or sv:
    p("Запись из скриптов [F link_script_var, link_script_effect]:"); table(["скрипт", "блок", "функция", "область", "значение"], [(r[0], r[1], r[2], r[3], "") for r in srows[:a.max]] + [(r[0], r[1], "var_set", r[4], r[5]) for r in sv[:a.max]]); p()
# --- переменные участники ---
p("## 3. Побочные флаги в тех же репликах [F link_dlg_effect]")
fl = collections.Counter()
for lst in states.values():
    for d in lst:
        for k, a1, a2, a3 in d["eff"]:
            if k == "var_set" and str(a1).upper() != v.upper(): fl[(a1, a2, a3)] += 1
table(["переменная", "область", "значение", "n"], [k + (n,) for k, n in fl.most_common(a.max)]); p()
# --- журнал ---
p("## 4. Журнал [F dlg_transitions.journal_*]")
jr = collections.OrderedDict()
for (scope, val, fn), lst in states.items():
    for d in lst:
        if d["js"] not in (None, ""): jr.setdefault(d["js"], set()).add(val)
table(["strref", "значения квеста", "текст"], [(k, ",".join(sorted(vv)), cut(next((d["jt"] for lst in states.values() for d in lst if d["js"] == k and d["jt"]), ""), 110)) for k, vv in sorted(jr.items(), key=lambda x: str(x[0]))][:a.max]); p()
wd = sorted({d["dlg"] for lst in states.values() for d in lst})
p("Журнал диалогов-писателей (все записи; привязка к значению квеста только если в той же реплике) [F dlg_transitions]")
jrows = []
for d_ in wd:
    for st_, idx_, jk_, js_, jt_, act_ in q(A, "select state,idx,journal_kind,journal_strref,journal_text,action from dlg_transitions where dlg=? and journal_strref is not null and journal_strref!=''", (d_,)):
        jrows.append((d_, "%s.%s" % (st_, idx_), jk_, js_, cut(jt_, 80), "да" if rx.search(act_ or "") else ""))
table(["диалог", "состояние.реплика", "вид", "strref", "текст", "ставит значение"], cutrows(jrows, a.max)); p()
# --- граф диалога-писателя ---
def graph_section(d_):
    tr = q(A, "select state,idx,cond,text,action,journal_strref,target_type,target_dlg,target_state from dlg_transitions where dlg=? order by state,idx", (d_,))
    if not tr: return
    stx = {int(r[0]): (r[1], r[2]) for r in q(A, "select state,trigger,text from dlg_states where dlg=?", (d_,)) if str(r[0]).lstrip("-").isdigit()}
    def isint(x): return str(x).lstrip("-").isdigit()
    edges = collections.defaultdict(list); inc = collections.defaultdict(list); marks = {}
    for st, idx, cond, text, act, js, tt, td, ts in tr:
        if not isint(st): continue
        st = int(st)
        mk = []
        m = rx.search(act or "")
        if m: mk.append("=%s" % m.group(3))
        if js not in (None, ""): mk.append("J%s" % js)
        marks[(st, str(idx))] = (cond, text, " ".join(mk), tt, td, ts, act)
        if tt and tt != "exit" and isint(ts) and (not td or td.upper() == d_.upper()):
            edges[st].append((int(ts), str(idx))); inc[int(ts)].append((st, str(idx)))
    ext_in = q(L, "select count(*) from link_dlg_goto where target_dlg=? and dlg!=?", (d_, d_))
    allst = {k[0] for k in marks}
    roots = sorted(s_ for s_ in allst if s_ not in inc)
    # кратчайшие пути от корней
    par = {r_: None for r_ in roots}; dq = collections.deque(roots)
    while dq:
        u = dq.popleft()
        for w, ix in edges.get(u, []):
            if w not in par: par[w] = (u, ix); dq.append(w)
    key = {k for k, v_ in marks.items() if v_[2]}
    p("### Граф диалога %s [F dlg_transitions]" % d_)
    p("состояний с репликами: %d | корней (нет входящих внутри диалога): %d %s | входов из других диалогов: %s" % (len(allst), len(roots), roots[:12], ext_in[0][0] if ext_in else "?")); p()
    prow = []
    for (st, ix) in sorted(key, key=lambda k: (k[0], int(k[1]) if k[1].isdigit() else 0)):
        if not any(c in marks[(st, ix)][2] for c in ("=",)): continue
        chain = []; u = st
        while u is not None and par.get(u) is not None:
            pu, pix = par[u]; chain.append("s%s.%s" % (pu, pix)); u = pu
        conds = []
        if u in par:
            u2 = st
            while par.get(u2) is not None:
                pu, pix = par[u2]; c_ = marks.get((pu, pix), ("",))[0]
                if c_: conds.append(cut(c_, 45))
                u2 = pu
        prow.append(("s%s.%s" % (st, ix), marks[(st, ix)][2], " → ".join(chain[::-1]) + (" → " if chain else "") + "s%s.%s" % (st, ix) if st in par else "корень не найден", cut(marks[(st, ix)][0], 70), cut(" ; ".join(reversed(conds)), 110)))
    p("Пути к репликам, ставящим значение (кратчайший от корня) [I]:"); table(["реплика", "метки", "путь", "условие реплики", "условия по пути"], cutrows(prow, a.max)); p()
    rel = set(); 
    for (st, ix) in key: rel.add(st)
    anc = set(rel); fr = set(rel)
    for _ in range(3):
        fr = {x for f in fr for x, _i in inc.get(f, [])} - anc; anc |= fr
    desc = set(rel); fr = set(rel)
    for _ in range(2):
        fr = {w for f in fr for w, _i in edges.get(f, [])} - desc; desc |= fr
    R = sorted(anc | desc)
    p("Подграф вокруг значений и журнала (предки до 3, потомки до 2 шагов), состояний %d из %d [I]:" % (len(R), len(allst)))
    rows = []
    for st in R[:a.max * 2]:
        trg = stx.get(st, ("", ""))
        rows.append(("s%s" % st, cut(trg[0], 50), cut(trg[1], 60), "", ""))
        for (s2, ix), v2 in sorted(marks.items(), key=lambda kv: (kv[0][0], int(kv[0][1]) if kv[0][1].isdigit() else 0)):
            if s2 != st: continue
            dest = "exit" if v2[3] == "exit" else ("%s:s%s" % (v2[4], v2[5]) if v2[4] and v2[4].upper() != d_.upper() else "s%s" % v2[5])
            rows.append(("  .%s" % ix, cut(v2[0], 50), cut(v2[1], 60), "→ %s %s" % (dest, v2[2]), cut(v2[6], 110)))
    table(["узел", "условие / триггер", "текст", "переход и метки", "действие (сырое)"], rows[:a.max * 4]); p()
for d_ in wd[:3]: graph_section(d_)
# --- награды ---
p("## 5. Награды в тех же репликах [F link_dlg_effect]")
rw = collections.Counter()
for lst in states.values():
    for d in lst:
        for k, a1, a2, a3 in d["eff"]:
            if k in ("xp_var", "item_create", "item_give", "item_take", "item_destroy", "gold_give", "gold_take", "join", "leave", "spawn", "ea_change") or k.startswith(("gold", "item", "xp")): rw[(k, a1, a2)] += 1
table(["вид", "arg1", "arg2", "n"], [k + (n,) for k, n in rw.most_common(a.max)]); p()
# --- гейты ---
p("## 6. Гейты: кто читает состояние [F dlg_states.trigger, dlg_transitions.cond, link_script_var]")
table(["функция", "значение", "где (диалог состояние)"], [("%s%s" % k[:2], k[3], "; ".join(sorted(set(v_))[:6]) + (" (+%d)" % (len(set(v_)) - 6) if len(set(v_)) > 6 else "")) for k, v_ in sorted(reads.items(), key=lambda x: (x[0][3].lstrip("-").zfill(6)))][:a.max]); p()
if sread: p("читают скрипты: " + ", ".join("%s(блок %s,%s)" % (r[0], r[1], r[3]) for r in sread[:15])); p()
# --- участники ---
p("## 7. Участники [F link_dlg_place, link_are_actor]")
dl = sorted({d["dlg"] for lst in states.values() for d in lst} | {x[0].split(" ")[0][4:] for v_ in reads.values() for x in [(y,) for y in v_]})
prow = []
for d in dl:
    pl = q(L, "select area,actor_name,source from link_dlg_place where dlg=?", (d,))
    role = ("пишет" if any(d == x["dlg"] for lst in states.values() for x in lst) else "") + ("/читает" if any(("dlg:" + d + " ") in y for v_ in reads.values() for y in v_) else "")
    prow.append((d, role.strip("/"), "; ".join("%s/%s (%s)" % x for x in pl[:3]) or "нигде [?]", layer(d, (".d",))))
table(["диалог", "роль", "где применяется", "слой"], cutrows(prow, a.max)); p()
# --- открытые вопросы ---
p("## 7b. Самопроверка связки dlg_transitions и link_dlg_effect [F]")
T = {(d["dlg"], d["st"], d["idx"], val) for (sc_, val, fn_), lst in states.items() for d in lst}
E_ = {(r[0], r[1], r[2], str(r[3])) for r in q(L, "select dlg,state,idx,arg3 from link_dlg_effect where kind='var_set' and upper(arg1)=?", (v.upper(),))}
Tn = {(str(a_), str(b_), str(c_)) for a_, b_, c_, _ in T}; En = {(str(a_), str(b_), str(c_)) for a_, b_, c_, _ in E_}   # в link_dlg_effect state/idx хранятся текстом
p("реплик с записью по тексту действия: %d | по link_dlg_effect: %d | общих: %d" % (len(Tn), len(En), len(Tn & En)))
if Tn ^ En: p("только в dlg_transitions: %s" % sorted(Tn - En)[:15]); p("только в link_dlg_effect: %s" % sorted(En - Tn)[:15]); p("→ если списки не пусты, побочные эффекты и журнал в таблицах выше неполны для этих реплик [I]")
p()
p("## 8. Открытые вопросы (автоматически) [I]")
rv = {k[3] for k in reads}; wv = allvals
oq = []
if rv - wv - {"0"}: oq.append("значения читаются, но ни один диалог их не ставит: %s (значение 0 не считаю: это начальное состояние; возможно, ставит скрипт или значение недостижимо) [?]" % sorted(rv - wv - {"0"}))
if wv - rv: oq.append("значения ставятся, но не читаются как точное значение: %s (могут читаться через GlobalGT/LT) [?]" % sorted(wv - rv))
if not states: oq.append("диалоги значение не ставят: нужно искать писателя в скриптах [?]")
nj = [val for (scope, val, fn), lst in states.items() if not any(d["js"] not in (None, "") for d in lst)]
if nj: oq.append("значения без записи журнала в той же реплике: %s [H: журнал может добавляться другим путём]" % sorted(set(nj)))
sc_all = {x[0] for x in sc}
if len(sc_all) > 1: oq.append("переменная используется в нескольких областях: %s [F]" % sorted(sc_all))
if rg and rg[0][0] != "ok": oq.append("статус реестра %s [F]" % rg[0][0])
oq.append("EE/IEex-компоненты, меняющие эти диалоги: не проверены [?]; проверка в игре не проводилась [?]")
for o in oq: p("- " + o)
txt = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt); print("записано", a.out)
else: print(txt)
