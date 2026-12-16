import os, re
R = r"C:\Games\IWD2_Atlas_Raw"
names = ["airship_landed","41embracingritual","41fakealtardestroyed","41westernpassdone","limhalowhp","greased_floor",
         "hungertimer","fatiguetimer","sh_guards_sleep"]
ext = (".d", ".baf", ".2da", ".tra", ".lua", ".txt")
seen = {n: set() for n in names}; out = {n: [] for n in names}
rnd = 0
for root, _, fs in os.walk(R):
    for f in fs:
        if not f.lower().endswith(ext): continue
        p = os.path.join(root, f)
        try:
            if os.path.getsize(p) > 8_000_000: continue
            lines = open(p, encoding="cp1251", errors="replace").read().splitlines()
        except Exception:
            continue
        for i, s in enumerate(lines):
            sl = s.lower()
            if "setglobaltimerrandom" in sl: rnd += 1
            for n in names:
                if n in sl:
                    key = (f.upper(), i + 1, sl.strip())
                    if key in seen[n] or len(out[n]) >= 30: continue
                    seen[n].add(key); out[n].append((f, i + 1, s.strip()[:150]))
print("SetGlobalTimerRandom occurrences:", rnd)
for n in names:
    print("==", n.upper(), len(out[n]))
    for h in out[n]: print("  ", *h)
print("== 63GUARDS.BAF head")
for root, _, fs in os.walk(R):
    for f in fs:
        if f.upper() == "63GUARDS.BAF":
            print(open(os.path.join(root, f), encoding="cp1251", errors="replace").read().splitlines()[:30]); raise SystemExit