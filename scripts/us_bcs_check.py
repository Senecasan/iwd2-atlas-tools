#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_bcs_check.py - ТОЛЬКО ЧТЕНИЕ. Сверка нового разбора BCS (atlas_bcs.db) со старым BAF-экспортом (atlas_links.db: link_script_var).
Сравнивается по скриптам, которые есть в обеих базах: множества (переменная, область, доступ). Расхождения - к разбору, не к игре.
Запуск: py repo\\scripts\\us_bcs_check.py --dir C:\\Games\\IWD2_Atlas_Tools [--n 25]"""
import argparse, collections, os, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True); ap.add_argument("--n", type=int, default=25); a = ap.parse_args()
k = sqlite3.connect("file:%s?mode=ro" % os.path.join(a.dir, "atlas_bcs.db").replace("\\", "/"), uri=True)
k.execute("attach database ? as l", ("file:%s?mode=ro" % os.path.join(a.dir, "atlas_links.db").replace("\\", "/"),))
both = {r[0] for r in k.execute("select upper(s.res) from bcs_script s where upper(s.res) in (select distinct upper(resref) from l.link_script)")}
only_old = {r[0] for r in k.execute("select distinct upper(resref) from l.link_script")} - {r[0].upper() for r in k.execute("select res from bcs_script")}
print(f"# Сверка BCS-разбор ↔ BAF-экспорт\n\nСкриптов в обеих базах: {len(both)}; только в BAF-экспорте: {len(only_old)} {sorted(only_old)}; только в новом разборе: {sorted({r[0] for r in k.execute('select upper(res) from bcs_script')} - both)}\n")
new = collections.defaultdict(set); old = collections.defaultdict(set)
for res, kind, side, val, ext in k.execute("select upper(res), kind, side, upper(val), upper(extra) from bcs_ref where kind in ('var_read','var_write','timer')"):
    acc = "write" if kind == "var_write" or (kind == "timer" and side == "A") else "read"
    new[res].add((val, ext, acc))
for res, var, sc, acc in k.execute("select upper(script), var, scope, access from l.link_script_var"):
    old[res].add((var, sc, acc))
diff = []; tot_n = tot_o = tot_c = 0
for r in sorted(both):
    n, o = new[r], old[r]; tot_n += len(n); tot_o += len(o); tot_c += len(n & o)
    if n != o: diff.append((r, sorted(n - o), sorted(o - n)))
print(f"Пар (переменная, область, доступ): новый {tot_n}, старый {tot_o}, совпало {tot_c}. Скриптов с расхождением: {len(diff)} из {len(both)}\n")
print("| скрипт | только в новом | только в старом |\n|---|---|---|")
for r, nn, oo in diff[:a.n]: print(f"| {r} | {nn[:4]} | {oo[:4]} |")
if len(diff) > a.n: print(f"\n… ещё {len(diff)-a.n}")
