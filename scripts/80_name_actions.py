#!/usr/bin/env python3
# 80_name_actions.py: может ли что-то убрать именованных существ без смерти (флаг Dead("...") не встанет)?
#  1) во всех текущих BAF/BCS/D ищет ActionOverride("<имя>", DestroySelf|EscapeArea*|ChangeEnemyAlly|...) и Deactivate("<имя>") по regex имён;
#  2) у скриптов актёров ARE указанных областей (имя по regex) ищет блоки с такими же действиями над собой.
#   py 80_name_actions.py --links atlas_links.db --export RAW --area AR1000 --area AR1002 ... [--pattern "gobl|sapper|archer"] [--out x.md]
import argparse, collections, hashlib, os, re, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); ap.add_argument("--export", required=True)
ap.add_argument("--area", action="append", required=True); ap.add_argument("--pattern", default=r"gobl|sapper|archer"); ap.add_argument("--max", type=int, default=40); ap.add_argument("--out"); a = ap.parse_args()
L = sqlite3.connect(a.links); nm = re.compile(a.pattern, re.I)
ACT = r"(?:DestroySelf|EscapeArea\w*|ChangeEnemyAlly|ChangeAIScript|MakeUnselectable|SetGlobal\(\s*\"[^\"]*DEAD)"
def rd(rel): return open(os.path.join(a.export, rel), "rb").read().decode("cp1251", "replace")
out = []; p = out.append
p("# Что может убрать именованных существ без смерти"); p("Паттерн имён: `%s`; области: %s. Метки: [F] файл/БД, [H] гипотеза. Допущение: имя Dead(\"…\") = имя актёра ARE [H]." % (a.pattern, ", ".join(a.area)))
# 1) ActionOverride/Deactivate по имени
pat1 = re.compile(r'ActionOverride\(\s*"([^"]+)"\s*,\s*(%s)\s*\(' % ACT.replace('SetGlobal\\(\\s*\\"[^\\"]*DEAD', "ZZZ_NEVER"), re.I)
pat2 = re.compile(r'Deactivate\(\s*"([^"]+)"\s*\)', re.I)
rows = L.execute("select resref,ext,rel_path from res_current where ext in ('.baf','.bcs','.d')").fetchall()
hits = []; scanned = 0
for res, ext, rel in rows:
    try: txt = rd(rel)
    except Exception: continue
    scanned += 1
    for i, line in enumerate(txt.splitlines(), 1):
        for m in list(pat1.finditer(line)) + list(pat2.finditer(line)):
            if nm.search(m.group(1)): hits.append((res + ext, i, line.strip()[:160]))
p("\n## 1. Действия по имени [F] (просмотрено файлов: %d; найдено: %d)" % (scanned, len(hits)))
if hits:
    p("| файл | строка | текст |\n|---|---|---|")
    for h in hits[:a.max]: p("| %s | %d | `%s` |" % h)
    if len(hits) > a.max: p("… ещё %d строк (--max)" % (len(hits) - a.max))
else: p("Не найдено.")
# 2) скрипты самих существ
scr = collections.defaultdict(set)
cols = ("scr_override", "scr_special3", "scr_special2", "scr_combat", "scr_movement", "scr_team", "scr_special1")
for ar in a.area:
    for r in L.execute("select name,%s from link_are_actor where upper(area)=?" % ",".join(cols), (ar.upper(),)):
        if r[0] and nm.search(r[0]):
            for s in r[1:]:
                if s: scr[s.upper()].add(ar.upper())
pat3 = re.compile(r"\b(%s)\b" % ACT, re.I)
p("\n## 2. Скрипты существ по паттерну имён: %d [F link_are_actor]" % len(scr)); seen = {}; found = 0
for s in sorted(scr):
    r = L.execute("select rel_path from res_current where resref=? and ext in ('.baf','.bcs') order by (ext='.baf') desc", (s,)).fetchone()
    if not r: p("- %s: исходник не найден [?]" % s); continue
    blocks = re.findall(r"IF\b.*?\bEND\b", rd(r[0]), re.S); hb = [b for b in blocks if pat3.search(b)]
    if not hb: continue
    for b in hb:
        k = hashlib.sha1(re.sub(r"\s+", " ", b).encode()).hexdigest()
        if k in seen: p("- %s (области %s): блок как в %s" % (s, ",".join(sorted(scr[s])), seen[k])); continue
        seen[k] = s; found += 1; p("\n### %s (области %s)\n```\n%s\n```" % (s, ",".join(sorted(scr[s])), b.strip()[:700]))
p("\nБлоков с действиями удаления/смены сторон в скриптах существ: %d (уникальных). [F]" % found)
t = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(t); print("записано", a.out)
else: print(t)
