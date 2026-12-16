#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dlg_sim.py v0.14 (sticky-значения учитываются в EXCL_PAIRS: паладин и зло) / v0.13 (relax: sticky race/stat/gender/align/skill + свободные атомы по реплике; v0.12 → dlg_sim_v012.bak)
dlg_sim.py v0.12 — эмулятор диалога IWD2 по D-файлу WeiDU (без игры).

Что делает:
  --report   (по умолчанию) перебирает все комбинации отслеживаемых переменных,
             проходит граф диалога и ищет: тупики («NO VALID REPLIES»), никогда
             не показываемые реплики, недостижимые состояния.
  --sim      прогон одного сценария: --env "Reig_Quest=1,Told_Reig=1,party6=1" --pick 20823,20887
  --calibrate  сверка с наблюдениями из игры (только для файла «после v0.1»).
Допущения (метки [H], сверять с игрой):
  * выбор корня: состояния с триггером, по возрастанию WEIGHT, первое с истинным триггером;
  * реплика видна, если её триггер истинен; нет видимых реплик и нет автоперехода = тупик;
  * Global(...) считается GLOBAL, ntt = NumberOfTimesTalkedTo (0/1), party6 = NumInParty(6),
    hp3 = HPGT(Myself,3), item:RESREF = PartyHasItem; прочие триггеры «свободные»:
    в отчёте перебираются оба значения, в --sim по умолчанию ложь;
  * EXTERN в другой диалог считается концом (содержимое чужого диалога не моделируется).
"""
import re, sys, argparse, itertools, time
from collections import deque

sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------- разбор D
def apply_mods(raw, modpath):
    """Подмешивает EXTEND_BOTTOM / EXTEND_TOP #0 из D-файла мода (только эти формы) в текст D."""
    mod = open(modpath, encoding="utf-8", errors="replace").read()
    mod = re.sub(r'/\*.*?\*/', '', mod, flags=re.S); mod = re.sub(r'//[^\n]*', '', mod)
    for m in re.finditer(r'EXTEND_(BOTTOM|TOP)\s+~?\w+~?\s+(\d+)(?:\s+#(\d+))?\s*(.*?)\nEND\b', mod, re.S):
        kind, st, idx, body = m.group(1), m.group(2), m.group(3), m.group(4)
        sm = re.search(r'THEN\s+BEGIN\s+%s\b' % st, raw)
        if not sm:
            raise ValueError("в D нет состояния %s для EXTEND" % st)
        if kind == "BOTTOM":
            j = raw.index("\nEND", sm.end())
        else:
            if idx not in (None, "0"):
                raise ValueError("EXTEND_TOP с индексом >0 не поддержан")
            sy = re.compile(r'SAY\s+#\d+\s*(?:/\*.*?\*/)?', re.S).search(raw, sm.end())
            j = sy.end()
        raw = raw[:j] + "\n" + body + raw[j:]
    return raw

def load(path, patch_s19=False, mods=()):
    bts = open(path, "rb").read()
    try:
        raw = bts.decode("utf-8")
    except UnicodeDecodeError:
        raw = bts.decode("cp1251", errors="replace")  # экспорт NI русской сборки может быть в cp1251
    for mp in mods:
        raw = apply_mods(raw, mp)
    if patch_s19:
        i = raw.index("BEGIN 19")
        j = raw.index("\nEND", i)
        raw = raw[:j] + '\n  IF ~  Global("Told_Reig","GLOBAL",1)\n~ THEN REPLY #20887 EXIT' + raw[j:]
    texts = {}
    for m in re.finditer(r'(?:SAY|REPLY)\s+#(\d+)\s*/\*\s*~(.*?)~\s*\*/', raw, re.S):
        texts[int(m.group(1))] = " ".join(m.group(2).split())
    s = re.sub(r'/\*.*?\*/', '', raw, flags=re.S)
    s = re.sub(r'//[^\n]*', '', s)
    STATE = re.compile(r'IF\s+(?:WEIGHT\s+#(-?\d+)\s+)?~(.*?)~\s*THEN\s+BEGIN\s+(\d+)\s*', re.S)
    TRANS = re.compile(r'IF\s+~(.*?)~\s*THEN\s*', re.S)
    states, order, i = {}, [], 0
    while True:
        m = STATE.search(s, i)
        if not m:
            break
        pos = m.end(); num = int(m.group(3))
        st = {"num": num, "weight": int(m.group(1)) if m.group(1) is not None else None,
              "trig": m.group(2), "trans": [], "say": None}
        while True:
            while s[pos:pos + 1].isspace():
                pos += 1
            if s.startswith("END", pos):
                pos += 3
                break
            m2 = re.compile(r'SAY\s+#(\d+)').match(s, pos)
            if m2:
                st["say"] = int(m2.group(1)); pos = m2.end(); continue
            m3 = TRANS.match(s, pos)
            if not m3:
                raise ValueError("не разобрано около: %r (состояние %d)" % (s[pos:pos + 80], num))
            pos = m3.end()
            tr = {"trig": m3.group(1), "reply": None, "do": "", "journal": None, "target": None}
            while True:
                while s[pos:pos + 1].isspace():
                    pos += 1
                mm = re.compile(r'REPLY\s+(?:#(\d+)|@(\d+))').match(s, pos)
                if mm: tr["reply"] = int(mm.group(1)) if mm.group(1) else "@"+mm.group(2); pos = mm.end(); continue
                mm = re.compile(r'DO\s+~(.*?)~', re.S).match(s, pos)
                if mm: tr["do"] = mm.group(1); pos = mm.end(); continue
                mm = re.compile(r'JOURNAL\s+#(\d+)').match(s, pos)
                if mm: tr["journal"] = int(mm.group(1)); pos = mm.end(); continue
                mm = re.compile(r'GOTO\s+(\d+)').match(s, pos)
                if mm: tr["target"] = ("goto", int(mm.group(1))); pos = mm.end(); break
                if s.startswith("EXIT", pos): tr["target"] = ("exit",); pos += 4; break
                mm = re.compile(r'EXTERN\s+~(\w+)~\s+(\d+)').match(s, pos)
                if mm: tr["target"] = ("extern", mm.group(1), int(mm.group(2))); pos = mm.end(); break
                raise ValueError("нет цели перехода около: %r (состояние %d)" % (s[pos:pos + 80], num))
            st["trans"].append(tr)
        states[num] = st; order.append(num); i = pos
    return states, order, texts


# ---------------------------------------------------------------- триггеры
ATOM = re.compile(r'(!?)\s*(\w+)\s*\(([^)]*)\)')

def parse_trig(t):
    atoms = [(m.group(1) == "!", m.group(2), m.group(3).replace(" ", "")) for m in ATOM.finditer(t)]
    clauses, i = [], 0
    while i < len(atoms):
        neg, name, args = atoms[i]
        if name == "Or" and not neg:
            n = int(args); clauses.append(atoms[i + 1:i + 1 + n]); i += 1 + n
        elif name == "Or" and neg:  # !Or(n) в экспорте NI: НЕ (a1 ИЛИ ... an) = И отрицаний [H: семантика сверена по виду 11VALIN/53OINCHA]
            n = int(args)
            for (ng, nm2, ar2) in atoms[i + 1:i + 1 + n]:
                clauses.append([(not ng, nm2, ar2)])
            i += 1 + n
        else:
            clauses.append([atoms[i]]); i += 1
    return clauses  # AND по клаузам, внутри клаузы OR

def q(x):
    return x.strip('"')

INTERNAL = {"ntt", "hp3", "nparty", "difflevel", "gold", "pnum"}
DOMS = {}   # ключ -> закрытое множество значений (из 81_var_domains.py), v0.11

STABLE = ("race:", "subrace:", "gender:", "align:", "stat:", "skill:")   # v0.13: атомы протагониста, стабильные в пределах диалога [H]
def stable(k):
    return k.startswith(STABLE)

def nk(k):
    """Нормализация имени переменной: верхний регистр [H: движок не различает регистр]; внутренние ключи не трогаем."""
    return k if (":" in k or k in INTERNAL) else k.upper()

def gkey(name, scope):
    """Ключ переменной: GLOBAL — имя; другие области — ОБЛАСТЬ:имя; имена в верхнем регистре (v0.11)."""
    sc = q(scope).upper()
    return q(name).upper() if sc == "GLOBAL" else "%s:%s" % (sc, q(name).upper())

def load_domains(path):
    import json
    global DOMS
    DOMS = {k: v["values"] for k, v in json.load(open(path, encoding="utf-8")).items() if v.get("closed")}

import zlib
ALIGN = {n: i + 1 for i, n in enumerate(["LAWFUL_GOOD", "LAWFUL_NEUTRAL", "LAWFUL_EVIL", "NEUTRAL_GOOD", "NEUTRAL", "NEUTRAL_EVIL", "CHAOTIC_GOOD", "CHAOTIC_NEUTRAL", "CHAOTIC_EVIL"])}

def EXCL_PAIRS(fr):
    """Свободные атомы, которые не бывают истинны одновременно [H]:
    Paladin и Monk (оба lawful); Paladin и Alignment(X,3) (зло: паладин не бывает злым);
    Alignment(X,1/2/3) попарно (маски good/neutral/evil — значения сверить с ALIGNMNT.IDS)."""
    out = []
    for o in {k.split(":")[1] for k in fr if k.startswith("class:")}:
        a, b = "class:%s:PALADIN" % o, "class:%s:MONK" % o
        if a in fr and b in fr:
            out.append((a, b))
    al = [k for k in fr if k.startswith("Alignment(")]
    def av(k):
        m = re.match(r"Alignment\(([^,]+),(\d+)\)$", k)
        return (m.group(1), int(m.group(2))) if m else None
    for i, a in enumerate(al):
        for b in al[i + 1:]:
            x, y = av(a), av(b)
            if x and y and x[0] == y[0] and x[1] != y[1] and {x[1], y[1]} <= {1, 2, 3}:
                out.append((a, b))
        x = av(a)
        if x and x[1] == 3 and "class:%s:PALADIN" % x[0] in fr:
            out.append((a, "class:%s:PALADIN" % x[0]))
    return out

def ext(name, args):
    """Конечные/числовые атомы v0.6: -> (ключ, операция, значение, значения домена) или None.
    Гипотезы [H]: RandomNum(n,k) — общий бросок на состояние; CheckSkillGT/LT сравнивают значение навыка с числом."""
    a = args.split(",")
    n = name.lower()
    try:
        if n == "gender" and len(a) == 2:
            g = {"MALE": 1, "FEMALE": 2}.get(a[1].upper()); g = g if g else int(a[1])
            return ("gender:" + a[0].upper(), "==", g, [1, 2])
        if n == "randomnum" and len(a) == 2:
            return ("rand:" + a[0], "==", int(a[1]), list(range(1, int(a[0]) + 1)))
        if n in ("checkskill", "checkskillgt", "checkskilllt") and len(a) == 3:
            v = int(a[1]); op = {"checkskill": "==", "checkskillgt": ">", "checkskilllt": "<"}[n]
            return ("skill:%s:%s" % (a[0].upper(), a[2].upper()), op, v, [x for x in (v - 1, v, v + 1) if x >= 0])
        if n in ("partygold", "partygoldgt", "partygoldlt") and len(a) == 1:
            v = int(a[0]); op = {"partygold": "==", "partygoldgt": ">", "partygoldlt": "<"}[n]
            return ("gold", op, v, [x for x in (v - 1, v, v + 1) if x >= 0])
        if n in ("numinparty", "numinpartygt", "numinpartylt") and len(a) == 1:
            v = int(a[0]); op = {"numinparty": "==", "numinpartygt": ">", "numinpartylt": "<"}[n]
            return ("nparty", op, v, list(range(1, 7)))
        if n == "openstate" and len(a) == 2 and a[1].upper() in ("TRUE", "FALSE"):
            return ("open:" + a[0].strip('"').upper(), "==", 1 if a[1].upper() == "TRUE" else 0, [0, 1])
        if n == "checkareadifflevel" and len(a) == 1:
            return ("difflevel", "==", int(a[0]), [1, 2, 3])  # [H]: домен 1..3 по охвату триггеров 41LYSAR
        if n == "isplayernumber" and len(a) == 2:
            return ("pnum", "==", int(a[1]), list(range(1, 7)))
        if n == "alignment" and len(a) == 2 and a[1].upper() in ALIGN:
            return ("align:" + a[0].upper(), "==", ALIGN[a[1].upper()], list(range(1, 10)))
        if n in ("race", "subrace") and len(a) == 2:
            c = zlib.crc32(a[1].upper().encode()) & 0xffff or 1
            return ("%s:%s" % (n, a[0].upper()), "==", c, [0, c])
        if n in ("numtimestalkedto", "numberoftimestalkedto", "numtimestalkedtogt", "numberoftimestalkedtogt",
                 "numtimestalkedtolt", "numberoftimestalkedtolt") and len(a) == 1:
            v = int(a[0]); op = ">" if n.endswith("gt") else ("<" if n.endswith("lt") else "==")
            return ("ntt", op, v, sorted(x for x in {0, 1, v - 1, v, v + 1} if x >= 0))
    except (ValueError, KeyError):
        return None
    return None

def ext_val(e, env):
    key, op, v, _ = e
    x = env.get(key, 0)
    return x == v if op == "==" else (x > v if op == ">" else x < v)

def atom_kind(name, args):
    if name in ("True", "False"):
        return ("c", name)
    e = ext(name, args)
    if e:
        return ("t", e[0])
    if name in ("CheckStatGT", "CheckStatLT", "CheckStat") and len(args.split(",")) == 3:
        o, v, st = args.split(",")
        return ("t", "stat:%s:%s" % (o, st.upper()))
    if name in ("Class", "ClassEx") and len(args.split(",")) == 2:
        o, c = args.split(",")
        return ("f", "class:%s:%s" % (o, c.upper()))  # Class(X)=ClassEx(X) для одиночных классов [H: форум G3, не IESDP]
    """('t', ключ) — отслеживаемая; ('f', ключ) — свободная."""
    a = args.split(",")
    if name in ("Global", "GlobalGT", "GlobalLT") and len(a) == 3:
        return ("t", gkey(a[0], a[1]))
    if name == "PartyHasItem":
        return ("t", "item:" + q(a[0]).upper())
    if name == "HPGT" and a[0] == "Myself" and a[1] == "3":
        return ("t", "hp3")
    return ("f", name + "(" + args + ")")

def atom_val(neg, name, args, env, assign):
    a = args.split(","); kind, key = atom_kind(name, args)
    e = ext(name, args)
    if kind == "c":
        v = (name == "True")
    elif e:
        v = ext_val(e, env)
    elif kind == "f":
        v = assign.get(key, False)
    elif name == "Global":
        v = env.get(key, 0) == int(a[2])
    elif name == "GlobalGT":
        v = env.get(key, 0) > int(a[2])
    elif name == "GlobalLT":
        v = env.get(key, 0) < int(a[2])
    elif name == "CheckStatGT":
        v = env.get(key, 0) > int(a[1])
    elif name == "CheckStatLT":
        v = env.get(key, 0) < int(a[1])
    elif name == "CheckStat":
        v = env.get(key, 0) == int(a[1])
    else:
        v = bool(env.get(key, 0))
    return (not v) if neg else v

def trig_val(clauses, env, assign):
    return all(any(atom_val(n, nm, ar, env, assign) for n, nm, ar in cl) for cl in clauses)

def trig_vars(clauses):
    t, f = set(), set()
    for cl in clauses:
        for n, nm, ar in cl:
            k, key = atom_kind(nm, ar)
            if k == "c": continue
            (t if k == "t" else f).add(key)
    return t, f


# ---------------------------------------------------------------- действия
def apply_do(do, env, log):
    env = dict(env)
    for line in [x.strip() for x in do.split("\n") if x.strip()]:
        m = re.match(r'SetGlobal\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*(-?\d+)\s*\)', line, re.I)
        if m:
            env[gkey(m.group(1), m.group(2))] = int(m.group(3)); log.append(line); continue
        m = re.match(r'TakePartyItemNum\(\s*"([^"]+)"\s*,\s*\d+\s*\)', line, re.I)
        if m:
            env["item:" + m.group(1).upper()] = 0; log.append(line); continue
        log.append(line)  # прочие действия только записываем
    return env


# ---------------------------------------------------------------- модель
class Model:
    def __init__(self, states, order, texts):
        self.S, self.order, self.texts = states, order, texts
        self.T = {n: parse_trig(st["trig"]) for n, st in states.items()}
        self.TT = {n: [parse_trig(tr["trig"]) for tr in st["trans"]] for n, st in states.items()}
        self.roots = sorted([n for n in order if states[n]["trig"].strip()],
                            key=lambda n: (states[n]["weight"] if states[n]["weight"] is not None else 0, order.index(n)))
        self.rel, self.free = {}, {}
        for n in states:
            t, f = set(), set()
            for cl in self.TT[n]:
                a, b = trig_vars(cl); t |= a; f |= b
            self.rel[n], self.free[n] = sorted(t), sorted(f)
        self.cache = {}
        self.relax = False
        self.deadline = None
        self.approx = set()

    def outcomes(self, n, env):
        """список (shown, assign) где assign — кортеж (атом, bool) по свободным триггерам состояния,
        согласованный с уже принятыми решениями (env['f:<атом>'])."""
        fr = self.free[n]
        dec = tuple(env.get("f:" + k) for k in fr)
        key = (n, tuple(env.get(v, 0) for v in self.rel[n]), dec)
        if key in self.cache:
            return self.cache[key]
        if len(fr) > 16 and not self.relax:
            raise RuntimeError("слишком много свободных триггеров в состоянии %d" % n)
        res, seen = [], set()
        if len(fr) > 16:
            # приближение: все ложны, все истинны (с учётом исключений), по одному переходу «истинным»
            self.approx.add(n)
            cands = [tuple(False for _ in fr), tuple(True for _ in fr)]
            for cl in self.TT[n]:
                on = {a for neg, nm, ar in cl for a in [None] if False}
                names = set()
                for neg, nm, ar in cl:
                    k, key = atom_kind(nm, ar)
                    if k == "f":
                        names.add(key)
                cands.append(tuple((f in names) for f in fr))
            itr = cands
        else:
            itr = itertools.product([False, True], repeat=len(fr))
        for vals in itr:
            if any(d is not None and bool(d) != v for d, v in zip(dec, vals)):
                continue
            assign = dict(zip(fr, vals))
            if any(assign.get(a) and assign.get(b) for a, b in EXCL_PAIRS(fr)):
                continue
            valid = [i for i, cl in enumerate(self.TT[n]) if trig_val(cl, env, assign)]
            replies = [i for i in valid if self.S[n]["trans"][i]["reply"] is not None]
            autos = [i for i in valid if self.S[n]["trans"][i]["reply"] is None]
            shown = tuple(replies) if replies else ((autos[0],) if autos else ())
            item = (shown, tuple(assign.items()))
            if item not in seen:
                seen.add(item); res.append(item)
        self.cache[key] = res
        return res

    def outcomes_rel(self, n, env, Dfn, cap=3000):
        """Режим relax (v0.10): вместо перебора всех наборов истинных переходов считается
        (а) какие переходы могут быть показаны хотя бы в одном исходе (выполнимость условий внутри состояния),
        (б) возможен ли исход «ни один переход не истинен» (тупик).
        env — конкретные (пишущиеся диалогом) переменные; остальные читаемые переменные и свободные триггеры — множества
        допустимых значений с проверкой непротиворечивости. Возврат как у outcomes(): [((), ())] если возможен тупик,
        плюс ((i, ...), ()) с объединением показываемых переходов."""
        rv = self.rel[n]
        key = (n, "rel", tuple((v, env[v]) for v in rv if v in env), tuple(env.get("f:" + a) for a in self.free[n]))
        if key in self.cache:
            return self.cache[key]
        trs = self.TT[n]; k = len(trs)
        FULL = {}
        def full(var):
            r = FULL.get(var)
            if r is None:
                r = FULL[var] = frozenset([0, 1]) if var.startswith("f:") else frozenset(Dfn(var))
            return r
        def lit(neg, nm, ar):
            kind, key2 = atom_kind(nm, ar)
            if kind == "c":
                return bool((nm == "True") != neg)
            if kind == "f":
                var = "f:" + key2
                if var in env:   # v0.13: решение по свободному атому принято на пути (sticky)
                    return atom_val(neg, nm, ar, {}, {key2: bool(env[var])})
                return (var, frozenset(x for x in (0, 1) if atom_val(neg, nm, ar, {}, {key2: bool(x)})))
            if key2 in env:
                return atom_val(neg, nm, ar, env, {})
            return (key2, frozenset(x for x in Dfn(key2) if atom_val(neg, nm, ar, {key2: x}, {})))
        pre = [[[lit(*a) for a in clause] for clause in cl] for cl in trs]
        excl = [("f:" + a, "f:" + b) for a, b in EXCL_PAIRS(self.free[n])]
        def status(clause, C):
            anyT, allF = False, True
            for l in clause:
                if isinstance(l, bool):
                    if l: anyT = True
                    continue
                var, st = l
                cur = C.get(var) or full(var)
                if cur <= st: anyT = True
                if cur & st: allF = False
            return "T" if anyT else ("F" if allF else "U")
        def inter(C, var, st):
            cur = C.get(var) or full(var); new = cur & st
            if not new: return None
            C2 = dict(C); C2[var] = new; return C2
        def feasible(wants):
            """wants: [(индекс перехода, нужно ли чтобы он был истинен)]"""
            C0 = {"f:" + a_: frozenset([int(env["f:" + a_])]) for a_ in self.free[n] if ("f:" + a_) in env}   # v0.14: sticky-решения участвуют в проверке несовместимых пар
            stack = [(0, C0)]; budget = cap
            while stack:
                i, C = stack.pop()
                budget -= 1
                if budget < 0:
                    self.approx.add(n); return True   # неизвестно — считаем возможным (надмножество)
                if i == len(wants):
                    if any((C.get(a) or full(a)) == {1} and (C.get(b) or full(b)) == {1} for a, b in excl):
                        continue
                    return True
                t, want = wants[i]
                sts = [status(c, C) for c in pre[t]]
                if want:
                    if "F" in sts: continue
                    und = [c for c, s_ in zip(pre[t], sts) if s_ == "U"]
                    for pick in itertools.product(*[[l for l in c if isinstance(l, tuple)] for c in und]):
                        C2 = C
                        for var, st in pick:
                            C2 = inter(C2, var, st)
                            if C2 is None: break
                        if C2 is not None:
                            stack.append((i + 1, C2))
                else:
                    if "F" in sts:
                        stack.append((i + 1, C)); continue
                    for c, s_ in zip(pre[t], sts):
                        if s_ != "U": continue
                        C2 = C
                        for l in c:
                            if isinstance(l, tuple):
                                C2 = inter(C2, l[0], full(l[0]) - l[1])
                                if C2 is None: break
                        if C2 is not None:
                            stack.append((i + 1, C2))
                    # clause уже «T» не может быть ложным; если все clause «T» — ветка невозможна
            return False
        reps = [j for j in range(k) if self.S[n]["trans"][j]["reply"] is not None]
        autos = [j for j in range(k) if self.S[n]["trans"][j]["reply"] is None]
        union = []
        for j in reps:
            if feasible([(j, True)]): union.append(j)
        for idx, j in enumerate(autos):
            if feasible([(j, True)] + [(r, False) for r in reps] + [(a, False) for a in autos[:idx]]):
                union.append(j)
        out = []
        if feasible([(j, False) for j in range(k)]):
            out.append(((), ()))
        if union:
            out.append((tuple(sorted(union)), ()))
        if not out:
            out.append(((), ()))
        self.cache[key] = out
        return out

    def pick_roots(self, env):
        cands = []
        for n in self.roots:
            f = trig_vars(self.T[n])[1]
            if not f:
                if trig_val(self.T[n], env, {}):
                    cands.append(n); return cands
            else:
                # v0.12: клауза точно ложна, если все её атомы известны и ложны;
                # свободные атомы считаются «возможно истинными»
                dead = False
                for cl in self.T[n]:
                    if all(atom_kind(nm, ar)[0] != "f" and not atom_val(ng, nm, ar, env, {})
                           for ng, nm, ar in cl):
                        dead = True; break
                if not dead:
                    cands.append(n)  # возможно (свободный триггер)
        return cands

    def domains(self, fix):
        vals, items = {}, set()
        for n, st in self.S.items():
            cl_all = [self.T[n]] + self.TT[n]
            for cls in cl_all:
                for cl in cls:
                    for neg, nm, ar in cl:
                        k, key = atom_kind(nm, ar)
                        if k == "t" and key.startswith("item:"):
                            items.add(key)
                        elif k == "t" and nm in ("Global", "GlobalGT", "GlobalLT"):
                            vals.setdefault(key, {0}).add(int(ar.split(",")[2]))
                            if nm == "GlobalGT": vals[key].add(int(ar.split(",")[2]) + 1)
            for tr in st["trans"]:
                for m in re.finditer(r'SetGlobal\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*(-?\d+)\s*\)', tr["do"], re.I):
                    vals.setdefault(gkey(m.group(1), m.group(2)), {0}).add(int(m.group(3)))
        for k in list(vals):
            if len(vals[k]) == 1:
                vals[k].add(max(vals[k]) + 1)  # сравнивается только с одним числом — добавляем «любое другое»
        stat = {}
        for n, st in self.S.items():
            for cls in [self.T[n]] + self.TT[n]:
                for cl in cls:
                    for neg, nm, ar in cl:
                        if nm in ("CheckStatGT", "CheckStatLT", "CheckStat"):
                            o, v, sn = ar.split(","); key = "stat:%s:%s" % (o, sn.upper()); v = int(v)
                            stat.setdefault(key, set()).update({v - 1, v, v + 1})
        dom = {k: sorted(v) for k, v in vals.items()}
        for k, v in stat.items():
            dom[k] = sorted(v)
        for it in items:
            dom[it] = [0, 1]
        extd = {}
        for n, st in self.S.items():
            for cls in [self.T[n]] + self.TT[n]:
                for cl in cls:
                    for neg, nm, ar in cl:
                        e = ext(nm, ar)
                        if e:
                            extd.setdefault(e[0], set()).update(e[3])
        for k, v in extd.items():
            dom[k] = sorted(v)
        dom.setdefault("ntt", [0, 1]); dom.setdefault("hp3", [0, 1]); dom.setdefault("nparty", list(range(1, 7)))
        for k, vs in DOMS.items():
            if k in dom:
                dom[k] = sorted(set(vs) | {0})
        for k, v in fix.items():
            if k in dom: dom[k] = [v]
        return dom


# ---------------------------------------------------------------- отчёт
def parse_assume(txt):
    """'A>0 & B=1 -> C>=2' (импликация): отсекает недостижимые начальные окружения."""
    lhs, rhs = [x.strip() for x in txt.split("->")]
    def conds(x):
        out = []
        for part in x.split("&"):
            m = re.match(r'\s*([\w:]+)\s*(>=|<=|>|<|=)\s*(-?\d+)\s*$', part)
            out.append((nk(m.group(1)), m.group(2), int(m.group(3))))
        return out
    return conds(lhs), conds(rhs)

def cond_ok(env, conds):
    ops = {">": lambda a, b: a > b, "<": lambda a, b: a < b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, "=": lambda a, b: a == b}
    return all(ops[o](env.get(k, 0), v) for k, o, v in conds)

MAXNODES = 150000
MAXPROD = 200000

class TooBig(Exception):
    pass

def analyze(M, fix, assume=(), extra_roots=(), cap=None, deadline=None, relax=False):
    """Ленивая модель (v0.5): окружение задаётся частично, переменная ветвится при первом чтении состоянием.
    Результат: dead{состояние:{envs,path,free}}, never[(n,i,reply)], unreach[n], total, noroot, notrans[n].
    total = число начальных окружений по переменным выбора корня и инвариантов."""
    dom = M.domains(fix)
    def D(k):
        return dom.get(k, [0, 1])
    live = {n: set(M.rel[n]) | {"f:" + a for a in M.free[n]} for n in M.S}
    changed = True
    while changed:
        changed = False
        for n, st in M.S.items():
            for tr in st["trans"]:
                if tr["target"][0] == "goto":
                    t = tr["target"][1]
                    if not live[t] <= live[n]:
                        live[n] |= live[t]; changed = True
    written = set()
    M.deadline = deadline
    if relax:
        M.relax = True
        for st in M.S.values():
            for tr in st["trans"]:
                for m in re.finditer(r'SetGlobal\(\s*"([^"]+)"\s*,\s*"([^"]+)"|TakePartyItemNum\(\s*"([^"]+)"', tr["do"], re.I):
                    written.add(gkey(m.group(1), m.group(2)) if m.group(1) else ("item:" + m.group(3).upper()))
        written = {w for w in written}
    def proj(env, n):
        if relax:
            return tuple(sorted((k, v) for k, v in env.items() if k in live[n] and (k in written or k.startswith("f:") or stable(k))))
        return tuple(sorted((k, v) for k, v in env.items() if k in live[n]))
    rootvars = set()
    for n in M.roots:
        rootvars |= trig_vars(M.T[n])[0]
    for l, r in assume:
        rootvars |= {c[0] for c in l + r}
    keys = sorted(rootvars & written) if relax else sorted(rootvars)
    if cap and not relax:
        sz = 1
        for k in keys:
            sz *= len(D(k))
        if sz > cap:
            raise TooBig(sz)
    dead, shown_seen, reached_states, noroot, total = {}, set(), set(), 0, 0
    notrans = set()
    seen = set(); dq = deque()
    for combo in itertools.product(*[D(k) for k in keys]):
        env0 = dict(zip(keys, combo))
        if any(cond_ok(env0, l) and not cond_ok(env0, r) for l, r in assume):
            continue
        total += 1
        roots = list(M.roots) if relax else M.pick_roots(env0)
        if not roots:
            noroot += 1
        for r in list(roots) + [x for x in extra_roots if x in M.S]:
            node = (r, proj(env0, r))
            if node not in seen:
                seen.add(node); dq.append((node, [("корень", r)]))
    partial = False
    while dq:
        if (deadline and time.time() > deadline) or len(seen) > (2000000 if relax else MAXNODES):
            partial = True; break
        (n, ek), path = dq.popleft()
        env_p = dict(ek); reached_states.add(n)
        missing = [v for v in M.rel[n] if v not in env_p and (not relax or v in written or stable(v))]
        sz = 1
        for v in missing:
            sz *= len(D(v))
        if sz > (4096 if relax else MAXPROD):
            if relax:
                missing = []; M.approx.add(n)   # переменные остаются свободными в пределах состояния (надмножество)
            else:
                raise TooBig(sz)
        for mc in itertools.product(*[D(v) for v in missing]):
            env = dict(env_p); env.update(zip(missing, mc))
            if relax:
                outs = M.outcomes_rel(n, env, D)
            else:
                outs = M.outcomes(n, env)
            for shown, assign in outs:
                envA = dict(env)
                for k, v in assign:
                    envA["f:" + k] = int(v)
                if not shown:
                    if not M.S[n]["trans"]:
                        notrans.add(n); continue
                    d = dead.setdefault(n, {"envs": [], "path": None, "free": set()})
                    d["envs"].append(env)
                    if d["path"] is None or len(path) < len(d["path"][0]):
                        d["path"] = (list(path), dict(env))
                    d["free"].add(tuple(k for k, v in assign if v))
                    continue
                for i in shown:
                    shown_seen.add((n, i))
                    tr = M.S[n]["trans"][i]
                    env2 = apply_do(tr["do"], envA, [])
                    if relax:   # v0.13: одно-литеральные условия реплики по свободным атомам фиксируют значение на пути
                        for cl in M.TT[n][i]:
                            if len(cl) == 1:
                                ng, nm, ar = cl[0]
                                kd, ky = atom_kind(nm, ar)
                                if kd == "f":
                                    env2["f:" + ky] = 0 if ng else 1
                    tg = tr["target"]
                    if tg[0] != "goto":
                        continue
                    node = (tg[1], proj(env2, tg[1]))
                    if node not in seen:
                        seen.add(node)
                        dq.append((node, path + [(("реплика #%s" % tr["reply"]) if tr["reply"] else "авто", n, tg[1])]))
    never = []
    for n in sorted(M.S):
        if n not in reached_states or partial:
            continue
        for i, tr in enumerate(M.S[n]["trans"]):
            if (n, i) not in shown_seen and tr["reply"] is not None:
                never.append((n, i, tr["reply"]))
    unreach = [] if partial else [n for n in sorted(M.S) if n not in reached_states]
    return {"dead": dead, "never": never, "unreach": unreach, "total": total, "noroot": noroot, "notrans": sorted(notrans), "partial": partial, "approx": sorted(M.approx)}


def report(M, fix, title, assume=()):
    R = analyze(M, fix, assume)
    dead, never, unreach, total, noroot = R["dead"], R["never"], R["unreach"], R["total"], R["noroot"]
    out = []
    out.append("# Отчёт dlg_sim: %s" % title)
    out.append("Начальных окружений: %d; без подходящего корня (диалог не начинается): %d. Метка: расчёт [H], сверять с игрой.\n" % (total, noroot))
    out.append("## Тупики («NO VALID REPLIES OR LINKS»)")
    if not dead:
        out.append("Не найдено.")
    for n, d in sorted(dead.items()):
        envs = d["envs"]
        allk = sorted({k for e in envs for k in e if not k.startswith("f:")})
        const = []
        for k in allk:
            vs = {e.get(k, None) for e in envs}
            if len(vs) == 1 and None not in vs:
                const.append("%s=%s" % (k, next(iter(vs))))
        path, e0 = d["path"]
        out.append("- **Состояние %d** (SAY #%s), окружений: %d. Постоянные значения в момент тупика: %s. Остальные переменные произвольны." % (
            n, M.S[n]["say"], len(envs), ", ".join(const)))
        if d["free"] and any(d["free"]):
            out.append("  Свободные триггеры в тупике (истинны): %s" % sorted(d["free"]))
        out.append("  Кратчайший путь: " + " → ".join(
            (str(p[0]) + (" %d→%d" % (p[1], p[2]) if len(p) == 3 else " (%d)" % p[1])) for p in path))
    out.append("\n## Реплики, ни разу не показанные ни в одном окружении")
    if not never:
        out.append("Нет.")
    for n, i, r in never:
        out.append("- состояние %d, реплика %d (#%s): %s" % (n, i, r, M.texts.get(r, "")[:70]))
    out.append("\n## Состояния, недостижимые из корней: %s" % (unreach or "нет"))
    out.append("(EXTERN в другие диалоги и их возвраты не моделируются [?]; состояния, в которые ведёт только EXTERN, попадут в этот список.)")
    return "\n".join(out)


# ---------------------------------------------------------------- прогон
def parse_env(s):
    env = {}
    for part in [p for p in s.split(",") if p.strip()]:
        k, v = part.split("="); env[k.strip() if k.strip().lower() == "party6" else nk(k.strip())] = int(v)
    if "party6" in env:  # совместимость со старыми сценариями: NumInParty(6)
        env["nparty"] = 6 if env.pop("party6") else 5
    return env

def simulate(M, env, picks=(), free_true=()):
    assign = {k: True for k in free_true}
    seq, env = [], dict(env)
    roots = [n for n in M.roots if trig_val(M.T[n], env, assign)]
    if not roots:
        return ["нет корня"], env
    n = roots[0]; picks = list(picks)
    for _ in range(40):
        valid = [i for i, cl in enumerate(M.TT[n]) if trig_val(cl, env, assign)]
        replies = [i for i in valid if M.S[n]["trans"][i]["reply"] is not None]
        autos = [i for i in valid if M.S[n]["trans"][i]["reply"] is None]
        if replies:
            ids = [M.S[n]["trans"][i]["reply"] for i in replies]
            seq.append("%d:%s" % (n, ",".join(map(str, ids))))
            if not picks:
                break
            want = picks.pop(0)
            idx = [i for i in replies if M.S[n]["trans"][i]["reply"] == want]
            if not idx:
                seq.append("реплика #%s недоступна" % want); break
            tr = M.S[n]["trans"][idx[0]]
        elif autos:
            seq.append("%d:auto" % n); tr = M.S[n]["trans"][autos[0]]
        else:
            seq.append("%d:DEAD" % n); break
        env = apply_do(tr["do"], env, [])
        if tr["target"][0] != "goto":
            seq.append("конец(%s)" % tr["target"][0]); break
        n = tr["target"][1]
    return seq, env

CAL = [  # (имя, env, picks, ожидание из игры)
    ("A: s17, отчёт о доках после лечения магией", "Reig_Quest=1,Reig_Heal_Priest=1,Dock_Goblin_Quest=1,Told_Reig=0,ntt=1,party6=1,hp3=1", [20840],
     "17:20840,20831,20817 | 20:20887 | конец(goto)".replace(" | конец(goto)", "")),
    ("A2: повторный разговор после отчёта", "Reig_Quest=1,Reig_Heal_Priest=1,Dock_Goblin_Quest=1,Told_Reig=1,ntt=1,party6=1,hp3=1", [],
     "21:20887"),
    ("C: зелье после отчёта (v0.1: тупик)", "Reig_Quest=1,Dock_Goblin_Quest=1,Told_Reig=1,ntt=1,party6=1,item:00POTN04=1", [20823],
     "21:20887,20823 | 18:auto | 19:DEAD"),
    ("B: зелье до отчёта, DGQ=0", "Reig_Quest=1,Dock_Goblin_Quest=0,Told_Reig=0,ntt=1,party6=1,hp3=0,item:00POTN04=1", [20823],
     "15:20823,20831,20832 | 18:auto | 19:20831,20839"),
    ("B2: отчёт после зелья", "Reig_Quest=2,Dock_Goblin_Quest=1,Told_Reig=0,ntt=1,party6=1", [20840],
     "19:20840 | 20:20887"),
    ("B3/E: RQ=2, DGQ=0", "Reig_Quest=2,Dock_Goblin_Quest=0,Told_Reig=0,ntt=1,party6=1", [],
     "19:20831,20839"),
    ("A3: RQ=2 Told=1", "Reig_Quest=2,Dock_Goblin_Quest=1,Told_Reig=1,ntt=1,party6=1", [],
     "21:20887"),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--sim"); ap.add_argument("--pick", default="")
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--fix", action="append", default=[])
    ap.add_argument("--patch-s19", action="store_true", help="добавить в s19 выход при Told_Reig=1 (проверка исправления v0.2)")
    ap.add_argument("--assume", action="append", default=[], help='инвариант "A>0 -> B>0" (отсекает недостижимые начальные окружения)')
    ap.add_argument("--out")
    ap.add_argument("--true", default="", help="свободные атомы = истина, через ;  (напр. CheckSkillGT(Protagonist,0,Diplomacy))")
    ap.add_argument("--apply", action="append", default=[], help="D-файл мода (EXTEND_BOTTOM / EXTEND_TOP #0)")
    a = ap.parse_args()
    states, order, texts = load(a.file, a.patch_s19, a.apply)
    M = Model(states, order, texts)
    if a.sim is not None:
        seq, env = simulate(M, parse_env(a.sim), free_true=[x for x in a.true.split(";") if x], picks=[(x if x.startswith("@") else int(x)) for x in a.pick.split(",") if x])
        print(" | ".join(seq)); print("итоговые переменные:", {k: v for k, v in env.items() if v}); return
    if a.calibrate:
        ok = 0
        for name, e, picks, exp in CAL:
            seq, _ = simulate(M, parse_env(e), picks)
            got = " | ".join(seq)
            flag = "OK " if got == exp else "РАСХОЖДЕНИЕ"
            ok += got == exp
            print("[%s] %s\n    ожидалось (игра): %s\n    эмулятор:        %s" % (flag, name, exp, got))
        print("\nсовпало %d из %d" % (ok, len(CAL))); return
    fix = {}
    for f in a.fix:
        k, v = f.split("="); fix[nk(k)] = int(v)
    txt = report(M, fix, a.file + (" (+патч s19)" if a.patch_s19 else ""), [parse_assume(x) for x in a.assume])
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt)
    print(txt)

if __name__ == "__main__":
    main()
