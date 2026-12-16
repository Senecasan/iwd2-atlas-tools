# -*- coding: utf-8 -*-
"""87: имена актёров из всех ARE (BIF + override; override главнее) -> are_actors.csv.
Движок по смерти существа с именем X пишет X_DEAD и _DEADX [V, GAM]; имя берётся из актёра ARE [F, AR1107 Koluhm].
ARE V9.1 (IWD2): актёры offset 0x64, число 0x68 (2 байта), запись 0x110 байт: имя 0x00(32), CRE 0x80(8), диалог 0x48(8).
Запуск: py 87_are_actors.py "C:\\Games\\Icewind Dale 2 (ReBuild)" out_run"""
import os, sys, struct, csv

ARE = 0x3F2

def z(b): return b.split(b"\0")[0].decode("latin1")

def actors(d):
    if d[:4] != b"AREA": return None
    ofs, = struct.unpack_from("<I", d, 0x64); n, = struct.unpack_from("<H", d, 0x68); r = []
    for i in range(n):
        b = ofs + 0x110 * i
        if b + 0x110 > len(d): break
        r.append((z(d[b:b + 32]), z(d[b + 0x80:b + 0x88]), z(d[b + 0x48:b + 0x50])))
    return r

def main():
    if len(sys.argv) < 3: print(__doc__); return
    game, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    key = open(os.path.join(game, "chitin.key"), "rb").read()
    _, _, nbif, nres, ofb, ofr = struct.unpack_from("<4s4sIIII", key, 0)
    bifs = []
    for i in range(nbif):
        ln, off, nl, loc = struct.unpack_from("<IIHH", key, ofb + 12 * i)
        bifs.append(key[off:off + nl].split(b"\0")[0].decode("latin1").replace("\\", os.sep))
    ov = os.path.join(game, "override")
    over = {os.path.splitext(f)[0].upper(): os.path.join(ov, f) for f in os.listdir(ov) if f.lower().endswith(".are")}
    rows, cache, seen = [], {}, set()
    for i in range(nres):
        nm, tp, loc = struct.unpack_from("<8sHI", key, ofr + 14 * i)
        if tp != ARE: continue
        name = z(nm).upper(); seen.add(name)
        if name in over: d, src = open(over[name], "rb").read(), "override"
        else:
            p = os.path.join(game, bifs[loc >> 20])
            if p not in cache: cache[p] = open(p, "rb").read()
            b = cache[p]; nf, nt, ofe = struct.unpack_from("<III", b, 8); fi = loc & 0x3FFF
            if fi >= nf: continue
            _, off, size, t, _ = struct.unpack_from("<IIIHH", b, ofe + 16 * fi); d, src = b[off:off + size], "BIF"
        for a in actors(d) or []: rows.append([name, src] + list(a))
    for name, p in over.items():
        if name not in seen:
            for a in actors(open(p, "rb").read()) or []: rows.append([name, "override_only"] + list(a))
    with open(os.path.join(out, "are_actors.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(["area", "layer", "actor_name", "cre", "dialogue"]); w.writerows(rows)
    cre = []; ovc = {os.path.splitext(f)[0].upper(): os.path.join(ov, f) for f in os.listdir(ov) if f.lower().endswith(".cre")}
    cseen = set()
    for i in range(nres):
        nm, tp, loc = struct.unpack_from("<8sHI", key, ofr + 14 * i)
        if tp != 0x3F1: continue
        name = z(nm).upper(); cseen.add(name)
        if name in ovc: d = open(ovc[name], "rb").read()
        else:
            p_ = os.path.join(game, bifs[loc >> 20])
            if p_ not in cache: cache[p_] = open(p_, "rb").read()
            b = cache[p_]; nf, nt, ofe = struct.unpack_from("<III", b, 8); fi = loc & 0x3FFF
            if fi >= nf: continue
            _, off, size, t, _ = struct.unpack_from("<IIIHH", b, ofe + 16 * fi); d = b[off:off + size]
        if d[:4] == b"CRE " and len(d) > 0x3B4: cre.append([name, z(d[0x394:0x3B4]), z(d[0x2AA:0x2CA]), z(d[0x2CA:0x2EA])])
    for name, p_ in ovc.items():
        if name not in cseen:
            d = open(p_, "rb").read()
            if d[:4] == b"CRE " and len(d) > 0x3B4: cre.append([name, z(d[0x394:0x3B4]), z(d[0x2AA:0x2CA]), z(d[0x2CA:0x2EA])])
    with open(os.path.join(out, "cre_names.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(["cre", "script_name", "death_set", "death_inc"]); w.writerows(cre)
    print("ARE: %d, актёров: %d, CRE: %d -> %s" % (len(seen | set(over)), len(rows), len(cre), out))

if __name__ == "__main__": main()
