#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_itm_flags.py - ТОЛЬКО ЧТЕНИЕ. Флаги заголовка ITM (смещение 0x18) для override и BIF -> таблица itm_flags в atlas_bif.db.
Сначала запустите us_key_index.py (создаёт bif_res). Слой: override перекрывает BIF.
Запуск: py scripts\\us_itm_flags.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --db C:\\Games\\IWD2_Atlas_Tools\\atlas_bif.db
"""
import argparse, os, sqlite3, struct
def bif_item_flags(path, idxs):
    """BIFF V1: заголовок 20 байт (sig, ver, nfiles, ntilesets, offset записей); запись 16 байт: loc, off, size, type, unk."""
    out = {}
    with open(path, "rb") as f:
        h = f.read(20)
        if h[:4] != b"BIFF": return out
        nf, nt, fo = struct.unpack_from("<III", h, 8)
        ent = {}
        f.seek(fo); tab = f.read(16 * nf)
        for i in range(nf):
            loc, off, size, typ, _ = struct.unpack_from("<IIIHH", tab, 16 * i); ent[loc & 0x3FFF] = (off, size)
        for ix in idxs:
            if ix in ent and ent[ix][1] >= 0x1C:
                f.seek(ent[ix][0]); b = f.read(0x1C)
                if b[:4] == b"ITM ": out[ix] = struct.unpack_from("<I", b, 0x18)[0]
    return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--game", required=True); ap.add_argument("--db", required=True); a = ap.parse_args()
    db = sqlite3.connect(a.db); db.execute("drop table if exists itm_flags"); db.execute("create table itm_flags(resref text primary key, flags int, layer text)")
    n_b = n_o = 0; rows = {}
    by = {}
    for rr, bif, ix in db.execute("select resref, bif, idx from bif_res where ext='ITM'"): by.setdefault(bif, []).append((rr, ix))
    for bif, lst in by.items():
        p = os.path.join(a.game, bif.replace("\\", os.sep).replace("/", os.sep))
        if not os.path.isfile(p):
            alt = [x for x in os.listdir(os.path.dirname(p) or ".") if x.lower() == os.path.basename(p).lower()] if os.path.isdir(os.path.dirname(p)) else []
            if not alt: print("нет BIF:", p); continue
            p = os.path.join(os.path.dirname(p), alt[0])
        fl = bif_item_flags(p, [ix for _, ix in lst])
        for rr, ix in lst:
            if ix in fl: rows[rr] = (fl[ix], "BIF"); n_b += 1
    od = os.path.join(a.game, "override")
    for fn in os.listdir(od):
        if fn.lower().endswith(".itm"):
            with open(os.path.join(od, fn), "rb") as f: b = f.read(0x1C)
            if b[:4] == b"ITM " and len(b) >= 0x1C: rows[os.path.splitext(fn)[0].upper()] = (struct.unpack_from("<I", b, 0x18)[0], "override"); n_o += 1
    db.executemany("insert into itm_flags values(?,?,?)", [(k, v[0], v[1]) for k, v in rows.items()]); db.commit()
    print("флаги ITM: из BIF", n_b, "из override", n_o, "всего", len(rows))
