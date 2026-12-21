#!/usr/bin/env python3
# us_coverage.py: read-only. Матрица покрытия: ресурсы игры (BIF по KEY + override) против разобранных в базах Атласа.
# Запуск: py us_coverage.py --game <папка игры> --dir <папка баз> --out us_coverage.md
import argparse, os, sqlite3, collections
ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--dir", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
# тип -> (база, таблица, колонка ключа, условие)
MAP = {"ITM": ("atlas_ext.db", "itm", "resref", "1"), "STO": ("atlas_ext.db", "sto", "resref", "1"),
       "ARE": ("atlas_are.db", "are_file", "res", "err=''"), "CRE": ("atlas_cre.db", "cre", "resref", "1"),
       "SPL": ("atlas_spl.db", "spl", "resref", "1"), "DLG": ("atlas_dlg.db", "dlg_file", "res", "err=''"),
       "BCS": ("atlas_bcs.db", "bcs_script", "res", "err=''"), "2DA": ("atlas_2da.db", "da_file", "res", "1"),
       "IDS": ("atlas_ids.db", "ids_file", "res", "err=''")}
def opendb(n):
    p = os.path.join(a.dir, n)
    return sqlite3.connect("file:%s?mode=ro" % p.replace("\\", "/"), uri=True) if os.path.exists(p) else None
bif = collections.defaultdict(set); k = opendb("atlas_bif.db")
if k:
    for r, e in k.execute("select resref, ext from bif_res"): bif[e.upper()].add(r.upper())
ovr = collections.defaultdict(set); od = os.path.join(a.game, "override")
for f in os.listdir(od):
    s, _, e = f.rpartition(".")
    if s: ovr[e.upper()].add(s.upper())
L = ["# Матрица покрытия: ресурсы игры и разобранное в Атласе [F: chitin.key, override, базы Атласа]", "",
     "| Тип | BIF | override | всего уник. | разобрано | не разобрано | примеры не разобранного | база.таблица |", "|---|---|---|---|---|---|---|---|"]
for t in sorted(set(bif) | set(ovr), key=lambda x: -len(bif[x] | ovr[x])):
    allr = bif[t] | ovr[t]; row = [t, str(len(bif[t])), str(len(ovr[t])), str(len(allr))]
    if t in MAP:
        dbn, tb, kc, cond = MAP[t]; d = opendb(dbn)
        try:
            got = {r.upper() for (r,) in d.execute("select %s from %s where %s" % (kc, tb, cond))} if d else None
        except sqlite3.Error as e: got = None
        if got is None: row += ["?", "?", "база не читается", "%s.%s" % (dbn, tb)]
        else:
            miss = sorted(allr - got); row += [str(len(allr & got)), str(len(miss)), ", ".join(miss[:5]), "%s.%s" % (dbn, tb)]
    else: row += ["-", "-", "разбора нет", ""]
    L.append("| " + " | ".join(row) + " |")
L += ["", "Примечание: «не разобрано» = ресурс есть в KEY или override, но нет строки в таблице. Для CRE/ARE/BCS/DLG/2DA/SPL ожидается 0; для типов без разбора (IDS, EFF, VVC, PRO, WMP, GAM, BMP, WAV…) пробел известен. Список примеров — первые 5, не полный счёт (правило 5)."]
open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L[:14]))
