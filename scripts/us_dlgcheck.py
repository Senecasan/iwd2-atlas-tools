# us_dlgcheck.py "<game_root>"  -- read-only: ищет строки в DLG из override и лог WeiDU
import os, sys, time, re
g = sys.argv[1]
checks = {
 "41ORIA.DLG":   [b"Knowledge)", b"Knowledge_Arcana)"],
 "12ISHER.DLG":  [b"Isherwood\", OFF)", b"Isherwood\", FALSE)", b"OFF)"],
 "53MALAVO.DLG": [b"DROWELF", b"ELF_DROW"],
}
for f, pats in checks.items():
    p = os.path.join(g, "override", f)
    if not os.path.exists(p):
        print(f, "- нет в override"); continue
    d = open(p, "rb").read()
    print(f, "размер", len(d), "изменён", time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p))))
    for x in pats:
        print("   ", x.decode(), "->", d.count(x))
b = os.path.join(g, "backup", "us_idssymfix")
print("backup:", b, "существует" if os.path.isdir(b) else "НЕТ")
if os.path.isdir(b):
    for r, _, fs in os.walk(b):
        for f in fs: print("   ", os.path.relpath(os.path.join(r, f), b))
lg = os.path.join(g, "WeiDU.log")
if os.path.exists(lg):
    for ln in open(lg, encoding="utf-8", errors="ignore"):
        if "IDSSYM" in ln.upper(): print("LOG:", ln.strip())
