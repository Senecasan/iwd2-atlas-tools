#!/usr/bin/env python3
# us_spl_check.py: read-only сверка раскладки SPL V2.0 по внутренним инвариантам файла (без внешней спецификации).
# Запуск: py us_spl_check.py --src <папка SPL> --db atlas_spl.db --out us_spl_check.md
import argparse, os, struct, sqlite3, collections
ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--db", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
u16 = lambda b, o: struct.unpack_from("<H", b, o)[0]; u32 = lambda b, o: struct.unpack_from("<I", b, o)[0]
C = collections.Counter(); ex = collections.defaultdict(list)
def bad(k, r):
    C[k] += 1
    if len(ex[k]) < 5: ex[k].append(r)
n = 0
for f in sorted(os.listdir(a.src)):
    if not f.upper().endswith(".SPL"): continue
    b = open(os.path.join(a.src, f), "rb").read(); r = f[:-4].upper()
    if b[:8] != b"SPL V2.0": bad("не V2.0", r); continue
    n += 1
    ab_off, ab_cnt, fx_off, c_first, c_cnt = u32(b, 0x64), u16(b, 0x68), u32(b, 0x6A), u16(b, 0x6E), u16(b, 0x70)
    if ab_off < 0x72: bad("ab_off<0x72", r)
    if ab_off + ab_cnt*40 > len(b): bad("ability за файлом", r); continue
    if fx_off != ab_off + ab_cnt*40: bad("fx_off != ab_off+40*cnt", r)
    nfx = (len(b) - fx_off) // 48 if fx_off <= len(b) else -1
    if fx_off <= len(b) and (len(b) - fx_off) % 48: bad("хвост не кратен 48", r)
    # эффекты: cast [c_first,c_first+c_cnt) + abilities [first,first+cnt) должны разбивать 0..nfx
    used = []; rng = [(c_first, c_cnt, "cast")]
    for i in range(ab_cnt):
        o = ab_off + i*40; rng.append((u16(b, o+32), u16(b, o+30), "ab%d" % i))
    for s, c, nm in rng:
        if c: used.append((s, s+c, nm))
        if s+c > nfx: bad("диапазон эффектов за файлом", r + ":" + nm)
    used.sort(); cur = 0
    for s, e, nm in used:
        if s < cur: bad("пересечение диапазонов эффектов", r)
        elif s > cur: bad("дыра в индексах эффектов", r)
        cur = max(cur, e)
    if cur != nfx: bad("сумма эффектов != размер файла", r + " %d/%d" % (cur, nfx))
db = sqlite3.connect(a.db)
L = ["# Сверка SPL V2.0 (внутренние инварианты) [F: файлы SPL слоя BIF+override]", "", "Файлов V2.0: %d" % n, "",
     "| Нарушение | Число | Примеры |", "|---|---|---|"]
for k in ["ab_off<0x72", "ability за файлом", "fx_off != ab_off+40*cnt", "хвост не кратен 48", "диапазон эффектов за файлом", "пересечение диапазонов эффектов", "дыра в индексах эффектов", "сумма эффектов != размер файла", "не V2.0"]:
    L.append("| %s | %d | %s |" % (k, C[k], ", ".join(ex[k])))
L += ["", "БД: эффектов %d; опкод >600/<0: %d; без имени: %d; уникальных опкодов %d" % (
    db.execute("select count(*) from spl_effect").fetchone()[0], db.execute("select count(*) from spl_effect where opcode>600 or opcode<0").fetchone()[0],
    db.execute("select count(*) from spl where name=''").fetchone()[0], db.execute("select count(distinct opcode) from spl_effect").fetchone()[0]), "",
    "Топ опкодов: " + str(db.execute("select opcode,count(*) from spl_effect group by 1 order by 2 desc limit 10").fetchall()), "",
    "Ожидание: 0 нарушений = раскладка (заголовок 0x64/0x68/0x6A/0x6E/0x70, ability 40 Б, effect 48 Б, ability+30/+32) согласована внутри файлов [I]; значения полей (школа, уровень) этим не проверяются [?]."]
open(a.out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
