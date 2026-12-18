#!/usr/bin/env python3
# atlas_spl.py: read-only разбор SPL V2.0 (IWD2) в atlas_spl.db. Смещения IESDP spl_v1 (V2.0 IWD2 использует ту же раскладку) [H: проверяется встроенными проверками].
# Запуск: py atlas_spl.py --src <папка с SPL> --tlk <dialog.tlk> --out atlas_spl.db
import argparse, os, sqlite3, struct, collections
ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True); ap.add_argument("--tlk", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
u8 = lambda b, o: b[o]; u16 = lambda b, o: struct.unpack_from("<H", b, o)[0]
u32 = lambda b, o: struct.unpack_from("<I", b, o)[0]; s32 = lambda b, o: struct.unpack_from("<i", b, o)[0]
ref = lambda b, o: b[o:o+8].split(b"\0")[0].decode("ascii", "replace").upper()
T = open(a.tlk, "rb").read(); TN, TS = u32(T, 0x0A), u32(T, 0x0E)
def tlk(i):
    if i >= TN: return ""
    e = 0x12 + i*26; off, ln = u32(T, e+0x12), u32(T, e+0x16)
    return T[TS+off:TS+off+ln].decode("cp1251", "replace").replace("\0", "").strip()
if os.path.exists(a.out): os.remove(a.out)
db = sqlite3.connect(a.out)
db.executescript("""
create table spl(resref text primary key, name text, spell_type int, level int, school int, flags int, n_abilities int, description text);
create table spl_ability(resref text, ab int, form int, location int, target int, target_count int, range int, min_level int, cast_time int, projectile int);
create table spl_effect(resref text, grp text, ab int, seq int, opcode int, target int, power int, p1 int, p2 int, timing int, resist int,
  duration int, prob1 int, prob2 int, resource text, dice_thrown int, dice_sides int, save_type int, save_bonus int, special int);
create index i_se on spl_effect(opcode); create index i_sr on spl_effect(resource);
""")
bad = collections.Counter(); n = 0
for f in sorted(os.listdir(a.src)):
    if not f.upper().endswith(".SPL"): continue
    b = open(os.path.join(a.src, f), "rb").read(); r = f[:-4].upper()
    if b[:8] != b"SPL V2.0" or len(b) < 0x72: bad["sig"] += 1; continue
    ab_off, ab_cnt, fx_off, c_first, c_cnt = u32(b, 0x64), u16(b, 0x68), u32(b, 0x6A), u16(b, 0x6E), u16(b, 0x70)
    db.execute("insert into spl values(?,?,?,?,?,?,?,?)", (r, tlk(u32(b, 0x08)), u16(b, 0x1C), u32(b, 0x34), u16(b, 0x30), u32(b, 0x18), ab_cnt, tlk(u32(b, 0x50))[:300]))
    def fx(grp, ab, first, cnt):
        for i in range(cnt):
            o = fx_off + (first+i)*48
            if o+48 > len(b): bad["fx_oob"] += 1; return
            db.execute("insert into spl_effect values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (r, grp, ab, i, u16(b, o), u8(b, o+2), u8(b, o+3), s32(b, o+4), s32(b, o+8), u8(b, o+12), u8(b, o+13), u32(b, o+14), u8(b, o+18), u8(b, o+19), ref(b, o+20), u32(b, o+28), u32(b, o+32), u32(b, o+36), s32(b, o+40), u32(b, o+44)))
    fx("cast", None, c_first, c_cnt)
    for i in range(ab_cnt):
        o = ab_off + i*40
        if o+40 > len(b): bad["ab_oob"] += 1; break
        db.execute("insert into spl_ability values(?,?,?,?,?,?,?,?,?,?)", (r, i, u8(b, o), u8(b, o+2), u8(b, o+12), u8(b, o+13), u16(b, o+14), u16(b, o+16), u16(b, o+18), u16(b, o+38)))
        fx("ability", i, u16(b, o+32), u16(b, o+30))
    n += 1
db.commit(); print("SPL:", n, dict(bad))
for q in ("select count(*) from spl_effect", "select opcode,count(*) from spl_effect group by 1 order by 2 desc limit 8",
          "select count(*) from spl_effect where opcode>600 or opcode<0", "select count(*) from spl where name=''",
          "select resref,name,level,school,n_abilities from spl where resref in ('SPWI305','SPWI114','SPPR101','SPIN227')"):
    print(q, db.execute(q).fetchall())
