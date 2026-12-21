#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_key_index.py - ТОЛЬКО ЧТЕНИЕ. Индекс ресурсов BIF по chitin.key -> atlas_bif.db (таблица bif_res).
Нужен, чтобы отличать «предмета нет нигде» от «предмет в BIF». Содержимое BIF не читает, только имена.
Запуск: py scripts\\us_key_index.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --out C:\\Games\\IWD2_Atlas_Tools\\atlas_bif.db
"""
import argparse, os, sqlite3, struct, sys
# Типы ресурсов KEY по IESDP (21.12: прежние 0x3E8 BMP/0x3EA WAV/0x3EB WFX были сдвинуты; на ITM/SPL/BCS/IDS/CRE/ARE/DLG/2DA/GAM/STO/WMP/EFF/VVC/PRO не влияли) [I]
TYPES = {0x1:"BMP",0x2:"MVE",0x4:"WAV",0x5:"WFX",0x6:"PLT",0x3E8:"BAM",0x3E9:"WED",0x3EA:"CHU",0x3EB:"TIS",0x3EC:"MOS",0x3ED:"ITM",0x3EE:"SPL",
         0x3EF:"BCS",0x3F0:"IDS",0x3F1:"CRE",0x3F2:"ARE",0x3F3:"DLG",0x3F4:"2DA",0x3F5:"GAM",0x3F6:"STO",0x3F7:"WMP",0x3F8:"EFF",
         0x3FB:"VVC",0x3FC:"PRO",0x802:"TOH",0x803:"TOT"}
def parse(path):
    b = open(path, "rb").read()
    if b[:8] != b"KEY V1  ": raise SystemExit("СТОП: %s не KEY V1" % path)
    nb, nr, ob, orr = struct.unpack_from("<IIII", b, 8)
    bifs = []
    for i in range(nb):
        ln, fo, fl, loc = struct.unpack_from("<IIHH", b, ob + 12 * i)
        bifs.append(b[fo:fo + fl].split(b"\0")[0].decode("latin1"))
    res = []
    for i in range(nr):
        name, typ, loc = struct.unpack_from("<8sHI", b, orr + 14 * i)
        res.append((name.split(b"\0")[0].decode("latin1").upper(), TYPES.get(typ, "0x%X" % typ), bifs[loc >> 20] if (loc >> 20) < len(bifs) else "?", loc & 0x3FFF))
    return res
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    res = parse(os.path.join(a.game, "chitin.key"))
    db = sqlite3.connect(a.out); db.execute("drop table if exists bif_res"); db.execute("create table bif_res(resref text, ext text, bif text, idx int)")
    db.executemany("insert into bif_res values(?,?,?,?)", res); db.execute("create index i on bif_res(resref, ext)"); db.commit()
    import collections; c = collections.Counter(r[1] for r in res)
    print("ресурсов в BIF по KEY:", len(res), dict(c.most_common(8)))
