# us_banter3.py [dir_2_logic] [out.txt]   (только чтение)
# Для каждого орфана банера (в US<X>J.D есть, US<X>D.BAF не ставит): SAY-строка входного состояния
# и есть ли эта строка в скриптах как FloatMessage(...,strref) -> банер мог быть заменён «строкой» (DIDLINE…).
import sys, os, re, glob
d = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Raw\us_banter3.txt"
rd = lambda p: open(p, encoding="cp1251", errors="replace").read()
files = {os.path.basename(p).upper(): p for p in glob.glob(os.path.join(d, "*"))}
baf = {n: rd(p) for n, p in files.items() if n.endswith(".BAF")}
bases = sorted({n[:-2] for n in files if n.endswith("J.D") and n.startswith("US")})
L = []
for b in bases:
    dl = rd(files[b + ".D"]); sn = (b[:-1] + "D.BAF").upper()
    dn = set(int(x) for x in re.findall(r'DIDBANTER' + b + r'(\d+)', dl, re.I)) | set(int(x) for x in re.findall(r'Global\("BANTER' + b + r'","GLOBAL",(\d+)\)', dl, re.I))
    sets = set(int(x) for x in re.findall(r'SetGlobal\("BANTER' + b + r'","GLOBAL",(\d+)\)', baf.get(sn, ""), re.I))
    for n in sorted(x for x in dn - sets if x > 0):
        m = re.search(r'IF ~([^~]*Global\("BANTER' + b + r'","GLOBAL",' + str(n) + r'\)[^~]*)~\s*THEN BEGIN (\d+)[^\n]*\n\s*SAY #(\d+)', dl, re.I)
        if not m:
            L.append(f"{b} J{n}: входное состояние со SAY не найдено"); continue
        sid, sref = m.group(2), m.group(3)
        hits = []
        for bn, txt in baf.items():
            for i, ln in enumerate(txt.splitlines(), 1):
                if re.search(r'FloatMessage\([^)]*\b' + sref + r'\b', ln):
                    hits.append(f"{bn}:{i}")
        L.append(f"{b} J{n}: состояние {sid}, SAY #{sref} | FloatMessage с этой строкой: {', '.join(hits) if hits else 'нет'}")
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("готово:", out, "| орфанов:", len(L))
