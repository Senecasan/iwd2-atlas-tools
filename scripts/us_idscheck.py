# us_idscheck.py "<spec_export>" [out.txt]
# Read-only. Ищет в D/BAF/BCS экспорта вызовы Race/SubRace/Class/Gender/Alignment/Kit/General/Specifics
# с символом, которого нет в соответствующем IDS из 1_tables. Ничего не меняет.
import os, re, sys, collections
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "us_idscheck_out.txt"
FUNC = {  # функция -> варианты имён IDS
 "subrace": ["SUBRACE"], "race": ["RACE"], "class": ["CLASS"], "gender": ["GENDER"],
 "alignment": ["ALIGNMNT", "ALIGN"], "kit": ["KIT"], "general": ["GENERAL"],
 "specifics": ["SPECIFIC"], "specific": ["SPECIFIC"],
}
# 1. IDS
ids = {}
for dp, _, fs in os.walk(os.path.join(root, "1_tables")):
    for f in fs:
        if f.upper().endswith(".IDS"):
            names = set()
            for ln in open(os.path.join(dp, f), encoding="utf-8", errors="ignore"):
                m = re.match(r"\s*(0x[0-9a-fA-F]+|-?\d+)\s+(.+?)\s*$", ln)
                if m:
                    names.add(m.group(2).split("//")[0].strip().upper())
            ids.setdefault(f.upper()[:-4], set()).update(names)
res = {}
for fn, cands in FUNC.items():
    for c in cands:
        if c in ids:
            res[fn] = c; break
def args(s, i):
    # s[i] == '(' ; вернуть (список аргументов верхнего уровня, индекс после ')')
    d = 0; cur = ""; a = []; j = i
    while j < len(s):
        ch = s[j]
        if ch == "(":
            d += 1
            if d > 1: cur += ch
        elif ch == ")":
            d -= 1
            if d == 0:
                a.append(cur.strip()); return a, j + 1
            cur += ch
        elif ch == "," and d == 1:
            a.append(cur.strip()); cur = ""
        else:
            cur += ch
        j += 1
    return a, j
pat = re.compile(r"(?<![A-Za-z0-9_])(SubRace|Race|Class|Gender|Alignment|Kit|General|Specifics?)\s*\(", re.I)
bad = collections.defaultdict(list); total = 0; files = 0
for dp, _, fs in os.walk(root):
    if os.sep + "1_tables" in dp + os.sep: continue
    for f in fs:
        if not f.upper().endswith((".D", ".BAF", ".BCS")): continue
        files += 1
        p = os.path.join(dp, f)
        txt = open(p, encoding="utf-8", errors="ignore").read()
        txt = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), txt, flags=re.S)
        for m in pat.finditer(txt):
            fn = m.group(1).lower()
            if fn not in res: continue
            a, _ = args(txt, m.end() - 1)
            if len(a) != 2: continue
            val = a[1].strip()
            for tok in re.split(r"[|&+]", val):
                tok = tok.strip().strip("~").upper()
                if not tok or re.fullmatch(r"(0x[0-9A-F]+|-?\d+)", tok): continue
                if not re.fullmatch(r"[A-Z_][A-Z0-9_ ]*", tok): continue
                total += 1
                if tok not in ids[res[fn]]:
                    ln = txt.count("\n", 0, m.start()) + 1
                    bad[(m.group(1), tok, res[fn])].append(f"{os.path.relpath(p, root)}:{ln}")
with open(out, "w", encoding="utf-8") as o:
    o.write(f"IDS загружено: {len(ids)}; сопоставлено функций: { {k: v for k, v in res.items()} }\n")
    miss = [k for k in FUNC if k not in res]
    o.write(f"Нет IDS для: {miss}\n")
    o.write(f"Файлов D/BAF/BCS: {files}; проверено символов: {total}; неизвестных: {len(bad)}\n\n")
    for (fn, tok, idn), locs in sorted(bad.items()):
        o.write(f"{fn}(..,{tok})  нет в {idn}.IDS  x{len(locs)}\n")
        for l in locs[:8]: o.write("    " + l + "\n")
print(open(out, encoding="utf-8").read()[:1500])
