#!/usr/bin/env python3
# us_atlas_ext.py v1: дополнительный разбор ITM / STO / ARE / CRE-имён в ОТДЕЛЬНУЮ atlas_ext.db.
# Только чтение игры, экспорта и atlas.db. Пишет лишь два файла: --db и --report.
# Слой: override > BIF (по chitin.key, 'BIF') > копия из экспорта ('export', запасной вариант).
# Смещения: IESDP ITM V2.0, STO V9.0, ARE V9.1 (секции spawn / rest: структуры ARE V1.0), CRE (имя 0x08).
#   py scripts\us_atlas_ext.py
import argparse, collections, hashlib, os, sqlite3, struct, sys

ap = argparse.ArgumentParser()
ap.add_argument("--export", default=r"C:\Games\IWD2_Atlas_Raw")
ap.add_argument("--game", default=r"C:\Games\Icewind Dale 2 (ReBuild)")
ap.add_argument("--atlas", default=r"C:\Games\IWD2_Atlas_Tools\atlas.db")
ap.add_argument("--db", default=r"C:\Games\IWD2_Atlas_Tools\atlas_ext.db")
ap.add_argument("--no-bif", action="store_true", help="не читать BIF (старое поведение: только override + копии экспорта)")
ap.add_argument("--report", default=r"C:\Games\IWD2_Atlas_Raw\us_atlas_ext.txt")
a = ap.parse_args()

EXT = (".itm", ".sto", ".are", ".cre")
SIG = {".itm": (b"ITM ", b"V2.0"), ".sto": (b"STOR", b"V9.0"), ".are": (b"AREA", b"V9.1"), ".cre": (b"CRE ", None)}
for d in (a.export, os.path.join(a.game, "override")):
    if not os.path.isdir(d): sys.exit("СТОП: нет папки " + d)

def u8(b, o): return b[o]
def u16(b, o): return struct.unpack_from("<H", b, o)[0]
def u32(b, o): return struct.unpack_from("<I", b, o)[0]
def s32(b, o): return struct.unpack_from("<i", b, o)[0]
def txt(b, o, n): return b[o:o + n].split(b"\0")[0].decode("cp1251", "replace").strip()
def ref(b, o): return txt(b, o, 8).upper()
def need(b, o, n):
    if o < 0 or o + n > len(b): raise ValueError("за пределами файла: 0x%X+%d" % (o, n))

# --- выбор файла на каждый ресурс
ov, ex = {}, collections.defaultdict(list)
for f in os.listdir(os.path.join(a.game, "override")):
    stem, e = os.path.splitext(f)
    if e.lower() in EXT: ov[(stem.upper(), e.lower())] = os.path.join(a.game, "override", f)
for root, dirs, fs in os.walk(a.export):
    dirs[:] = [d for d in dirs if "_old" not in d.lower() and "backup" not in d.lower()]
    for f in fs:
        stem, e = os.path.splitext(f)
        if e.lower() in EXT: ex[(stem.upper(), e.lower())].append(os.path.join(root, f))

def read(p):
    with open(p, "rb") as fh: return fh.read()

# --- BIF по KEY: слой BIF вместо ручных копий экспорта (override > BIF > export)
bif = {}
if not a.no_bif and os.path.isfile(os.path.join(a.game, "chitin.key")):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import us_key_index, us_bcs_parse as _B
    byb = {}
    for r_, e_, b_, i_ in us_key_index.parse(os.path.join(a.game, "chitin.key")):
        if "." + e_.lower() in EXT: byb.setdefault(b_, []).append((r_, "." + e_.lower(), i_))
    for b_, lst in byb.items():
        p_ = _B.ci_path(a.game, b_)
        if not p_: print("нет BIF:", b_); continue
        d_, err_ = _B.read_bif(p_, [i for _, _, i in lst])
        if err_: print(err_)
        for r_, e_, i_ in lst:
            if i_ in d_: bif[(r_, e_)] = (d_[i_], b_)

files = []  # (resref, ext, layer, path, data, n_export_variants)
for key in sorted(set(ov) | set(ex) | set(bif)):
    copies = sorted(ex.get(key, []), key=lambda p: ("override" in os.path.relpath(p, a.export).lower(), len(p), p))
    nvar = len({hashlib.sha1(read(p)).hexdigest() for p in copies})
    if key in ov: layer, path = "override", ov[key]; data = read(path)
    elif key in bif: layer, data, path = "BIF", bif[key][0], "BIF:" + bif[key][1]
    else: layer, path = "export", copies[0]; data = read(path)
    files.append((key[0], key[1], layer, path, data, nvar))

# --- TLK
tlk_path = next((p for p in [os.path.join(a.game, "dialog.tlk")] +
                 [os.path.join(r, f) for r, _, fs in os.walk(a.game) for f in fs if f.lower() == "dialog.tlk"]
                 if os.path.isfile(p)), None)
if not tlk_path: sys.exit("СТОП: dialog.tlk не найден в папке игры")
T = read(tlk_path); TN, TS = u32(T, 0x0A), u32(T, 0x0E)
def tlk(i):
    if i >= TN: return ""
    e = 0x12 + i * 26
    off, ln = u32(T, e + 0x12), u32(T, e + 0x16)
    return T[TS + off:TS + off + ln].decode("cp1251", "replace").replace("\0", "").strip()

if os.path.exists(a.db): os.remove(a.db)
db = sqlite3.connect(a.db)
db.executescript("""
create table res(resref text, ext text, layer text, path text, sha1 text, n_export_variants int);
create table itm(resref text primary key, name text, unid_name text, item_type int, price int, weight int, n_abilities int, description text);
create table itm_ability(resref text, ab int, attack_type int, location int, target int, target_count int, range int, speed int, charges int, depletion int);
create table itm_effect(resref text, grp text, ab int, seq int, opcode int, target int, power int, p1 int, p2 int, timing int, resist int,
  duration int, prob1 int, prob2 int, resource text, dice_thrown int, dice_sides int, save_type int, save_bonus int, special int);
create table sto(resref text primary key, type int, name text, flags int, sell_markup int, buy_markup int);
create table sto_sale(store text, seq int, item text, expiry int, charges1 int, charges2 int, charges3 int, flags int, stock int, infinite int);
create table sto_buys(store text, item_type int);
create table are(area text primary key, type_flags int, outdoor int, city int, forest int, dungeon int, rest_indoors int,
  area_flags int, rest_disabled int, avg_level int, script text);
create table are_spawn(area text, idx int, name text, x int, y int, n_count int, base_number int, frequency int, method int,
  max_creatures int, enabled int, schedule int, prob_day int, prob_night int);
create table are_spawn_cre(area text, idx int, slot int, ref text);
create table are_rest(area text, name text, n_count int, difficulty int, max_creatures int, enabled int, prob_day int, prob_night int);
create table are_rest_cre(area text, slot int, ref text);
create table cre_name(resref text primary key, name text, short_name text);
""")

def ins(t, *v): db.execute("insert into %s values(%s)" % (t, ",".join("?" * len(v))), v)

def do_itm(r, b):
    need(b, 0, 0x72)
    ab_off, ab_cnt, fx_off, eq_first, eq_cnt = u32(b, 0x64), u16(b, 0x68), u32(b, 0x6A), u16(b, 0x6E), u16(b, 0x70)
    ins("itm", r, tlk(u32(b, 0x0C)), tlk(u32(b, 0x08)), u16(b, 0x1C), s32(b, 0x34), u32(b, 0x4C), ab_cnt, tlk(u32(b, 0x54)))
    def fx(grp, ab, first, cnt):
        for i in range(cnt):
            o = fx_off + (first + i) * 48; need(b, o, 48)
            ins("itm_effect", r, grp, ab, i, u16(b, o), u8(b, o + 2), u8(b, o + 3), s32(b, o + 4), s32(b, o + 8), u8(b, o + 12),
                u8(b, o + 13), u32(b, o + 14), u8(b, o + 18), u8(b, o + 19), ref(b, o + 20), u32(b, o + 28), u32(b, o + 32),
                u32(b, o + 36), s32(b, o + 40), u32(b, o + 44))
    fx("equip", None, eq_first, eq_cnt)
    for i in range(ab_cnt):
        o = ab_off + i * 56; need(b, o, 56)
        ins("itm_ability", r, i, u8(b, o), u8(b, o + 2), u8(b, o + 12), u8(b, o + 13), u16(b, o + 14), u8(b, o + 18), u16(b, o + 34), u16(b, o + 36))
        fx("ability", i, u16(b, o + 32), u16(b, o + 30))

def do_sto(r, b):
    need(b, 0, 0x3C)
    ins("sto", r, u32(b, 8), tlk(u32(b, 12)), u32(b, 16), u32(b, 20), u32(b, 24))
    for i in range(u32(b, 0x30)):
        o = u32(b, 0x2C) + i * 4; need(b, o, 4); ins("sto_buys", r, u32(b, o))
    for i in range(u32(b, 0x38)):
        o = u32(b, 0x34) + i * 28; need(b, o, 28)
        ins("sto_sale", r, i, ref(b, o), u16(b, o + 8), u16(b, o + 10), u16(b, o + 12), u16(b, o + 14), u32(b, o + 16), u32(b, o + 20), u32(b, o + 24))

def do_are(r, b):
    need(b, 0, 0xD4)
    t, f = u16(b, 0x48), u32(b, 0x14)
    ins("are", r, t, t & 1, t >> 3 & 1, t >> 4 & 1, t >> 5 & 1, t >> 7 & 1, f, f >> 1 & 1, u16(b, 0x56), ref(b, 0xA4))
    for i in range(u32(b, 0x74)):
        o = u32(b, 0x70) + i * 0xC8; need(b, o, 0xC8)
        ins("are_spawn", r, i, txt(b, o, 32), u16(b, o + 32), u16(b, o + 34), u16(b, o + 0x74), u16(b, o + 0x76), u16(b, o + 0x78),
            u16(b, o + 0x7A), u16(b, o + 0x84), u16(b, o + 0x86), u32(b, o + 0x88), u16(b, o + 0x8C), u16(b, o + 0x8E))
        for s in range(10):
            x = ref(b, o + 0x24 + s * 8)
            if x: ins("are_spawn_cre", r, i, s, x)
    o = u32(b, 0xD0)
    if o:
        need(b, o, 0xE4)
        ins("are_rest", r, txt(b, o, 32), u16(b, o + 0x98), u16(b, o + 0x9A), u16(b, o + 0xA4), u16(b, o + 0xA6), u16(b, o + 0xA8), u16(b, o + 0xAA))
        for s in range(10):
            x = ref(b, o + 0x48 + s * 8)
            if x: ins("are_rest_cre", r, s, x)

def do_cre(r, b):
    need(b, 0, 0x10)
    ins("cre_name", r, tlk(u32(b, 8)), tlk(u32(b, 12)))

DO = {".itm": do_itm, ".sto": do_sto, ".are": do_are, ".cre": do_cre}
errors, done = [], collections.Counter()
for r, e, layer, path, b, nvar in files:
    sig, ver = SIG[e]
    ins("res", r, e, layer, path, hashlib.sha1(b).hexdigest(), nvar)
    db.execute("savepoint f")
    try:
        if b[:4] != sig or (ver and b[4:8] != ver): raise ValueError("сигнатура %r" % b[:8])
        DO[e](r, b); done[e, layer] += 1
    except Exception as x:
        db.execute("rollback to f"); errors.append((r + e, layer, str(x)))
    db.execute("release f")
db.commit()

# --- отчёт
out = []
def p(s=""): out.append(str(s))
def q(sql, args=()): return db.execute(sql, args).fetchall()
p("# us_atlas_ext v1. Слой указан в квадратных скобках. TLK: " + tlk_path)
p("\n## Разобрано (тип, слой): " + str(sorted(("%s %s" % k, v) for k, v in done.items())))
p("Ресурсов с разным содержимым в копиях экспорта: %d" % q("select count(*) from res where n_export_variants>1")[0][0])
p("\n## Ошибки разбора: %d (полный список)" % len(errors))
for x in errors: p("%s [%s] %s" % x)
p("\n## Проверка магазинов")
p("магазинов %d; строк продажи %d; из них бесконечных %d" % (q("select count(*) from sto")[0][0], q("select count(*) from sto_sale")[0][0], q("select count(*) from sto_sale where infinite=1")[0][0]))
p("флаг infinite вне 0/1: %d; предметов продажи без ITM: %d" % (q("select count(*) from sto_sale where infinite not in (0,1)")[0][0],
  q("select count(*) from sto_sale where item not in (select resref from itm)")[0][0]))

layer_of = {(r, e): l for r, e, l in q("select resref,ext,layer from res")}
p("\n## Области с флагом Forest (ARE 0x48 бит 4)")
for ar, lv, rd, sc in q("select area,avg_level,rest_disabled,script from are where forest=1 order by area"):
    p("\n%s [%s] ср.уровень=%d rest_disabled=%d скрипт=%s" % (ar, layer_of[ar, ".are"], lv, rd, sc))
    for kind, sql in (("spawn", "select c.ref,s.enabled,s.prob_day,s.prob_night from are_spawn_cre c join are_spawn s on s.area=c.area and s.idx=c.idx where c.area=? and c.slot<s.n_count"),
                      ("rest", "select c.ref,s.enabled,s.prob_day,s.prob_night from are_rest_cre c join are_rest s on s.area=c.area where c.area=? and c.slot<s.n_count")):
        rows = collections.Counter(q(sql, (ar,)))
        p("  %s: %s" % (kind, "; ".join("%s x%d (вкл=%d день=%d ночь=%d)" % (k[0], n, k[1], k[2], k[3]) for k, n in sorted(rows.items())) or "нет"))

# лечение: прямое (17 с p1>0 и типом 0..2 в младшем слове p2; типы 3..5; 98) и через SPL (по atlas.db)
HEAL = "((opcode=17 and ((p2&65535) between 3 and 5 or ((p2&65535)<=2 and (p1>0 or dice_thrown>0)))) or opcode=98)"
healspl = set()
if os.path.isfile(a.atlas):
    A = sqlite3.connect("file:%s?mode=ro" % a.atlas.replace("\\", "/"), uri=True)
    try: healspl = {x[0].upper() for x in A.execute("select distinct resref from spl_feature_blocks where " + HEAL.replace("(p2&65535)", "(parameter2&65535)").replace("p1>0", "parameter1 between 1 and 2147483647"))}
    except Exception as x: p("\n[?] atlas.db не прочитана: %s" % x)
else: p("\n[?] atlas.db не найдена: косвенное лечение через SPL не проверялось")

def fxline(x):
    return "    %s%s op%d p1=%d p2=%d timing=%d dur=%d dice=%dd%d res=%s prob=%d-%d" % (x[0], "" if x[1] is None else x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9] or "-", x[11], x[10])
FX = "select grp,ab,opcode,p1,p2,timing,duration,dice_thrown,dice_sides,resource,prob1,prob2 from itm_effect where resref=? order by grp,ab,seq"
direct = {x[0] for x in q("select distinct resref from itm_effect where " + HEAL + " or (opcode=500 and resource='MEHEALIN')")}  # MEHEALIN (IEex) = лечение, итог опкод 17 (реестр E7)
indirect = {r for r, res, op in q("select resref,resource,opcode from itm_effect where resource<>''") if res in healspl and op != 254} - direct
items = {r: (n or u, t, pr) for r, n, u, t, pr in q("select resref,name,unid_name,item_type,price from itm")}
p("\n## Лечебные предметы")
p("зелий (item_type=9): %d; с прямым лечением: %d; только через SPL [H]: %d; прочих типов с лечением: %d" % (
  sum(t == 9 for _, t, _ in items.values()), sum(items[r][1] == 9 for r in direct), sum(items[r][1] == 9 for r in indirect),
  sum(items[r][1] != 9 for r in direct | indirect)))
for r in sorted(direct | indirect, key=lambda r: (items[r][1] != 9, r)):
    n, t, pr = items[r]
    stores = q("select store,stock,infinite from sto_sale where item=? order by store", (r,))
    p("\n%s [%s] type=%d price=%d %s %s" % (r, layer_of[r, ".itm"], t, pr, n, "(прямое)" if r in direct else "(через SPL [H])"))
    if t == 9:
        for x in q(FX, (r,)): p(fxline(x))
        p("    магазины: %s" % (", ".join("%s:%s" % (s, "inf" if i else k) for s, k, i in stores) or "нет"))
rest = [r for r, (n, t, pr) in items.items() if t == 9 and r not in direct | indirect]
p("\n## Зелья без найденного лечения: %d (resref и опкоды)" % len(rest))
for r in sorted(rest):
    p("%s %s: %s" % (r, items[r][0], ",".join(sorted({"%d%s" % (x[2], ">" + x[9] if x[9] else "") for x in q(FX, (r,))}))))
db.close()
with open(a.report, "w", encoding="utf-8") as fh: fh.write("\n".join(out) + "\n")
print("готово: %s ; отчёт: %s (%d строк); ошибок разбора: %d" % (a.db, a.report, len(out), len(errors)))
