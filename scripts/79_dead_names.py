#!/usr/bin/env python3
# 79_dead_names.py: сверка имён в условиях Dead("...") блока, который ставит флаг, с актёрами ARE области.
#   py 79_dead_names.py --links atlas_links.db --export RAW --area AR1002 --flag AR1002_GOBLINS_CLEAR [--out x.md]
# Вывод: имена из условия, которых нет среди актёров ARE (флаг может не встать [H]), и актёры области с «gobl»/«sapper» в имени, не вошедшие в условие.
import argparse, os, re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); ap.add_argument("--export", required=True)
ap.add_argument("--area", required=True); ap.add_argument("--flag", required=True); ap.add_argument("--script"); ap.add_argument("--out"); a = ap.parse_args()
L = sqlite3.connect(a.links); sc = (a.script or a.area).upper()
r = L.execute("select rel_path,sha1 from res_current where resref=? and ext in ('.baf','.bcs') order by (ext='.baf') desc", (sc,)).fetchone()
if not r: sys.exit("скрипт %s не найден в res_current" % sc)
txt = open(os.path.join(a.export, r[0]), "rb").read().decode("cp1251", "replace")
blocks = re.findall(r"IF\b.*?\bEND\b", txt, re.S)
fl = re.compile(r'SetGlobal\(\s*"%s"\s*,\s*"GLOBAL"\s*,\s*1\s*\)' % re.escape(a.flag), re.I)
hit = [b for b in blocks if fl.search(b)]
out = []; p = out.append
p("# Сверка Dead(...) и актёров ARE: %s / флаг %s" % (a.area, a.flag)); p("Скрипт %s (%s, sha1 %s). Метки: [F] из файла/БД, [H] гипотеза." % (sc, r[0], r[1][:10]))
if not hit: p("\nБлок, ставящий флаг=1, не найден [?]"); print("\n".join(out)); sys.exit()
b = hit[0]
names = re.findall(r'Dead\(\s*"([^"]+)"\s*\)', b); obj = re.findall(r'Dead\(\s*(\[[^\]]*\](?:\[[^\]]*\])?)\s*\)', b)
actors = [x[0] for x in L.execute("select name from link_are_actor where upper(area)=?", (a.area.upper(),)) if x[0]]
aset = {x.upper() for x in actors}
p("\nИмён Dead(\"…\") в условии: %d; объектных Dead([…]): %s [F]" % (len(names), ", ".join(obj) or "нет"))
p("Актёров ARE в области: %d (с именем) [F]" % len(actors))
miss = [n for n in names if n.upper() not in aset]
p("\n## Имена из условия без актёра ARE (%d) [F; следствие для флага — [H]]" % len(miss))
for n in miss: p("- " + n)
inc = {n.upper() for n in names}
extra = [x for x in actors if re.search(r"gobl|sapper|archer", x, re.I) and x.upper() not in inc]
p("\n## Актёры области с «gobl/sapper/archer» в имени, не вошедшие в условие (%d) [F]" % len(extra))
for n in extra[:60]: p("- " + n)
dup = sorted({n for n in names if names.count(n) > 1})
if dup: p("\n## Повторы имён в условии [F]: " + ", ".join(dup))
txt_out = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt_out); print("записано", a.out)
else: print(txt_out)
