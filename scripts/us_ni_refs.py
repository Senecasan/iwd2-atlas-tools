# -*- coding: utf-8 -*-
"""Только чтение. Разбор экспорта NI (Check > Illegal ResourceRefs) с вычитанием ключей RT.
py us_ni_refs.py "<result.txt>" "<atlas_links.db>" > отчёт.txt"""
import sys, re, sqlite3, collections
if len(sys.argv) < 3: sys.exit(__doc__)
c = sqlite3.connect("file:%s?mode=ro" % sys.argv[2].replace("\\", "/"), uri=True)
keys = {str(r[0]).upper() for r in c.execute('select "row" from link_rt_rows') if r[0]}
rx = re.compile(r"File: (\S+?)(?:, Name: .*?)?, Attribute: (.*?)=(\S+)$")
cls = collections.defaultdict(lambda: collections.defaultdict(set))
n = 0
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    m = rx.match(l.strip())
    if not m: continue
    n += 1
    f, a, v = m.groups()
    stem, ext = (v.rsplit(".", 1) + [""])[:2]
    if ext.upper() == "ITM" and stem.upper() in keys: k = "ключ RT (не ITM)"
    elif f.upper().endswith(".CHU"): k = "UI (CHU)"
    elif f.upper().endswith((".GAM", ".CHR")): k = "GAM/CHR"
    else: k = "%s -> %s" % (f.rsplit(".", 1)[-1].upper(), ext.upper())
    cls[k][v.upper()].add(f.upper())
print("Разобрано строк:", n, "| ключей RT:", len(keys))
for k, d in sorted(cls.items(), key=lambda kv: -sum(len(s) for s in kv[1].values())):
    print("\n### %s: целей %d, пар файл-цель %d" % (k, len(d), sum(len(s) for s in d.values())))
    if k.startswith(("ключ RT", "UI", "GAM")): continue
    for v, s in sorted(d.items()):
        print(" ", v, "<-", ",".join(sorted(s))[:110], "(%d)" % len(s))
