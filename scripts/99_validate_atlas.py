#!/usr/bin/env python3
"""99_validate_atlas.py — проверки целостности atlas.db после пересборки.
Запуск: py 99_validate_atlas.py [путь_к_atlas.db] [путь_к_chitin.key]
Код возврата 1, если есть FAIL."""
import sqlite3, sys, struct

DB = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
KEY = sys.argv[2] if len(sys.argv) > 2 else None
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
con.text_factory = lambda b: b.decode("utf-8", "replace")
q = lambda s: con.execute(s).fetchall()
fails = 0
def check(ok, label, detail=""):
    global fails
    print(("OK   " if ok else "FAIL ") + label + (f" — {detail}" if detail else ""))
    fails += (not ok)

def constant(table, col):
    n, d = q(f'select count(*), count(distinct "{col}") from "{table}"')[0]
    return n > 1 and d <= 1, f"{table}.{col}: {d} уникальных из {n}"

for t, c in (("locations", "can_rest"), ("locations", "area_script"), ("are_doors", "is_locked"),
             ("are_doors", "has_trap"), ("items_stats", "effects"), ("creatures_stats", "hp")):
    bad, det = constant(t, c); check(not bad, f"колонка не константна: {t}.{c}", det if bad else "")

n_loc = q("select count(*) from locations")[0][0]
n_door = q("select count(*) from are_doors")[0][0]
check(n_door != n_loc, "are_doors не равна числу локаций (признак, что это входы)", f"двери={n_door}, локации={n_loc}")
REACH = ("select item_resref from store_items union select item_resref from are_ground_items "
         "union select item_resref from are_container_items")
unk_r = q(f"select count(*) from items_stats where name_source='none' and resref in ({REACH})")[0][0]
n_r = q(f"select count(*) from items_stats where resref in ({REACH})")[0][0]
check(unk_r / max(1, n_r) < 0.05, "достижимые предметы (магазин/земля/контейнер) без имени < 5%", f"{unk_r}/{n_r}")
unk_all = q("select count(*) from items_stats where name_source='none'")[0][0]
unk_all = q("select count(*) from items_stats where name_source='none'")[0][0]
n_nn = q("select count(*) from items_stats where name_source='noname'")[0][0]
print(f"INFO без имени в самом ITM (strref=FFFFFFFF): {n_nn}; strref есть, текста нет: {unk_all}")
if unk_r:
    for r in q(f"select resref from items_stats where name_source='none' and resref in ({REACH}) order by 1 limit 40"):
        print("     без имени, достижим:", r[0])
unk_l = q("select count(*) from locations where area_type='Неизвестно'")[0][0]
check(unk_l == 0, "нет типа 'Неизвестно' у локаций", str(unk_l))
tgt = q("select count(distinct target_area) from are_regions where target_area<>'' and target_area not in (select area_code from locations)")[0][0]
check(tgt == 0, "все цели переходов есть в locations", str(tgt))
orph = q("select count(*) from are_ground_items where item_resref not in (select resref from items_stats)")[0][0]
print(("OK   " if orph == 0 else "WARN ") + "предметы на земле есть в items_stats — " + str(orph) + " (ITM нет в игре: ссылка из ARE в пустоту [F])")
if orph:
    for r in q("select location,item_resref from are_ground_items where item_resref not in (select resref from items_stats)"):
        print("     ", r)
dl = q("select count(distinct dialogue_resref) from dialogues")[0][0]
has_dd = q("select count(*) from sqlite_master where name='dlg_dialogs'")[0][0]
dd = q("select count(*) from dlg_dialogs")[0][0] if has_dd else 0
print(f"INFO dialogues в БД: {dl}; dlg_dialogs (после 19+19b): {dd}")

if KEY:  # сверка с chitin.key
    d = open(KEY, "rb").read()
    _, _, nb, nr, ob, orr = struct.unpack("<4s4sIIII", d[:24])
    T = {0x3F2: "ARE", 0x3F1: "CRE", 0x3ED: "ITM", 0x3EE: "SPL", 0x3F6: "STO", 0x3F3: "DLG"}
    res = {v: set() for v in T.values()}
    for i in range(nr):
        n, t, _ = struct.unpack("<8sHI", d[orr + i * 14: orr + i * 14 + 14])
        if t in T: res[T[t]].add(n.split(b"\0")[0].decode("ascii", "replace").upper())
    for typ, sql in (("ARE", "select area_code from locations"), ("CRE", "select resref from creatures_stats"),
                     ("ITM", "select resref from items_stats"), ("SPL", "select resref from spells_stats"),
                     ("STO", "select resref from stores"), ("DLG", "select dlg from dlg_dialogs union select dialogue_resref from dialogues")):
        have = {r[0].upper() for r in q(sql) if r[0]}
        miss = res[typ] - have
        if typ == "ITM":  # 00CI*/00CW* — служебные предметы существ, 09 пропускает их намеренно
            miss = {x for x in miss if not x.startswith(("00CI", "00CW"))}
        if typ == "SPL":  # EFF* — служебные ресурсы эффектов, не заклинания [H: по имени, содержимое не проверено]
            skipped = {x for x in miss if x.startswith("EFF")}
            miss = miss - skipped
            print(f"INFO SPL: служебных EFF* исключено из проверки: {len(skipped)} (содержимое не проверялось)")
        check(not miss, f"все {typ} из BIF есть в БД", f"не хватает {len(miss)}: {sorted(miss)[:5]}")
sys.exit(1 if fails else 0)
