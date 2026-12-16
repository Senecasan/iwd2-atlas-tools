"""Поиск строки в бинарном/текстовом файле (BIF, DLG, CRE и т.п.) с контекстом, только чтение.
py 44_bin_grep.py "C:\\Games\\Icewind Dale 2 (ReBuild)\\data\\BCS.BIF" AR1002_Visited [контекст=120] [макс=20]
Поиск без учёта регистра; печатает смещение и печатаемый контекст вокруг совпадения."""
import sys, re

def main():
    path, pat = sys.argv[1], sys.argv[2]
    ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 120
    mx = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    with open(path, "rb") as f:
        d = f.read()
    n = 0
    for m in re.finditer(re.escape(pat.encode("latin-1")), d, re.I):
        a, b = max(0, m.start() - ctx), min(len(d), m.end() + ctx)
        txt = d[a:b].decode("cp1251", errors="replace")
        txt = "".join(c if (c.isprintable() or c in "\r\n") else "·" for c in txt).replace("\r", "")
        print("--- offset %d (0x%X)\n%s\n" % (m.start(), m.start(), txt))
        n += 1
        if n >= mx:
            print("... лимит %d" % mx); break
    print("совпадений показано: %d" % n)

if __name__ == "__main__":
    main()
