#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_dlg_check.py - ТОЛЬКО ЧТЕНИЕ. Сверка разбора DLG из игры (atlas_dlg.db) со старыми таблицами atlas_links.db (link_dlg_var, link_dlg_goto).
Сравнивается по диалогам, есть в обеих базах: множества (переменная, область, доступ) и число переходов в другие диалоги. Верен файл.
Запуск: py repo\\scripts\\us_dlg_check.py --dir C:\\Games\\IWD2_Atlas_Tools [--n 30]"""
import argparse, collections, os, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--dir", required=True); ap.add_argument("--n", type=int, default=30); a = ap.parse_args()
u = lambda n: "file:%s?mode=ro" % os.path.join(a.dir, n).replace("\\", "/")
d = sqlite3.connect(u("atlas_dlg.db"), uri=True); d.execute("attach database ? as l", (u("atlas_links.db"),))
new_set = {r[0].upper() for r in d.execute("select res from dlg_file")}
old_set = {r[0].upper() for r in d.execute("select distinct dlg from l.link_dlg_var union select distinct dlg from l.link_dlg_goto union select distinct dlg from l.link_dlg_effect")}
print(f"# Сверка DLG-разбор ↔ legacy link_dlg_*\n\nДиалогов в новом: {len(new_set)}; в старых таблицах: {len(old_set)}; только в старых: {sorted(old_set-new_set)[:20]}; только в новом: {len(new_set-old_set)} {sorted(new_set-old_set)[:20]}\n")
new = collections.defaultdict(set); old = collections.defaultdict(set)
for res, kind, val, ex in d.execute("select upper(res), kind, upper(val), upper(extra) from dlg_ref where kind in ('var_read','var_write','timer')"):
    new[res].add((val, ex))
for dlg, var, sc in d.execute("select upper(dlg), upper(var), upper(scope) from l.link_dlg_var"): old[dlg].add((var, sc))
both = new_set & old_set; diff = []; c = n_ = o_ = 0
for r in sorted(both):
    n, o = new[r], old[r]; n_ += len(n); o_ += len(o); c += len(n & o)
    if n != o: diff.append((r, sorted(n - o), sorted(o - n)))
print(f"Пар (переменная, область) без учёта доступа: новый {n_}, старый {o_}, совпало {c}. Диалогов с расхождением: {len(diff)} из {len(both)}\n")
print("| диалог | только в новом | только в старом |\n|---|---|---|")
for r, nn, oo in diff[:a.n]: print(f"| {r} | {nn[:4]} | {oo[:4]} |")
if len(diff) > a.n: print(f"\n… ещё {len(diff)-a.n}")
gn = collections.Counter(); go = collections.Counter(); kn = collections.Counter(); ko = collections.Counter()
for r, e, nd in d.execute("select upper(res), is_end, upper(next_dlg) from dlg_trans"):
    gn[r] += 1; kn['end' if e else ('same' if nd == r else 'extern')] += 1
for r, t, td in d.execute("select upper(dlg), target_type, upper(target_dlg) from l.link_dlg_goto"):
    go[r] += 1; ko[t] += 1
gd = [(r, gn[r], go[r]) for r in sorted(both) if gn[r] != go[r]]
print(f"\nПереходов всего (все виды; в старых: exit+goto+…): диалогов с разным числом {len(gd)} из {len(both)}; примеры (диалог, новый, старый): {gd[:10]}")
print(f"Виды переходов: новый {dict(kn)}; старый {dict(ko)}")
