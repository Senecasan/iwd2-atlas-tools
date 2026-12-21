#!/usr/bin/env python3
# us_are_levels.py: read-only. Пороги уровня области (ARE V9.1 байты 0x54, 0x55) + гистограмма масок Difficulty актёров (atlas_are.db).
# По iwd2r CGameArea::Unmarshal: ср. уровень партии >= [0x55] -> уровень 3 (маска 4); >= [0x54] -> уровень 2 (маска 2); иначе уровень 1 (маска 1).
# Запуск: py us_are_levels.py --game <папка игры> --db atlas_are.db --out us_are_levels.md
import argparse, os, sqlite3, collections
ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--db", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
db = sqlite3.connect(a.db); od = os.path.join(a.game, "override")
rows = []; thr = collections.Counter()
for f in sorted(os.listdir(od)):
    if not f.upper().endswith(".ARE"): continue
    b = open(os.path.join(od, f), "rb").read(0x60)
    if b[:8] != b"ARE V9.1": continue
    r = f[:-4].upper(); l2, l3 = b[0x54], b[0x55]; thr[(l2, l3)] += 1
    h = collections.Counter(d for (d,) in db.execute("select diff from are_actor where area=?", (r,)))
    rows.append((r, l2, l3, h))
L = ["# Пороги уровня области и маски Difficulty [F: override ARE, atlas_are.db]", "",
     "Правило (iwd2r `CGameArea::Unmarshal`, T3): ср. уровень партии >= байт 0x55 -> уровень 3 (бит 4); >= байт 0x54 -> уровень 2 (бит 2); иначе уровень 1 (бит 1); актёр создаётся, если `diff & бит`.", "",
     "Сочетания порогов (0x54,0x55): число областей", ""]
for k, v in sorted(thr.items(), key=lambda x: -x[1]): L.append("- %s: %d" % (str(k), v))
L += ["", "| ARE | 0x54 | 0x55 | актёры по diff |", "|---|---|---|---|"]
for r, l2, l3, h in rows:
    if h: L.append("| %s | %d | %d | %s |" % (r, l2, l3, ", ".join("%s:%d" % (k, v) for k, v in sorted(h.items()))))
tot = collections.Counter()
for r, l2, l3, h in rows: tot.update(h)
L += ["", "Всего по маскам: " + ", ".join("%s:%d" % (k, v) for k, v in sorted(tot.items()))]
open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("областей", len(rows), "актёров", sum(tot.values()))
