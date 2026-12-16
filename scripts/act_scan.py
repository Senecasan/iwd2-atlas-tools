import os, re, collections
R = r"C:\Games\IWD2_Atlas_Raw"
rx = re.compile(r'\b([A-Za-z_]+)\(\s*"([^"]*)"\s*,\s*"([^"]*)"')
cnt = collections.Counter(); ex = {}; seen = set()
for root, _, fs in os.walk(R):
    for f in fs:
        if not f.lower().endswith(".d"): continue
        p = os.path.join(root, f)
        try: txt = open(p, encoding="cp1251", errors="replace").read()
        except Exception: continue
        key = (f.upper(), len(txt))
        if key in seen: continue
        seen.add(key)
        for m in rx.finditer(txt):
            a = m.group(1).lower()
            cnt[a] += 1
            ex.setdefault(a, (f, m.group(0)[:80]))
for a, n in cnt.most_common():
    print(n, a, ex[a])