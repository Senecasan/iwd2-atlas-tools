#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_lint_d v0.2 - ТОЛЬКО ЧТЕНИЕ. Lint одного D-файла (экспорт Near Infinity): достижимость, Or(n), пары навыков, мёртвые реплики по var_registry.
Запуск: python3 -I us_lint_d.py file.D [var_registry.csv]"""
import re, sys, csv, collections
import glob
args = sys.argv[1:]
reg = None
files = []

for a in args:
    if a.lower().endswith(".csv"): reg = a
    else: files += sorted(glob.glob(a)) or [a]
extin = set()
for ff in files:
    for m in re.finditer(r"EXTERN ~(\w+)~ (\d+)", open(ff, encoding="utf-8", errors="replace").read()): extin.add((m.group(1).upper(), int(m.group(2))))
import io
for f in files:
  exec(compile(open(__file__, encoding="utf-8").read().split("#--" + "BODY--")[1], "body", "exec"))
sys.exit(0)
#--BODY--
t = open(f, encoding="utf-8", errors="replace").read()
head = dict(re.findall(r"// (resource|source)\s*:\s*(.+)", t[:600]))
orphan = set()
if reg:
    for r in csv.DictReader(open(reg, encoding="utf-8-sig")):
        if r["status"] == "orphan_reader": orphan.add(r["var"].upper())
parts = re.split(r"\n(?=IF (?:WEIGHT #\d+ )?(?:/\*.*?\*/\s*)?~)", t)
states = {}
for p in parts:
    m = re.match(r"IF (?:WEIGHT #\d+ )?(?:/\*.*?\*/\s*)?~(.*?)~ THEN BEGIN (\d+)(?: // from:([^\n]*))?", p, re.S)
    if not m: continue
    trig, n, frm = m.group(1).strip(), int(m.group(2)), (m.group(3) or "").strip()
    trs = []
    for tm in re.finditer(r"\n\s+IF ~(.*?)~ THEN (.*?)(?=\n\s+IF ~|\nEND)", p, re.S):
        cond, body = tm.group(1), tm.group(2)
        tgt = re.search(r"(GOTO (\d+)|EXTERN ~(\w+)~ (\d+)|EXIT)\s*$", body.strip())
        trs.append(dict(cond=cond, body=body, to=(int(tgt.group(2)) if tgt and tgt.group(2) else None),
                        ext=(tgt.group(3) if tgt and tgt.group(3) else None), exit=bool(tgt and tgt.group(1) == "EXIT")))
    states[n] = dict(trig=trig, frm=frm, trs=trs, weight="WEIGHT" in p.split("THEN BEGIN")[0])
out = []
def add(code, where, msg, lab): out.append((code, where, msg, lab))
def calls(c): return re.findall(r"[A-Za-z_]+\(", c)
# L7 Or(n)
for n, s in states.items():
    for tag, c in [("trigger", s["trig"])] + [("reply %d" % i, tr["cond"]) for i, tr in enumerate(s["trs"])]:
        cs = calls(c)
        for i, x in enumerate(cs):
            if x == "Or(":
                k = int(re.search(r"Or\(\s*(\d+)\s*\)", c[c.find("Or("):]).group(1))
                if len(cs) - i - 1 < k: add("L7", "s%d %s" % (n, tag), "Or(%d), после него только %d условий" % (k, len(cs) - i - 1), "[F]")
# мёртвые реплики по orphan-переменным
def dead(c):
    for m in re.finditer(r'(Global|GlobalGT)\(\s*"([^"]+)"\s*,\s*"[^"]*"\s*,\s*(-?\d+)\s*\)', c):
        if m.group(2).upper() in orphan:
            v = int(m.group(3))
            if (m.group(1) == "Global" and v != 0) or (m.group(1) == "GlobalGT" and v >= 0): return m.group(2)
    return None
live = collections.defaultdict(list)
for n, s in states.items():
    for i, tr in enumerate(s["trs"]):
        d = dead(tr["cond"])
        tr["dead"] = d
        if d: add("L8", "s%d reply %d" % (n, i), "условие по переменной %s без писателей (orphan_reader): реплика недостижима" % d, "[F: var_registry]")
# L9 достижимость
me = re.search(r"BEGIN ~(\w+)~", t).group(1).upper()
roots = [n for n, s in states.items() if s["trig"] or s["weight"] or not s["frm"] or (me, n) in extin]
for n, s in states.items():
    if not s["trig"] and not s["weight"] and not s["frm"] and (me, n) not in extin: add("L11", "s%d" % n, "нет триггера, нет входящих GOTO, нет EXTERN из переданных файлов: достижимо только из других ресурсов (скрипт, DLG вне набора) или нигде", "[?]")
seen = set(); q = list(roots)
while q:
    n = q.pop()
    if n in seen or n not in states: continue
    seen.add(n)
    for tr in states[n]["trs"]:
        if tr["dead"]: continue
        if tr["to"] is not None: q.append(tr["to"])
for n in sorted(set(states) - seen): add("L9", "s%d" % n, "состояние недостижимо из корней (с учётом мёртвых реплик)%s" % (" [from: %s]" % states[n]["frm"][:40] if states[n]["frm"] else ""), "[I]")
# L10 пары навыков: покрытие целых значений навыка интервалами GT/LT
def intervals(c):
    m = re.findall(r"CheckSkill(GT|LT)\(Protagonist,\s*(-?\d+),\s*(\w+)\)", c)
    rest = re.sub(r"CheckSkill(?:GT|LT)\(Protagonist,\s*-?\d+,\s*\w+\)", "", c).strip()
    if not m or rest: return None
    names = {x[2].upper() for x in m}
    if len(names) != 1: return None
    lo, hi = -10**6, 10**6
    for op, v, _ in m:
        v = int(v)
        if op == "GT": lo = max(lo, v + 1)
        else: hi = min(hi, v - 1)
    return (names.pop(), lo, hi)
def covered(iv):
    iv = sorted(iv); cur = -10**6
    for lo, hi in iv:
        if lo > cur: return False
        cur = max(cur, hi + 1)
    return cur > 10**6 - 1
for n, s in states.items():
    trs = [tr for tr in s["trs"] if not tr["dead"]]
    sk = [tr for tr in trs if "CheckSkill" in tr["cond"]]
    if sk and not any(tr["cond"].strip() == "" for tr in trs):
        by = collections.defaultdict(list)
        for tr in trs:
            r = intervals(tr["cond"])
            if r: by[r[0]].append((r[1], r[2]))
        if any(covered(v) for v in by.values()): continue
        add("L10", "s%d" % n, "есть проверки навыка, нет реплики без условий и нет полного покрытия диапазона одного навыка (%d реплик)" % len(trs), "[H]")
print("# lint_d: %s (%s)" % (head.get("resource", f), head.get("source", "?")))
print("состояний %d, корней %d, достижимых %d; orphan-переменных в реестре: %d" % (len(states), len(roots), len(seen), len(orphan)))
print("| код | где | сообщение | метка |\n|---|---|---|---|")
for o in out: print("| %s | %s | %s | %s |" % o)
if not out: print("| - | - | замечаний нет | - |")
