#!/usr/bin/env python3
# us_are_hdr.py: read-only. Проверка раскладки таблицы смещений ARE V9.1 (iwd2r CAreaFileOffsets, начало 0x64):
# актёры 0x64/0x68, спавн 0x70/0x74, точки входа 0x78/0x7C (запись 0x68 Б: имя 32 Б, x, y, facing). Если точки входа читаются
# осмысленно (имена, координаты внутри карты), то раскладка подтверждена и «спавн = 0» -- реальный факт.
# Запуск: py us_are_hdr.py --game <папка игры> --out us_are_hdr.md
import argparse, os, struct, collections
ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
od = os.path.join(a.game, "override"); rows = []; bad = collections.Counter(); sp_areas = 0; tot_entry = 0; tot_spawn = 0
for f in sorted(os.listdir(od)):
    if not f.upper().endswith(".ARE"): continue
    b = open(os.path.join(od, f), "rb").read()
    if b[:8] != b"AREAV9.1": bad["не V9.1"] += 1; continue
    r = f[:-4].upper()
    aoff, acnt = struct.unpack_from("<IH", b, 0x64); soff, scnt = struct.unpack_from("<II", b, 0x70); eoff, ecnt = struct.unpack_from("<II", b, 0x78)
    ok_e = eoff + ecnt * 0x68 <= len(b); ok_s = soff + scnt * 0xC8 <= len(b); ok_a = aoff + acnt * 0x110 <= len(b)
    if not (ok_a and ok_e and ok_s): bad["секция за файлом"] += 1
    ents = []
    if ok_e:
        for i in range(min(ecnt, 3)):
            o = eoff + i * 0x68; nm = b[o:o+32].split(b"\0")[0].decode("cp1251", "replace"); x, y, fc = struct.unpack_from("<HHI", b, o + 0x20); ents.append("%s(%d,%d,f%d)" % (nm, x, y, fc))
    tot_entry += ecnt; tot_spawn += scnt; sp_areas += scnt > 0
    rows.append((r, len(b), aoff, acnt, soff, scnt, eoff, ecnt, "; ".join(ents)))
L = ["# Проверка таблицы смещений ARE V9.1 [F: override ARE; раскладка iwd2r T3]", "",
     "Областей: %d; точек входа всего: %d; точек спавна всего: %d (в областях: %d); нарушений: %s" % (len(rows), tot_entry, tot_spawn, sp_areas, dict(bad)), "",
     "| ARE | размер | актёры off/cnt | спавн off/cnt | вход off/cnt | первые точки входа |", "|---|---|---|---|---|---|"]
for r in rows[:25]: L.append("| %s | %d | 0x%X/%d | 0x%X/%d | 0x%X/%d | %s |" % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8]))
open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L[:4]))
