#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_bif_extract.py - ТОЛЬКО ЧТЕНИЕ игры. Собирает «действующий слой» ресурсов типа(ов) в рабочую папку: сначала из BIF (по KEY), затем поверх файлы override
(override перекрывает BIF). Игру не меняет, пишет только в --out. Рядом кладёт layers.csv (resref;layer;has_bif).
Нужен, чтобы существующие парсеры (atlas_spl.py и др.) видели ВСЕ ресурсы, а не только лежащие в override.
Запуск: py repo\\scripts\\us_bif_extract.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --type SPL --out C:\\Games\\IWD2_Atlas_Raw\\merged\\SPL"""
import argparse, os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import us_key_index, us_bcs_parse as B
ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--type", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
ext = a.type.upper(); os.makedirs(a.out, exist_ok=True)
for f in os.listdir(a.out):
    if f.lower().endswith("." + ext.lower()) or f == "layers.csv": os.remove(os.path.join(a.out, f))
kres = us_key_index.parse(os.path.join(a.game, "chitin.key"))
by = {}
for r, e, b, i in kres:
    if e == ext: by.setdefault(b, []).append((r, i))
layer = {}; nb = 0
for b, lst in by.items():
    p = B.ci_path(a.game, b)
    if not p: print("нет BIF:", b); continue
    d, err = B.read_bif(p, [i for _, i in lst])
    if err: print(err)
    for r, i in lst:
        if i in d:
            open(os.path.join(a.out, r + "." + ext), "wb").write(d[i]); layer[r] = ["BIF", 0]; nb += 1
no = 0
od = os.path.join(a.game, "override")
for fn in os.listdir(od):
    if fn.lower().endswith("." + ext.lower()):
        r = os.path.splitext(fn)[0].upper(); had = r in layer
        shutil.copyfile(os.path.join(od, fn), os.path.join(a.out, r + "." + ext)); layer[r] = ["override", 1 if had else 0]; no += 1
with open(os.path.join(a.out, "layers.csv"), "w", encoding="utf-8") as f:
    f.write("resref;layer;has_bif\n")
    for r, (l, h) in sorted(layer.items()): f.write(f"{r};{l};{h}\n")
print(f"{ext}: из BIF {nb}, из override {no}, итого {len(layer)} файлов в {a.out}")
