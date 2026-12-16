# us_banter.py [dir_2_logic] [out.txt]   (только чтение)
# Для каждой пары US<X>J.D (диалог банеров) и US<X>D.BAF (скрипт):
# номера банеров N в диалоге (DIDBANTER<base>N и Global("BANTER<base>",..,N)) против номеров, которые ставит скрипт
# (SetGlobal("BANTER<base>","GLOBAL",N)). Расхождения = кандидаты на недостижимый/осиротевший банер [H].
import sys, os, re, glob
d = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Raw\us_banter.txt"
rd = lambda p: open(p, encoding="cp1251", errors="replace").read()
files = {os.path.basename(p).upper(): p for p in glob.glob(os.path.join(d, "*"))}
L = []
bases = sorted({n[:-2] for n in files if n.endswith("J.D") and n.startswith("US")})
for b in bases:
    dl = rd(files[b + ".D"])
    sn = b[:-1] + "D.BAF"
    dnums = set(int(x) for x in re.findall(r'DIDBANTER' + b + r'(\d+)', dl, re.I))
    tnums = set(int(x) for x in re.findall(r'Global\("BANTER' + b + r'","GLOBAL",(\d+)\)', dl, re.I))
    if sn.upper() in files:
        sc = rd(files[sn.upper()])
        snums = set(int(x) for x in re.findall(r'SetGlobal\("BANTER' + b + r'","GLOBAL",(\d+)\)', sc, re.I))
        sdid = set(int(x) for x in re.findall(r'"DIDBANTER' + b + r'(\d+)"', sc, re.I))
    else:
        snums = sdid = None
    dn = dnums | tnums
    L.append(f"== {b}.D | скрипт {sn}: {'есть' if snums is not None else 'НЕТ'}")
    L.append(f"   диалог: DID {sorted(dnums)}; триггеры {sorted(tnums)}")
    if snums is not None:
        L.append(f"   скрипт ставит: {sorted(snums)}; читает DID-флаги: {sorted(sdid)}")
        L.append(f"   В ДИАЛОГЕ, НО СКРИПТ НЕ СТАВИТ: {sorted(dn - snums)}")
        L.append(f"   СКРИПТ СТАВИТ, В ДИАЛОГЕ НЕТ: {sorted(snums - dn)}")
        L.append(f"   DID пишет диалог, скрипт не читает: {sorted(dnums - sdid)}")
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("готово:", out, "| баз:", len(bases))
