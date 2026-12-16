# us_argorder.py "<spec_export>" [out.txt]
# Read-only. Ищет вызовы, где аргументы, похоже, поменяны местами: на месте числового/простого
# параметра стоит символ из IDS (например Bluff), а на месте IDS-параметра стоит число.
# Пример: CheckSkillGT(Protagonist, Bluff, 6) вместо CheckSkillGT(Protagonist, 6, Bluff).
import os, re, sys, collections
root = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "us_argorder_out.txt"
ALIAS = {"ALIGN": "ALIGNMNT", "SPECIFICS": "SPECIFIC", "ALIGNMENT": "ALIGNMNT"}
ids = {}; sigs = collections.defaultdict(list)
for dp, _, fs in os.walk(os.path.join(root, "1_tables")):
    for f in fs:
        if not f.upper().endswith(".IDS"): continue
        base = f.upper()[:-4]; names = set()
        for ln in open(os.path.join(dp, f), encoding="utf-8", errors="ignore"):
            m = re.match(r"\s*(0x[0-9a-fA-F]+|-?\d+)\s+(.+?)\s*$", ln)
            if not m: continue
            rest = m.group(2).split("//")[0].strip()
            if base in ("ACTION", "TRIGGER"):
                s = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)\s*$", rest)
                if s:
                    ps = [p.strip() for p in s.group(2).split(",")] if s.group(2).strip() else []
                    sigs[s.group(1).upper()].append(ps)
            else:
                names.add(rest.upper())
        ids[base] = names
def args(s, i):
    d = 0; cur = ""; a = []; q = False; j = i
    while j < len(s):
        ch = s[j]
        if ch == '"': q = not q
        if not q:
            if ch in "([":
                d += 1
                if d > 1 or ch == "[": cur += ch
            elif ch in ")]":
                d -= 1
                if d == 0: a.append(cur.strip()); return a
                cur += ch
            elif ch == "," and d == 1: a.append(cur.strip()); cur = ""
            else: cur += ch
        else: cur += ch
        j += 1
    return a
call = re.compile(r"(?<![A-Za-z0-9_\"])([A-Za-z_][A-Za-z0-9_]*)\s*\(")
num = re.compile(r"-?\d+|0x[0-9a-fA-F]+")
hits = collections.defaultdict(list)
def star(p):
    mm = re.match(r"I:[^*]*\*([A-Za-z0-9_]+)", p)
    if not mm: return None
    s = mm.group(1).upper(); return ALIAS.get(s, s)
def scan(txt, rel, off):
    for m in call.finditer(txt):
        name = m.group(1).upper()
        if name not in sigs: continue
        a = args(txt, m.end() - 1)
        if a == ['']: a = []
        for ps in sigs[name]:
            if len(ps) != len(a): continue
            for i, (p, v) in enumerate(zip(ps, a)):
                st = star(p)
                if st is None or st not in ids or st == "BOOLEAN": continue
                if not num.fullmatch(v.strip().strip("~")): continue
                for j, (p2, v2) in enumerate(zip(ps, a)):
                    if j == i or star(p2) is not None: continue
                    t = v2.strip().strip("~").upper()
                    if re.fullmatch(r"[A-Z_][A-Z0-9_]*", t) and t in ids[st]:
                        ln = off + txt.count("\n", 0, m.start())
                        hits[(m.group(1), ",".join(a), st)].append(f"{rel}:{ln}")
for dp, _, fs in os.walk(root):
    if os.sep + "1_tables" in dp + os.sep: continue
    for f in fs:
        u = f.upper()
        if not u.endswith((".D", ".BAF", ".BCS")): continue
        p = os.path.join(dp, f); rel = os.path.relpath(p, root)
        txt = open(p, encoding="utf-8", errors="ignore").read()
        txt = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), txt, flags=re.S)
        if u.endswith(".D"):
            for b in re.finditer(r"~(.*?)~", txt, flags=re.S): scan(b.group(1), rel, txt.count("\n", 0, b.start(1)) + 1)
        else: scan(txt, rel, 1)
with open(out, "w", encoding="utf-8") as o:
    o.write(f"Подозрение на перепутанные аргументы: {len(hits)} вариантов\n")
    for (fn, a, st), locs in sorted(hits.items()):
        o.write(f"{fn}({a})  символ из {st}.IDS на месте числа  x{len(locs)}\n")
        for l in locs[:8]: o.write("    " + l + "\n")
print(open(out, encoding="utf-8").read()[:2500])
