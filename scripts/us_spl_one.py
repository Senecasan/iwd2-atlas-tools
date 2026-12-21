#!/usr/bin/env python3
# us_spl_one.py: read-only дамп структуры одного SPL V2.0 (заголовок, способности, диапазоны и опкоды эффектов).
# Запуск: py us_spl_one.py --src <папка SPL> --name SPWI805 --out us_spl_one.md
import argparse, os, struct
ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--name", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
u8 = lambda b, o: b[o]; u16 = lambda b, o: struct.unpack_from("<H", b, o)[0]; u32 = lambda b, o: struct.unpack_from("<I", b, o)[0]
ref = lambda b, o: b[o:o+8].split(b"\0")[0].decode("ascii", "replace")
b = open(os.path.join(a.src, a.name.upper() + ".SPL"), "rb").read()
ab_off, ab_cnt, fx_off, c_first, c_cnt = u32(b, 0x64), u16(b, 0x68), u32(b, 0x6A), u16(b, 0x6E), u16(b, 0x70)
nfx = (len(b) - fx_off) // 48
L = ["# SPL " + a.name, "", "размер %d; ab_off 0x%X; ab_cnt %d; fx_off 0x%X; эффектов в файле %d; cast: first %d cnt %d" % (len(b), ab_off, ab_cnt, fx_off, nfx, c_first, c_cnt), "",
     "| # | form | loc | target | first | cnt | range | min_lvl |", "|---|---|---|---|---|---|---|---|"]
for i in range(ab_cnt):
    o = ab_off + i*40
    L.append("| %d | %d | %d | %d | %d | %d | %d | %d |" % (i, u8(b, o), u8(b, o+2), u8(b, o+12), u16(b, o+32), u16(b, o+30), u16(b, o+14), u16(b, o+16)))
L += ["", "| idx | opcode | target | power | timing | duration | resource |", "|---|---|---|---|---|---|---|"]
for i in range(nfx):
    o = fx_off + i*48
    L.append("| %d | %d | %d | %d | %d | %d | %s |" % (i, u16(b, o), u8(b, o+2), u8(b, o+3), u8(b, o+12), u32(b, o+14), ref(b, o+20)))
open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("ok", a.out)
