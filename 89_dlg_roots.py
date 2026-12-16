# -*- coding: utf-8 -*-
"""89: корни и сироты диалога в override и в BIF (оригинал), для сравнения. Ничего не меняет.
py 89_dlg_roots.py "C:\\Games\\Icewind Dale 2 (ReBuild)" out_run 41ZACK 41NATE
Выход: консоль + out_run\\dlg_roots.txt. Корень = состояние с триггером; сирота = не корень и нет входящих переходов в файле.
Формат DLG V1 [H: IESDP, сверить]: заголовок 0x34, состояние 16 байт (strref, первый переход, число, триггер), переход 32 байта."""
import os, sys, struct
DLG = 0x3F3
def z(b): return b.split(b"\0")[0].decode("latin1")
def parse(d, self_name):
    if d[:4] != b"DLG ": return None
    ns, os_, nt, ot, osr, nsr, otr, ntr, oa, na, fl = struct.unpack_from("<11I", d, 8)
    trg = []
    for i in range(nsr):
        o, l = struct.unpack_from("<II", d, osr + 8 * i); trg.append(d[o:o + l].decode("latin1").replace("\r", "").replace("\n", " ").strip())
    st, inbound = [], set()
    for i in range(ns):
        sref, ft, cnt, ti = struct.unpack_from("<IIII", d, os_ + 16 * i)
        for j in range(ft, ft + cnt):
            fl2, tx, jn, tri, ai, rs, nxt = struct.unpack_from("<IIIII8sI", d, ot + 32 * j)
            if not (fl2 & 8) and z(rs).upper() in ("", self_name.upper()): inbound.add(nxt)
        st.append((i, sref, ti))
    roots = [(i, trg[ti] if 0 <= ti < len(trg) else "?") for i, s, ti in st if ti != 0xFFFFFFFF]
    rs_ = {i for i, _ in roots}
    orph = [i for i, s, ti in st if i not in rs_ and i not in inbound]
    return ns, roots, orph
def main():
    if len(sys.argv) < 4: print(__doc__); return
    game, out = sys.argv[1:3]; want = [w.upper() for w in sys.argv[3:]]; os.makedirs(out, exist_ok=True)
    key = open(os.path.join(game, "chitin.key"), "rb").read()
    sig, ver, nbif, nres, ofb, ofr = struct.unpack_from("<4s4sIIII", key, 0)
    bifs = []
    for i in range(nbif):
        ln, off, nl, loc = struct.unpack_from("<IIHH", key, ofb + 12 * i)
        bifs.append(key[off:off + nl].split(b"\0")[0].decode("latin1").replace("\\", os.sep))
    res = {}
    for i in range(nres):
        nm, tp, loc = struct.unpack_from("<8sHI", key, ofr + 14 * i)
        if tp == DLG and z(nm).upper() in want: res[z(nm).upper()] = (loc >> 20, loc & 0x3FFF)
    lines = []
    for w in want:
        srcs = []
        for f in os.listdir(os.path.join(game, "override")):
            if os.path.splitext(f)[0].upper() == w and f.lower().endswith(".dlg"):
                srcs.append(("override", open(os.path.join(game, "override", f), "rb").read()))
        if w in res:
            bi, fi = res[w]; d = open(os.path.join(game, bifs[bi]), "rb").read()
            nf, nt, ofe = struct.unpack_from("<III", d, 8)
            loc, off, size, tp, _ = struct.unpack_from("<IIIHH", d, ofe + 16 * fi); srcs.append(("BIF", d[off:off + size]))
        for layer, d in srcs:
            r = parse(d, w)
            if r is None: lines.append("%s [%s]: не DLG" % (w, layer)); continue
            ns, roots, orph = r
            lines.append("%s [%s]: состояний %d" % (w, layer, ns))
            lines.append("  корни: " + "; ".join("s%d{%s}" % (i, t[:70]) for i, t in roots))
            lines.append("  сироты: " + (", ".join("s%d" % i for i in orph) or "-"))
        if not srcs: lines.append("%s: нет ни в override, ни в BIF" % w)
    txt = "\n".join(lines); print(txt); open(os.path.join(out, "dlg_roots.txt"), "w", encoding="utf-8").write(txt)
if __name__ == "__main__": main()
