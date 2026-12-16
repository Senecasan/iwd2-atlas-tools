# -*- coding: utf-8 -*-
"""92: двери и контейнеры ARE рядом с заданной точкой (M6, поиск преград вокруг предмета). Только чтение.
py 92_are_near.py "C:\\Games\\Icewind Dale 2 (ReBuild)\\override\\AR4102.are" --x 175 --y 2171 [--top 12] [--out out_run]
Выход: консоль + out_run\\are_near_<AREA>.txt.
Формат ARE V9.1 (IWD2) [H: смещения записей сверены с дампами Near Infinity AR6000_Door2 и AR4102 TreasuryCrate5, но не с IESDP]:
  дверь 0xC8 байт: имя 0x00(32), флаги 0x28, bbox закрытая 0x40 (L,T,R,B по 2), trap det 0x6C, rem 0x6E, trapped 0x70, launch X/Y 0x74/0x76, key 0x78(8), script 0x80(8), lock 0x8C, travel 0x9C(24);
  контейнер 0xC0 байт: имя 0x00, X/Y 0x20/0x22, тип 0x24, lock 0x26, флаги 0x28, trap det/rem 0x2C/0x2E, trapped 0x30, bbox 0x38, число предметов 0x44, key 0x78.
Расположение списков в заголовке не используется: двери ищутся как последовательность записей, чьё имя начинается с имени области;
контейнеры - как самая длинная правдоподобная цепочка записей [H]. Если чего-то нет в выводе, пришлите дамп из Near Infinity."""
import os, sys, struct, argparse, re
def z(b): return b.split(b"\0")[0].decode("latin1")
NAME = re.compile(r"^[A-Za-z0-9_\-]{3,32}$")
def doors(d, area):
    best = []
    for o in range(0x40, min(len(d) - 200, 0x400000), 4):
        if not d[o:o + len(area)].upper() == area.upper().encode("latin1"): continue
        recs, p = [], o
        while p + 200 <= len(d) and z(d[p:p + 32]).upper().startswith(area.upper()):
            recs.append(p); p += 200
        if len(recs) > len(best): best = recs
    out = []
    for p in best:
        L, T, R, B = struct.unpack_from("<4h", d, p + 0x40)
        fl, = struct.unpack_from("<I", d, p + 0x28)
        out.append(dict(name=z(d[p:p + 32]), flags=fl, lock=struct.unpack_from("<I", d, p + 0x8C)[0], key=z(d[p + 0x78:p + 0x80]), script=z(d[p + 0x80:p + 0x88]),
                        trapped=struct.unpack_from("<H", d, p + 0x70)[0], trem=struct.unpack_from("<H", d, p + 0x6E)[0], box=(L, T, R, B),
                        launch=struct.unpack_from("<2h", d, p + 0x74), travel=z(d[p + 0x9C:p + 0xB4])))
    return out
def plaus(d, p):
    if p < 0 or p + 192 > len(d): return None
    nm = z(d[p:p + 32])
    if not NAME.match(nm): return None
    x, y, tp, lk, fl = struct.unpack_from("<hhHHI", d, p + 0x20)
    if not (0 <= x < 30000 and 0 <= y < 30000 and 0 <= tp < 20 and lk <= 400 and fl < 0x10000): return None
    L, T, R, B = struct.unpack_from("<4h", d, p + 0x38)
    if not (0 <= L <= R < 30000 and 0 <= T <= B < 30000): return None
    return dict(name=nm, xy=(x, y), type=tp, lock=lk, flags=fl, box=(L, T, R, B), key=z(d[p + 0x78:p + 0x80]),
                trapped=struct.unpack_from("<H", d, p + 0x30)[0], tdet=struct.unpack_from("<H", d, p + 0x2C)[0], trem=struct.unpack_from("<H", d, p + 0x2E)[0], nitems=struct.unpack_from("<I", d, p + 0x44)[0])
def containers(d):
    best = []
    for o in range(0x40, len(d) - 192, 4):
        if plaus(d, o) is None: continue
        recs, p = [], o
        while plaus(d, p) is not None and len(recs) < 400: recs.append(p); p += 192
        if len(recs) > len(best): best = recs
    return [plaus(d, p) for p in best]
def dist(box, x, y):
    L, T, R, B = box; dx = max(L - x, 0, x - R); dy = max(T - y, 0, y - B); return (dx * dx + dy * dy) ** 0.5
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("are"); ap.add_argument("--x", type=int, required=True); ap.add_argument("--y", type=int, required=True)
    ap.add_argument("--top", type=int, default=12); ap.add_argument("--out", default="out_run"); a = ap.parse_args()
    d = open(a.are, "rb").read(); area = os.path.splitext(os.path.basename(a.are))[0]
    if d[:4] != b"AREA": print("не ARE"); return
    D, C = doors(d, area), containers(d)
    L = ["# %s рядом с (%d,%d) [H: эвристика, сверить с Near Infinity]" % (area, a.x, a.y), "дверей найдено %d, контейнеров %d" % (len(D), len(C)), "",
         "## Двери (по расстоянию до bbox закрытой двери): имя | locked | lock | key | script | trapped/rem | bbox | launch | travel | dist"]
    for r in sorted(D, key=lambda r: dist(r["box"], a.x, a.y))[:a.top]:
        L.append("%s | %s | %d | %s | %s | %d/%d | %s | %s | %s | %.0f" % (r["name"], "Y" if r["flags"] & 1 else "n", r["lock"], r["key"] or "-", r["script"] or "-", r["trapped"], r["trem"], r["box"], r["launch"], r["travel"] or "-", dist(r["box"], a.x, a.y)))
    L += ["", "## Контейнеры: имя | тип | locked | lock | key | trapped/det/rem | предметов | dist"]
    for r in sorted(C, key=lambda r: dist(r["box"], a.x, a.y))[:a.top]:
        L.append("%s | %d | %s | %d | %s | %d/%d/%d | %d | %.0f" % (r["name"], r["type"], "Y" if r["flags"] & 1 else "n", r["lock"], r["key"] or "-", r["trapped"], r["tdet"], r["trem"], r["nitems"], dist(r["box"], a.x, a.y)))
    t = "\n".join(L); os.makedirs(a.out, exist_ok=True); open(os.path.join(a.out, "are_near_%s.txt" % area), "w", encoding="utf-8").write(t); print(t)
if __name__ == "__main__": main()
