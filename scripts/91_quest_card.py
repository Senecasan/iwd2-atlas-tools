# -*- coding: utf-8 -*-
"""91: карточка квеста (M6): где безопасно вставлять проверку навыка. Только чтение, ничего не меняет.
py 91_quest_card.py --var 60Key_Quest [--logic "C:\\Games\\IWD2_Atlas_Raw\\spec_export\\2_logic"] [--out out_run]
Вход: *.D из --logic (экспорт NI, только диалоги, где встречается переменная), out_run\\q84\\var_index.csv (необязательно), out_run\\are_actors.csv (необязательно).
Выход: out_run\\quest_card_<var>.md (<= 6 КБ) + консоль.
Для каждого диалога-участника:
  * корни, чьи триггеры читают переменную или NumberOfTimesTalkedTo, и признак «только первый разговор» (ntt0);
  * для каждого состояния с репликами по переменной: возможные значения переменной на входе (распространение по goto от корней
    с учётом Global/GlobalGT/GlobalLT и SetGlobal в DO) [H: приближение, EXTERN не прослеживается, прочие триггеры считаются свободными];
  * «соседние состояния»: состояния с теми же strref реплик (сюда же нужно вставлять правку);
  * локации NPC: are_actors.csv (ARE; слой; имя; CRE; диалог).
Метки: [F] данные файла, [H] приближение."""
import os, re, sys, csv, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlg_sim as d

def rd(p):
    if not os.path.isfile(p): return []
    with open(p, encoding="utf-8-sig", newline="") as fh: return list(csv.reader(fh, delimiter=";"))

SET = re.compile(r'SetGlobal\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*(-?\d+)\s*\)', re.I)

def var_filter(clauses, var, dom):
    """Сужает множество значений dom по клаузам (И); клауза с чужими атомами не сужает."""
    cur = set(dom)
    for cl in clauses:
        vals, ok = set(), True
        for neg, nm, ar in cl:
            aa = ar.split(",")
            if nm in ("Global", "GlobalGT", "GlobalLT") and len(aa) >= 3 and d.q(aa[0]).upper() == var and d.q(aa[1]).upper() == "GLOBAL":
                try: n = int(aa[2])
                except ValueError: ok = False; break
                s = {x for x in dom if (x == n if nm == "Global" else x > n if nm == "GlobalGT" else x < n)}
                vals |= (set(dom) - s) if neg else s
            else:
                ok = False; break
        if ok and vals is not None and any((nm in ("Global", "GlobalGT", "GlobalLT")) for cl2 in [cl] for neg, nm, ar in cl2):
            cur &= vals
    return cur

def mentions(trig, var):
    return re.search(r'"%s"' % re.escape(var), trig, re.I) is not None

def analyze(path, var):
    states, order, texts = d.load(path)
    allv = [int(x) for st in states.values() for tr in st["trans"] for x in re.findall(r'"%s"\s*,\s*"GLOBAL"\s*,\s*(-?\d+)' % re.escape(var), tr["trig"] + " " + tr["do"], re.I)]
    allv += [int(x) for st in states.values() for x in re.findall(r'"%s"\s*,\s*"GLOBAL"\s*,\s*(-?\d+)' % re.escape(var), st["trig"], re.I)]
    if not allv and not any(mentions(st["trig"], var) or any(mentions(t["trig"] + t["do"], var) for t in st["trans"]) for st in states.values()):
        return None
    dom = list(range(0, (max(allv) if allv else 0) + 2))
    roots = sorted([n for n in order if states[n]["trig"].strip()], key=lambda n: (states[n]["weight"] if states[n]["weight"] is not None else 0, order.index(n)))
    entry = {}   # state -> (values set, roots set)
    q = collections.deque()
    for r in roots:
        v = var_filter(d.parse_trig(states[r]["trig"]), var.upper(), dom)
        if v: q.append((r, v, r))
    seen = collections.defaultdict(lambda: [set(), set()])
    steps = 0
    while q and steps < 20000:
        steps += 1
        n, v, rt = q.popleft()
        if n not in states: continue
        s = seen[n]
        if v <= s[0] and rt in s[1]: continue
        s[0] |= v; s[1].add(rt)
        for tr in states[n]["trans"]:
            v2 = var_filter(d.parse_trig(tr["trig"]), var.upper(), sorted(v))
            if not v2: continue
            for m in SET.finditer(tr["do"]):
                if m.group(1).upper() == var.upper() and m.group(2).upper() == "GLOBAL": v2 = {int(m.group(3))}
            t = tr["target"]
            if t and t[0] == "goto": q.append((t[1], set(v2), rt))
    # состояния, где есть реплики по переменной
    rel = []
    for n in order:
        st = states[n]
        hit = [(i, tr) for i, tr in enumerate(st["trans"]) if mentions(tr["trig"], var) or mentions(tr["do"], var)]
        if hit or mentions(st["trig"], var): rel.append((n, hit))
    by_reply = collections.defaultdict(set)
    for n in order:
        for tr in states[n]["trans"]:
            if tr["reply"] is not None: by_reply[tr["reply"]].add(n)
    inbound = set()
    for n in order:
        for tr in states[n]["trans"]:
            if tr["target"] and tr["target"][0] == "goto": inbound.add(tr["target"][1])
    ext_in = {n for n in order if n not in inbound and n not in roots}   # сироты: вход, вероятно, через EXTERN из другого диалога [H]
    return states, order, roots, seen, rel, by_reply, dom, ext_in

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--var", required=True); ap.add_argument("--logic", default=r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"); ap.add_argument("--out", default="out_run"); a = ap.parse_args()
    var = a.var; os.makedirs(a.out, exist_ok=True)
    actors = rd(os.path.join(a.out, "are_actors.csv"))
    act_by_dlg = collections.defaultdict(list)
    for r in actors:
        if len(r) >= 5: act_by_dlg[r[4].upper()].append(r)
    others = collections.defaultdict(set)   # ресурсы-не-диалоги (BAF и т.п.) из var_index
    for r in rd(os.path.join(a.out, "q84", "var_index.csv"))[1:]:
        if r and r[0].upper() == var.upper(): others[r[2].upper()].add(r[1])
    L = ["# Карточка квеста %s (91_quest_card) [H: приближение, EXTERN не прослеживается]" % var, ""]
    found = 0
    for fn in sorted(os.listdir(a.logic)):
        if not fn.upper().endswith(".D"): continue
        p = os.path.join(a.logic, fn)
        try:
            if var.lower() not in open(p, encoding="utf-8", errors="replace").read().lower() and var.lower() not in open(p, encoding="cp1251", errors="replace").read().lower(): continue
            res = analyze(p, var)
        except Exception as e:
            L.append("## %s: ошибка разбора (%s)" % (fn, e)); continue
        if not res: continue
        found += 1
        states, order, roots, seen, rel, by_reply, dom, ext_in = res
        name = os.path.splitext(fn)[0].upper()
        L.append("## %s (значения переменной в файле: %s)" % (name, ",".join(map(str, dom))))
        loc = act_by_dlg.get(name, [])
        L.append("Локации: " + ("; ".join("%s/%s/%s(CRE %s)" % (r[0], r[1], r[2], r[3]) for r in loc[:6]) if loc else "нет в are_actors.csv [?]"))
        rr = []
        for r in roots:
            t = " ".join(states[r]["trig"].split())
            if mentions(t, var) or "NumberOfTimesTalkedTo" in t or "CurrentAreaIs" in t: rr.append("s%d: %s" % (r, t[:90]))
        L.append("Корни: " + (" | ".join(rr[:6]) if rr else "(корни без упоминания переменной/ntt/области)"))
        L.append("")
        L.append("| состояние | значения var на входе | корни входа | реплики по var | пишет var (журнал) | соседние состояния |")
        L.append("|---|---|---|---|---|---|")
        for n, hit in rel:
            s = seen.get(n)
            vals = ",".join(map(str, sorted(s[0]))) if s else ("вход извне (сирота, EXTERN?) [H]" if n in ext_in or any(x in ext_in for x in []) else "недостижимо из корней [H]")
            rts = ",".join("s%d" % x for x in sorted(s[1])) if s else "-"
            if s and all("NumberOfTimesTalkedTo(0)" in states[x]["trig"] for x in s[1]): rts += " (ntt0: только первый разговор)"
            rp = ",".join(("#%s" % tr["reply"]) for i, tr in hit if tr["reply"] is not None)[:70] or "-"
            wr = []
            for i, tr in hit:
                for m in SET.finditer(tr["do"]):
                    if m.group(1).upper() == var.upper(): wr.append("=%s%s" % (m.group(3), ("(J%s)" % tr["journal"]) if tr["journal"] else ""))
            wrs = ",".join(sorted(set(wr)))[:50] or "-"
            sib = set()
            for i, tr in hit:
                if tr["reply"] is not None: sib |= by_reply[tr["reply"]]
            sib.discard(n)
            L.append("| s%d | %s | %s | %s | %s | %s |" % (n, vals, rts[:60], rp, wrs, ",".join("s%d" % x for x in sorted(sib)) or "-"))
        L.append("")
        grp = collections.defaultdict(list)
        for n in order:
            if n in seen and n not in [r[0] for r in rel]: grp[tuple(sorted(seen[n][0]))].append("s%d" % n)
        if grp:
            L.append("Прочие достижимые состояния по значению var на входе: " + "; ".join("{%s}: %s" % (",".join(map(str, k)), ",".join(v)) for k, v in sorted(grp.items(), key=lambda kv: len(kv[0])))[:900])
            L.append("")
    if others:
        L.append("Прочие участники (var_index): " + ", ".join("%s(%s)" % (k, "".join(sorted(v))) for k, v in sorted(others.items()) if not any(k == os.path.splitext(f)[0].upper() for f in os.listdir(a.logic) if f.upper().endswith(".D")))[:600])
    if not found: L.append("Диалоги с переменной не найдены в %s [?]" % a.logic)
    t = "\n".join(L)[:6000]
    open(os.path.join(a.out, "quest_card_%s.md" % re.sub(r"\W", "_", var)), "w", encoding="utf-8").write(t)
    print(t)
if __name__ == "__main__": main()
