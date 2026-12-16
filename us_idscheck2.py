# us_idscheck2.py "<spec_export>" [out.txt]
# Read-only. Универсальная проверка вызовов триггеров/действий в D/BAF/BCS по сигнатурам
# из 1_tables\TRIGGER.IDS и ACTION.IDS: символы IDS-параметров (I:Имя*IDSNAME), число аргументов,
# неизвестные функции. Ничего не меняет.
import os, re, sys, collections
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "us_idscheck2_out.txt"
ALIAS = {"ALIGN": "ALIGNMNT", "SPECIFICS": "SPECIFIC", "ALIGNMENT": "ALIGNMNT"}
ids = {}; sigs = collections.defaultdict(list)
for dp, _, fs in os.walk(os.path.join(root, "1_tables")):
    for f in fs:
        if not f.upper().endswith(".IDS"): continue
        base = f.upper()[:-4]
        names = set()
        for ln in open(os.path.join(dp, f), encoding="utf-8", errors="ignore"):
            m = re.match(r"\s*(0x[0-9a-fA-F]+|-?\d+)\s+(.+?)\s*$", ln)
            if not m: continue
            rest = m.group(2).split("//")[0].strip()
            if base in ("ACTION", "TRIGGER"):
                s = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)\s*$", rest)
                if s:
                    ps = [p.strip() for p in s.group(2).split(",")] if s.group(2).strip() else []
                    sigs[s.group(1).upper()].append((base, ps))
                    names.add(s.group(1).upper())
                else:
                    nm = re.match(r"([A-Za-z_][A-Za-z0-9_]*)", rest)
                    if nm: sigs[nm.group(1).upper()].append((base, None)); names.add(nm.group(1).upper())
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
                if d == 0: a.append(cur.strip()); return a, j + 1
                cur += ch
            elif ch == "," and d == 1: a.append(cur.strip()); cur = ""
            else: cur += ch
        else: cur += ch
        j += 1
    return a, j
call = re.compile(r"(?<![A-Za-z0-9_\"])([A-Za-z_][A-Za-z0-9_]*)\s*\(")
objnames = ids.get("OBJECT", set())
badsym = collections.defaultdict(list); badcnt = collections.defaultdict(list)
unk = collections.Counter(); unkloc = {}; missing_ids = collections.Counter()
nfiles = 0; ncalls = 0; nchecked = 0
def scan(txt, rel, off_line):
    global ncalls, nchecked
    for m in call.finditer(txt):
        name = m.group(1).upper()
        a, _ = args(txt, m.end() - 1)
        if a == ['']: a = []
        ln = off_line + txt.count("\n", 0, m.start())
        loc = f"{rel}:{ln}"
        if name not in sigs:
            if name in objnames or name in ("IF", "THEN", "AND", "OR", "NOT"): continue
            if name == "ACTIONOVERRIDE": continue
            unk[m.group(1)] += 1; unkloc.setdefault(m.group(1), loc); continue
        ncalls += 1
        cands = [p for _, p in sigs[name] if p is not None]
        if not cands: continue
        ok = [p for p in cands if len(p) == len(a)]
        if not ok:
            badcnt[(m.group(1), len(a), tuple(len(p) for p in cands))].append(loc); continue
        params = ok[0]
        for p, v in zip(params, a):
            mm = re.match(r"I:[^*]*\*([A-Za-z0-9_]+)", p)
            if not mm: continue
            star = mm.group(1).upper(); star = ALIAS.get(star, star)
            if star not in ids:
                if star not in ("BOOLEAN",): missing_ids[star] += 1
                continue
            for tok in re.split(r"[|&+]", v):
                tok = tok.strip().strip("~").upper()
                if not tok or re.fullmatch(r"(0x[0-9A-F]+|-?\d+)", tok): continue
                if not re.fullmatch(r"[A-Z_][A-Z0-9_ ]*", tok): continue
                nchecked += 1
                if tok not in ids[star]:
                    badsym[(m.group(1), p, tok, star)].append(loc)
for dp, _, fs in os.walk(root):
    if os.sep + "1_tables" in dp + os.sep: continue
    for f in fs:
        u = f.upper()
        if not u.endswith((".D", ".BAF", ".BCS")): continue
        nfiles += 1
        p = os.path.join(dp, f); rel = os.path.relpath(p, root)
        txt = open(p, encoding="utf-8", errors="ignore").read()
        txt = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), txt, flags=re.S)
        if u.endswith(".D"):
            for b in re.finditer(r"~(.*?)~", txt, flags=re.S):
                scan(b.group(1), rel, txt.count("\n", 0, b.start(1)) + 1)
        else:
            scan(txt, rel, 1)
with open(out, "w", encoding="utf-8") as o:
    o.write(f"IDS: {len(ids)}; сигнатур функций: {len(sigs)}; файлов: {nfiles}; вызовов с сигнатурой: {ncalls}; проверено IDS-символов: {nchecked}\n")
    o.write(f"IDS из сигнатур, которых нет в 1_tables (проверка пропущена): {dict(missing_ids)}\n\n")
    o.write(f"== A. Неизвестные символы IDS: {len(badsym)} ==\n")
    for (fn, p, tok, star), locs in sorted(badsym.items()):
        o.write(f"{fn}  [{p}]  {tok}  нет в {star}.IDS  x{len(locs)}\n")
        for l in locs[:5]: o.write("    " + l + "\n")
    o.write(f"\n== B. Неверное число аргументов: {len(badcnt)} ==\n")
    for (fn, n, want), locs in sorted(badcnt.items()):
        o.write(f"{fn}: дано {n}, в сигнатурах {list(want)}  x{len(locs)}\n")
        for l in locs[:5]: o.write("    " + l + "\n")
    o.write(f"\n== C. Функции без сигнатуры (могут быть объектами/шумом): {len(unk)} ==\n")
    for k, c in unk.most_common(80):
        o.write(f"{k}  x{c}  пример {unkloc[k]}\n")
print(open(out, encoding="utf-8").read()[:2500])
