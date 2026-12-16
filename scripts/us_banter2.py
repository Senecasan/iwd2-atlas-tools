# us_banter2.py [dir_2_logic] [out.txt]   (только чтение)
# 1) Орфаны: номера банеров, есть в диалоге US<X>J.D, не ставятся в US<X>D.BAF.
# 2) Постановка банеров НЕ из собственного скрипта (ненулевые SetGlobal("BANTER<base>"...) в других .D/.BAF).
# 3) Зависимости от орфанов: блоки скриптов US*D.BAF с условием Global("DIDBANTER<base>N","GLOBAL",1), где (base,N) — орфан.
import sys, os, re, glob
d = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Raw\us_banter2.txt"
rd = lambda p: open(p, encoding="cp1251", errors="replace").read()
files = {os.path.basename(p).upper(): p for p in glob.glob(os.path.join(d, "*"))}
bases = sorted({n[:-2] for n in files if n.endswith("J.D") and n.startswith("US")})
L = []; orphans = {}
for b in bases:
    dl = rd(files[b + ".D"]); sn = (b[:-1] + "D.BAF").upper()
    dn = set(int(x) for x in re.findall(r'DIDBANTER' + b + r'(\d+)', dl, re.I)) | set(int(x) for x in re.findall(r'Global\("BANTER' + b + r'","GLOBAL",(\d+)\)', dl, re.I))
    sc = rd(files[sn]) if sn in files else ""
    sets = set(int(x) for x in re.findall(r'SetGlobal\("BANTER' + b + r'","GLOBAL",(\d+)\)', sc, re.I))
    orphans[b] = sorted(n for n in dn - sets if n > 0)
L.append("## 1. ОРФАНЫ (в диалоге есть, собственный скрипт не ставит)")
for b in bases: L.append(f"{b}: {orphans[b]}")
L.append("\n## 2. НЕНУЛЕВАЯ постановка BANTER<base> вне собственного D.BAF (файл:строка: текст)")
cnt = 0
for n, p in sorted(files.items()):
    if not (n.endswith(".D") or n.endswith(".BAF")): continue
    for i, ln in enumerate(rd(p).splitlines(), 1):
        m = re.search(r'SetGlobal\("BANTER(US\w+J)","GLOBAL",([1-9]\d*)\)', ln, re.I)
        if m and not (n == (m.group(1)[:-1] + "D.BAF").upper()):
            L.append(f"{n}:{i}: {ln.strip()}"); cnt += 1
L.append(f"(всего {cnt})")
L.append("\n## 3. ЗАВИСИМОСТИ ОТ ОРФАНОВ: скрипт | блок ставит BANTER N | условие на орфан")
dep = 0
for b in bases:
    sn = (b[:-1] + "D.BAF").upper()
    if sn not in files: continue
    for m in re.finditer(r'\bIF\b(.*?)\bTHEN\b(.*?)\bEND\b', rd(files[sn]), re.S):
        cond, act = m.group(1), m.group(2)
        mine = re.findall(r'SetGlobal\("BANTER' + b + r'","GLOBAL",(\d+)\)', act, re.I)
        for ob, on in re.findall(r'Global\("DIDBANTER(US\w+J)(\d+)","GLOBAL",1\)', cond, re.I):
            if int(on) in orphans.get(ob.upper(), []):
                L.append(f"{sn} | BANTER {b} = {mine or '?'} | требует DIDBANTER{ob}{on}=1 (орфан)"); dep += 1
L.append(f"(всего {dep})")
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("готово:", out, "| орфанов:", sum(len(v) for v in orphans.values()), "| вне-постановок:", cnt, "| зависимостей:", dep)
