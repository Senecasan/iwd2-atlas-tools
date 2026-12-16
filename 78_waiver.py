#!/usr/bin/env python3
# 78_waiver.py: «допуск» для переменных с блокирующим статусом: явное решение человека/анализа с меткой и источником. Таблица link_var_waivers в atlas_links.db.
#   py 78_waiver.py --links atlas_links.db --add MAGDR_DEAD --label I --reason "..." --evidence "finding_magdar_dead_typo_2026-11-21.md"
#   py 78_waiver.py --links atlas_links.db --list
#   py 78_waiver.py --links atlas_links.db --remove MAGDR_DEAD
import argparse, datetime, sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True)
ap.add_argument("--add"); ap.add_argument("--remove"); ap.add_argument("--list", action="store_true")
ap.add_argument("--label", default="I", choices=["F", "V", "I", "H"]); ap.add_argument("--reason", default=""); ap.add_argument("--evidence", default=""); a = ap.parse_args()
L = sqlite3.connect(a.links)
L.execute("create table if not exists link_var_waivers(var text primary key, label text, reason text, evidence text, created text)")
if a.add:
    if not a.reason or not a.evidence: sys.exit("для --add нужны --reason и --evidence (без источника допуск не пишем)")
    L.execute("insert or replace into link_var_waivers values(?,?,?,?,?)", (a.add.upper(), a.label, a.reason, a.evidence, datetime.date.today().isoformat())); L.commit(); print("добавлено", a.add.upper())
if a.remove:
    L.execute("delete from link_var_waivers where var=?", (a.remove.upper(),)); L.commit(); print("удалено", a.remove.upper())
if a.list or not (a.add or a.remove):
    for r in L.execute("select var,label,reason,evidence,created from link_var_waivers order by var"): print(" | ".join(str(x) for x in r))
