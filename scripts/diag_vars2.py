# py diag_vars2.py — ищет во ВСЕХ .D имена переменных с пробелом/управляющим символом на конце или в середине
import os, re
RAW = r'C:\Games\IWD2_Atlas_Raw'
WANT = ['SH_Purify_Pool', '52Svaltid_Sersa']
seen = set()
for root, _, fs in os.walk(RAW):
    for fn in sorted(fs):
        if not fn.upper().endswith('.D'):
            continue
        p = os.path.join(root, fn)
        t = open(p, 'rb').read().decode('cp1251', 'replace')
        src = re.search(r'^//\s*source\s*:\s*(.+)$', t[:1500], re.M)
        for ln, line in enumerate(t.split('\n'), 1):
            for m in re.finditer(r'"([^"]*)"', line):
                v = m.group(1)
                for n in WANT:
                    if v != n and re.sub(r'[\x00-\x1f\s]', '', v).lower() == n.lower():
                        key = (p, ln, v)
                        if key not in seen:
                            seen.add(key)
                            print(f"{p} [{src.group(1).strip() if src else '?'}] {ln}: {v!r}  | {line.strip()[:110]}")
