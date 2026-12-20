#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_regress.py - регрессионные проверки ctx.py. Данные игры в репозиторий не кладутся: эталоны лежат у пользователя (--golden).
  запись эталонов:  py repo\\scripts\\us_regress.py --dir C:\\Games\\IWD2_Atlas_Tools --golden C:\\Games\\IWD2_Atlas_Tools\\golden --record
  проверка:         py repo\\scripts\\us_regress.py --dir ... --golden ...        (после каждой правки парсера/скрипта; различия = стоп)
Сравнивается полный вывод ctx.py (без строк с датой/временем). Любое различие печатается первыми строками diff."""
import argparse, difflib, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
CASES = {  # имя -> аргументы ctx.py после --dir/--out
    "boss_AR6050_cr22": ["boss", "AR6050", "--cr", "22"],
    "forest_cr12": ["forest", "--cr", "12"],
    "refs_00POTN26": ["refs", "00POTN26"],
    "dangling": ["dangling"],
    "get_60SASHKA": ["get", "60SASHKA"],
    "get_00POTN26": ["get", "00POTN26"],
    "get_50VENL2A": ["get", "50VENL2A"],
    "impact_60SASHKA": ["impact", "60SASHKA"],
    "impact_00POTN26": ["impact", "00POTN26"],
    "similar_00POTN26": ["similar", "00POTN26"],
    "script_60ATALA": ["script", "60ATALA"],
    "chain_00AHI50B": ["chain", "00AHI50B"],
    "var_WerewolfForm": ["var", "WerewolfForm"],
    "sql_counts": ["sql", "select (select count(*) from cre) cre,(select count(*) from cre_item) cre_item,(select count(*) from cre_effect) cre_effect,(select count(*) from e.itm) itm,(select count(*) from s.spl) spl,(select count(*) from e.sto) sto,(select count(*) from e.are) are"],
}
ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True); ap.add_argument("--golden", required=True); ap.add_argument("--record", action="store_true")
ap.add_argument("--only", default=""); a = ap.parse_args()
os.makedirs(a.golden, exist_ok=True)
bad = 0
def norm(t): return [l for l in t.splitlines() if not any(x in l for x in ("built_at", "сборки:", "Сформировано"))]
for name, args in CASES.items():
    if a.only and name not in a.only.split(","): continue
    p = subprocess.run([sys.executable, os.path.join(H, "ctx.py"), "--dir", a.dir] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout
    gp = os.path.join(a.golden, name + ".md")
    if p.returncode or not out.strip():
        print(f"FAIL {name}: код {p.returncode} {p.stderr[-300:]}"); bad += 1; continue
    if a.record:
        open(gp, "w", encoding="utf-8").write(out); print(f"записан {name} ({len(out.splitlines())} строк)"); continue
    if not os.path.isfile(gp): print(f"НЕТ ЭТАЛОНА {name} (запустите с --record)"); bad += 1; continue
    old = norm(open(gp, encoding="utf-8").read()); new = norm(out)
    if old == new: print(f"ok   {name}")
    else:
        bad += 1; d = list(difflib.unified_diff(old, new, "эталон", "сейчас", lineterm="", n=0))
        print(f"DIFF {name}: {len(d)} строк различий"); print("\n".join(d[:12]))
sys.exit(1 if bad else 0)
