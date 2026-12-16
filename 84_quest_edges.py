#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""84_quest_edges.py v0.1 — индекс переменных и рёбер квестов по всем D/BAF экспорта (этап 2-3 плана v2).

Читает D (разбор dlg_sim.load) и BAF (регулярки писателей). Пишет в --out:
  var_index.csv      переменная; роль(W/R); ресурс; состояние; переход; op; значение; охрана на переменную
  quest_edge.csv     переменная; диалог; состояние; переход; реплика; to; охрана_на_переменную; прочие_охраны; журнал; награды; items (PartyHasItem/HasItem в охране); skill_g (CheckSkill*); take (TakePartyItem в DO) [v0.2]
  assumptions_auto.json  правила для 80_dlg_validate.py --assume-file ("ДИАЛОГ": ["V>=2 -> ntt>0", ...])
  report_84.md       сводка <= 3 КБ
Правило типа 1: если значения переменной V >= m достижимы только через записи самого диалога X (фикспойнт по писателям
других ресурсов с учётом охран на V), то V>=m => X уже начинался => ntt>0 [H: NumTimesTalkedTo растёт при старте диалога;
диалог привязан к одному существу; нет слепых писателей CRE/ARE/движка/Lua — проверить по var_domains.csv].
Правило типа 2: все записи A>=m в D содержат и SetGlobal(B,k); B пишется только положительными значениями => A>=m -> B>=min(B).
Запуск: py 84_quest_edges.py "<папка_D_и_BAF>" --out out_run [--domains var_domains.json]
"""
import argparse, csv, json, os, re, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlg_sim as d

SET = re.compile(r'\bSetGlobal\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*(-?\d+)\s*\)', re.I)
OPEN = re.compile(r'\b(IncrementGlobalOnce|IncrementGlobal|GlobalSetGlobal|GlobalAddGlobal|GlobalSubGlobal|GlobalBOrGlobal|GlobalShLGlobal|'
                  r'GlobalShRGlobal|GlobalXorGlobal|GlobalMaxGlobal|GlobalMinGlobal|SetGlobalRandom|BitGlobal|GlobalBAndGlobal|GlobalAndGlobal|'
                  r'GlobalOrGlobal)\(\s*"([^"]+)"\s*,\s*"([^"]+)"', re.I)
SETANY = re.compile(r'\bSetGlobal\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*([^)]*)\)', re.I)
IT_RE = re.compile(r"PartyHasItem|HasItem|NumItemsParty", re.I)   # v0.2: атомы-предметы в охране ребра
SKG_RE = re.compile(r"CheckSkill", re.I)                           # v0.2: проверки навыка в охране ребра
TAKE = re.compile(r"\b(TakePartyItem|TakePartyItemNum|TakePartyItemAll)\([^)]*\)", re.I)
REW = re.compile(r'\b(AddXpVar|AddexperienceParty|GiveGoldForce|GiveItemCreate|GiveItem|CreateItem|TakePartyGold)\([^)]*\)', re.I)

def key(n, s):
    return d.gkey(n, s)

def vguards(clauses, var):
    """охраны на переменную из клауз-одиночек: список (op, число)."""
    out = []
    for cl in clauses:
        if len(cl) != 1:
            continue
        neg, nm, ar = cl[0]
        a = ar.split(",")
        if len(a) < 3 or nm not in ("Global", "GlobalGT", "GlobalLT"):
            continue
        if key(d.q(a[0]), d.q(a[1])) != var:
            continue
        try:
            x = int(a[2])
        except ValueError:
            continue
        op = {"Global": "==", "GlobalGT": ">", "GlobalLT": "<"}[nm]
        if neg:
            op = {"==": "!=", ">": "<=", "<": ">="}[op]
        out.append((op, x))
    return out

OPS = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b, ">": lambda a, b: a > b, "<": lambda a, b: a < b,
       ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}

def gatoms(clauses):
    """все охраны-одиночки на Global/GlobalGT/GlobalLT как множество (var, op, x)."""
    out = set()
    for cl in clauses:
        if len(cl) != 1:
            continue
        neg, nm, ar = cl[0]
        a = ar.split(",")
        if len(a) < 3 or nm not in ("Global", "GlobalGT", "GlobalLT"):
            continue
        try:
            x = int(a[2])
        except ValueError:
            continue
        op = {"Global": "==", "GlobalGT": ">", "GlobalLT": "<"}[nm]
        if neg:
            op = {"==": "!=", ">": "<=", "<": ">="}[op]
        out.add((key(d.q(a[0]), d.q(a[1])), op, x))
    return out

def entry_guards(states, order, TTC, STC):
    """охраны, общие для всех путей входа в состояние (пересечение по входящим переходам, с учётом SetGlobal на пути)."""
    ent = {}
    for n in order:
        if states[n]["trig"].strip():
            ent[n] = set(gatoms(STC[n]))
    for _ in range(40):
        ch = False
        inc = {}
        for n in order:
            if n not in ent:
                continue
            for i, tr in enumerate(states[n]["trans"]):
                t = tr["target"]
                if not t or t[0] != "goto" or t[1] not in states:
                    continue
                g = set(ent[n]) | gatoms(TTC[n][i])
                for m in SET.finditer(tr["do"]):
                    v = key(m.group(1), m.group(2))
                    g = {x for x in g if x[0] != v}; g.add((v, "==", int(m.group(3))))
                for m in SETANY.finditer(tr["do"]):
                    if not re.fullmatch(r'\s*-?\d+\s*', m.group(3)):
                        v = key(m.group(1), m.group(2)); g = {x for x in g if x[0] != v}
                inc.setdefault(t[1], []).append(g)
        for t, lst in inc.items():
            if states[t]["trig"].strip():
                continue          # корень: охрана из его собственного триггера
            new = set.intersection(*lst) if lst else set()
            if ent.get(t) != new:
                ent[t] = new; ch = True
        if not ch:
            break
    return ent

def fmt(g):
    return " ".join("%s%d" % (o, x) for o, x in g)

def read(p):
    b = open(p, "rb").read()
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1251", "replace")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--out", default="out_84"); ap.add_argument("--domains", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    W = defaultdict(list)      # var -> [(res, kind, value, guards, block_vars)]
    OPENW = defaultdict(set)
    R = []                     # чтения
    edges = []
    nerr = 0
    for root, _, fs in os.walk(a.folder):
        for f in sorted(fs):
            low = f.lower(); res = os.path.splitext(f)[0].upper(); p = os.path.join(root, f)
            if low.endswith(".baf"):
                t = read(p)
                for m in SET.finditer(t):
                    W[key(m.group(1), m.group(2))].append((res + ".BAF", "baf", int(m.group(3)), [], {}))
                for m in OPEN.finditer(t):
                    OPENW[key(m.group(2), m.group(3))].add(res + ".BAF")
            elif low.endswith(".d"):
                try:
                    states, order, texts = d.load(p)
                except Exception as e:
                    nerr += 1; print("ошибка разбора", f, str(e)[:80]); continue
                raw = read(p)
                for m in OPEN.finditer(raw):
                    OPENW[key(m.group(2), m.group(3))].add(res)
                STC = {n: d.parse_trig(states[n]["trig"]) for n in order}
                TTC = {n: [d.parse_trig(tr["trig"]) for tr in states[n]["trans"]] for n in order}
                ENT = entry_guards(states, order, TTC, STC)
                for n in order:
                    st = states[n]; sc = d.parse_trig(st["trig"])
                    for cl in sc:
                        for neg, nm, ar in cl:
                            aa = ar.split(",")
                            if nm in ("Global", "GlobalGT", "GlobalLT") and len(aa) >= 3:
                                R.append((key(d.q(aa[0]), d.q(aa[1])), res, n, "root", ("!" if neg else "") + nm, aa[2]))
                    for i, tr in enumerate(st["trans"]):
                        tc = d.parse_trig(tr["trig"])
                        for cl in tc:
                            for neg, nm, ar in cl:
                                aa = ar.split(",")
                                if nm in ("Global", "GlobalGT", "GlobalLT") and len(aa) >= 3:
                                    R.append((key(d.q(aa[0]), d.q(aa[1])), res, n, i, ("!" if neg else "") + nm, aa[2]))
                        allcl = sc + tc
                        ent_n = ENT.get(n, set())
                        sets = [(key(m.group(1), m.group(2)), int(m.group(3))) for m in SET.finditer(tr["do"])]
                        bv = dict(sets)
                        for v, val in sets:
                            ga = set(ent_n) | gatoms(allcl)
                            g = [(o, x) for (vv, o, x) in ga if vv == v]
                            W[v].append((res, "d", val, g, bv))
                            other = []
                            for cl in allcl:
                                if len(cl) == 1 and cl[0][1] in ("Global", "GlobalGT", "GlobalLT"):
                                    aa = cl[0][2].split(",")
                                    if len(aa) >= 3 and key(d.q(aa[0]), d.q(aa[1])) != v:
                                        other.append(("!" if cl[0][0] else "") + "%s(%s)=%s" % (cl[0][1], d.q(aa[0]), aa[2]))
                            edges.append((v, res, n, i, tr["reply"], val, fmt(g), " & ".join(other)[:200], tr["journal"] or "",
                                          " ".join(m.group(0) for m in REW.finditer(tr["do"]))[:160],
                                          " & ".join(("!" if ng else "") + nm2 + "(" + ar2.replace('"', "").replace(" ", "") + ")" for cl2 in allcl for (ng, nm2, ar2) in cl2 if IT_RE.match(nm2))[:160],
                                          " & ".join(nm2 + "(" + ar2.replace('"', "").replace(" ", "") + ")" for cl2 in allcl for (ng, nm2, ar2) in cl2 if SKG_RE.match(nm2))[:160],
                                          " ".join(m.group(0).replace('"', "") for m in TAKE.finditer(tr["do"]))[:120]))
                        for m in SETANY.finditer(tr["do"]):
                            if not re.fullmatch(r'\s*-?\d+\s*', m.group(3)):
                                OPENW[key(m.group(1), m.group(2))].add(res)
    with open(os.path.join(a.out, "quest_edge.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow("var;dlg;state;trans;reply;to;guard_var;guard_other;journal;rewards;items;skill_g;take".split(";")); w.writerows(edges)
    with open(os.path.join(a.out, "var_index.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow("var;role;res;state;trans;op;value;guard_var".split(";"))
        for v, lst in W.items():
            for res, kind, val, g, bv in lst:
                w.writerow([v, "W", res, "", "", "set", val, fmt(g)])
        for v, res, n, i, op, val in R:
            w.writerow([v, "R", res, n, i, op, val, ""])
    # --- правила
    rules = defaultdict(list); skipped = 0
    OKN = re.compile(r'^[\w:]+$')
    for v, lst in W.items():
        if v in OPENW or not OKN.match(v):
            skipped += 1; continue
        dres = {x[0] for x in lst if x[1] == "d"}
        for X in sorted(dres):
            Rv = {0}; changed = True
            others = [x for x in lst if x[0] != X]
            while changed:
                changed = False
                for res, kind, val, g, bv in others:
                    if val in Rv:
                        continue
                    if kind == "baf" or not g or any(all(OPS[o](r, x) for o, x in g) for r in Rv):
                        Rv.add(val); changed = True
            NX = sorted({x[2] for x in lst if x[0] == X and x[2] not in Rv})
            if NX and NX[0] > max(Rv):
                rules[X].append("%s>=%d -> ntt>0" % (v, NX[0]))
    # тип 2: A>=m => B>=min(B)
    t2 = 0
    for A, lstA in W.items():
        if A in OPENW or not OKN.match(A) or any(x[1] == "baf" for x in lstA):
            continue
        for B in {b for x in lstA for b in x[4] if b != A}:
            if B in OPENW or B not in W or not OKN.match(B) or not OKN.match(A):
                continue
            vals = [x[2] for x in W[B]]
            if min(vals) <= 0:
                continue
            m = min(x[2] for x in lstA)
            if all(B in x[4] for x in lstA if x[2] >= m) and len({x[0] for x in lstA}) >= 1:
                for X in {x[0] for x in lstA}:
                    pass
                rules["*GLOBAL*"].append("%s>=%d -> %s>=%d" % (A, m, B, min(vals))); t2 += 1
    # правила типа 2 привязываем к диалогам, где читаются A или B (иначе бесполезны)
    readers = defaultdict(set)
    for v, res, n, i, op, val in R:
        readers[v].add(res)
    glob = rules.pop("*GLOBAL*", [])
    for rule in glob:
        A = rule.split(">=")[0]; B = rule.split("-> ")[1].split(">=")[0]
        for X in readers[A] | readers[B]:
            rules[X].append(rule)
    out = {k: sorted(set(v)) for k, v in sorted(rules.items())}
    json.dump(out, open(os.path.join(a.out, "assumptions_auto.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    multi = sorted(((len({x[0] for x in l}), v) for v, l in W.items()), reverse=True)[:10]
    rep = ["# 84_quest_edges: сводка", "Переменных с записями: %d; открытых писателей (пропущено правил): %d; ошибок разбора D: %d" % (len(W), skipped, nerr),
           "Рёбер quest_edge: %d; чтений: %d" % (len(edges), len(R)),
           "Правил автоправил: типа 1 (ntt) %d в %d диалогах; типа 2 (A=>B) %d" % (sum(1 for k in out for r in out[k] if "ntt" in r), len(out), t2),
           "Переменные с наибольшим числом ресурсов-писателей: " + ", ".join("%s(%d)" % (v, n) for n, v in multi),
           "Метки: правила [H]: NTT растёт при старте диалога; нет слепых писателей (CRE/ARE/движок/Lua); один диалог = одно существо."]
    open(os.path.join(a.out, "report_84.md"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep))

if __name__ == "__main__":
    main()
