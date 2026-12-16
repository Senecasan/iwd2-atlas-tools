# -*- coding: utf-8 -*-
"""86: что лежит в BCS.BIF и не попало в экспорт BAF; где встречаются имена переменных.
Читает chitin.key и data\\BCS.BIF (BIFF V1, без сжатия). Ничего не меняет.
Запуск: py 86_bcs_scan.py "C:\\Games\\Icewind Dale 2 (ReBuild)" "C:\\Games\\IWD2_Atlas_Raw\\spec_export\\2_logic" out_run Koluhm_Dead AR5002_Visited Targos_Phase
Выход: out_run\\bcs_bif_list.csv (resref;size;baf;override), out_run\\bcs_var_hits.txt"""
import os, sys, struct, csv, re

BCS = 0x3EF

def main():
    if len(sys.argv) < 4: print(__doc__); return
    game, bafdir, out = sys.argv[1:4]; names = [n.lower() for n in sys.argv[4:]]
    os.makedirs(out, exist_ok=True)
    key = open(os.path.join(game, "chitin.key"), "rb").read()
    sig, ver, nbif, nres, ofb, ofr = struct.unpack_from("<4s4sIIII", key, 0)
    bifs = []
    for i in range(nbif):
        ln, off, nl, loc = struct.unpack_from("<IIHH", key, ofb + 12 * i)
        bifs.append(key[off:off + nl].split(b"\0")[0].decode("latin1").replace("\\", os.sep))
    res = []   # (name, bifidx, fileidx)
    for i in range(nres):
        nm, tp, loc = struct.unpack_from("<8sHI", key, ofr + 14 * i)
        if tp == BCS: res.append((nm.split(b"\0")[0].decode("latin1"), loc >> 20, loc & 0x3FFF))
    baf = {os.path.splitext(f)[0].upper() for f in os.listdir(bafdir) if f.lower().endswith(".baf")}
    ovr = {os.path.splitext(f)[0].upper() for f in os.listdir(os.path.join(game, "override")) if f.lower().endswith(".bcs")}
    cache, rows, hits = {}, [], []
    for nm, bi, fi in sorted(res):
        p = os.path.join(game, bifs[bi])
        if p not in cache:
            d = open(p, "rb").read()
            if d[:4] != b"BIFF": print("не BIFF V1:", p, d[:4]); cache[p] = None; continue
            nf, nt, ofe = struct.unpack_from("<III", d, 8); cache[p] = (d, ofe, nf)
        if cache[p] is None: continue
        d, ofe, nf = cache[p]
        if fi >= nf: continue
        loc, off, size, tp, _ = struct.unpack_from("<IIIHH", d, ofe + 16 * fi)
        body = d[off:off + size]; txt = body.decode("latin1")
        U = nm.upper()
        rows.append([U, size, int(U in baf), int(U in ovr)])
        low = txt.lower()
        for n in names:
            for m in re.finditer(re.escape(n), low):
                a = txt.rfind("AC", 0, m.start()); a = max(a, m.start() - 160)
                hits.append("%s | %s | ...%s..." % (n, U, re.sub(r"\s+", " ", txt[a:m.end() + 40])))
    with open(os.path.join(out, "bcs_bif_list.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(["resref", "size", "in_baf_export", "in_override"]); w.writerows(rows)
    open(os.path.join(out, "bcs_var_hits.txt"), "w", encoding="utf-8").write("\n".join(hits))
    miss = [r for r in rows if not r[2]]
    print("BCS в BIF: %d; без BAF в экспорте: %d; из них перекрыты override: %d" % (len(rows), len(miss), sum(r[3] for r in miss)))
    print("попаданий имён: %d (см. bcs_var_hits.txt)" % len(hits))

if __name__ == "__main__": main()
