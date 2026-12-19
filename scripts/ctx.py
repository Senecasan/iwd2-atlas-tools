#!/usr/bin/env python3
# ctx.py: единая точка входа Atlas. Подключает базы ТОЛЬКО на чтение, строит временные представления, выдаёт пакеты контекста.
#   py ctx.py --dir C:\Games\IWD2_Atlas_Tools boss AR6050 --cr 22 [--ref 60GUARDI]
#   py ctx.py --dir ... forest [--cr 10]      # сценарий «монстр в лес»
#   py ctx.py --dir ... sql "select ..."       # произвольный запрос
# Файлы в --dir: atlas_cre.db, atlas_ext.db, atlas_links.db, atlas_spl.db (atlas.db необязателен).
import argparse, os, sqlite3, sys, types, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas_build as B

ap = argparse.ArgumentParser(); ap.add_argument("--dir", default="."); ap.add_argument("--out", default=""); ap.add_argument("--normal", action="store_true")  # XP: по умолчанию HoF (CR+10), --normal = обычная сложность  # --out: писать файл сразу в UTF-8 (в PowerShell перенаправление портит кодировку)
sp = ap.add_subparsers(dest="cmd", required=True)
p = sp.add_parser("boss"); p.add_argument("area"); p.add_argument("--cr", type=int, required=True); p.add_argument("--ref", default="")
p = sp.add_parser("forest"); p.add_argument("--cr", type=int, default=0)
p = sp.add_parser("refs"); p.add_argument("resref")
p = sp.add_parser("dangling")
p = sp.add_parser("manifest")
p = sp.add_parser("sql"); p.add_argument("query")
a = ap.parse_args()
if a.normal: B.XP_OFF = 0
if a.out: sys.stdout = open(a.out, "w", encoding="utf-8")

def path(n, must=True):
    f = os.path.join(a.dir, n)
    if must and not os.path.isfile(f): sys.exit(f"СТОП: нет {f}")
    return f

db = sqlite3.connect("file:%s?mode=ro" % path("atlas_cre.db").replace("\\", "/"), uri=True)
db.create_function("xp", 1, B.xp)
db.execute("pragma busy_timeout=5000")
for alias, n in (("e", "atlas_ext.db"), ("l", "atlas_links.db"), ("s", "atlas_spl.db")):
    db.execute("attach database ? as %s" % alias, ("file:%s?mode=ro" % path(n).replace("\\", "/"),))
db.executescript("""
create temp view v_effect as
  select 'itm' src, resref, grp, ab, seq, opcode, target, power, p1, p2, timing, duration, resource, dice_thrown, dice_sides from e.itm_effect
  union all select 'spl', resref, grp, ab, seq, opcode, target, power, p1, p2, timing, duration, resource, dice_thrown, dice_sides from s.spl_effect;
create temp view v_creature as
  select c.*, n.name, (select group_concat(distinct upper(area)) from l.link_are_actor a where upper(a.cre)=c.resref) areas,
         xp(c.cr) xp_party from cre c left join e.cre_name n on upper(n.resref)=c.resref;
create temp view v_actor as
  select upper(a.area) area, a.name actor, upper(a.cre) cre, c.ea, c.cr, c.hp, c.ac from l.link_are_actor a join cre c on c.resref=upper(a.cre);
""")

if a.cmd == "manifest":
    mp = os.path.join(a.dir, "atlas_manifest.db")
    if not os.path.isfile(mp): sys.exit("СТОП: нет atlas_manifest.db (py repo\\scripts\\us_manifest.py --game ... --dir ...)")
    m = sqlite3.connect(mp); print("# Манифест сборки Atlas [F]\n\n| ключ | значение |\n|---|---|")
    for k, v in m.execute("select k, v from manifest order by k"): print(f"| {k} | {v} |")
    print("\n## Компоненты WeiDU (WeiDU.log)\n| tp2 | № | название |\n|---|---|---|")
    for r in m.execute("select * from components"): print("|", " | ".join(map(str, r)), "|")
    print("\n## Строк в таблицах\n| база | таблица | строк |\n|---|---|---|")
    for r in m.execute("select * from table_counts"): print("|", " | ".join(map(str, r)), "|")
elif a.cmd == "sql":
    cur = db.execute(a.query); print(" | ".join(d[0] for d in cur.description))
    for r in cur.fetchall(): print(" | ".join(map(str, r)))
elif a.cmd == "dangling":
    bp = os.path.join(a.dir, "atlas_bif.db")
    if not os.path.isfile(bp): sys.exit("СТОП: нет atlas_bif.db (py scripts\\us_key_index.py ...)")
    db.execute("attach database ? as b", ("file:%s?mode=ro" % bp.replace("\\", "/"),))
    q = """select upper(i.item) it, count(*) slots, count(distinct i.resref) cres from cre_item i
           where upper(i.item) not in (select upper(resref) from e.res where ext='.itm')
             and upper(i.item) not in (select resref from b.bif_res where ext='ITM') group by 1"""
    rows = db.execute(q).fetchall()
    print("# Предметы из CRE без файла в override и BIF [F; override+KEY]. Это в основном ключи RT-таблиц (RT_NORM/RT_FURY), не битые ссылки\n")
    print(f"Разных предметов: {len(rows)}; слотов: {sum(r[1] for r in rows)}\n")
    print("По префиксу:", collections.Counter(r[0][:4] for r in rows).most_common(15), "\n")
    print("| предмет | слотов | существ |\n|---|---|---|")
    for r in sorted(rows, key=lambda r: -r[1])[:40]: print("|", " | ".join(map(str, r)), "|")
    bad = {r[0] for r in rows}
    cr = db.execute("select resref, item from cre_item").fetchall()
    n = len({c for c, i in cr if i.upper() in bad}); print(f"\nСуществ хотя бы с одним таким предметом: {n} из {db.execute('select count(*) from cre').fetchone()[0]}")
elif a.cmd == "refs":
    R = a.resref.upper()
    print(f"# Где встречается {R}\n\nМетки: [F] файл (override); счётчики полные, без LIMIT. «Нет строк» = нет в этих таблицах, не «нет в игре» (правило 5).\n")
    def tbl(title, hdr, sql, params=(R,), lim=40):
        rows = db.execute(sql, params).fetchall()
        print(f"## {title}: {len(rows)}")
        if rows:
            print("| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr))
            for r in rows[:lim]: print("| " + " | ".join("" if x is None else str(x) for x in r) + " |")
            if len(rows) > lim: print(f"… ещё {len(rows)-lim} (полный список: ctx.py sql)")
        print()
    tbl("Сам ресурс (реестр)", ["ext", "слой", "путь"], "select ext, layer, path from e.res where upper(resref)=?")
    tbl("Предмет: у каких существ в инвентаре", ["CRE", "имя", "слот", "где стоит"], "select i.resref, n.name, i.slot, (select group_concat(distinct upper(area)) from l.link_are_actor a where upper(a.cre)=i.resref) from cre_item i left join e.cre_name n on upper(n.resref)=i.resref where upper(i.item)=? order by 1")
    tbl("Предмет: в магазинах", ["STO", "запас", "бесконечно"], "select store, stock, infinite from e.sto_sale where upper(item)=?")
    tbl("Предмет: в RT-таблицах (добыча)", ["таблица", "строка", "колонка"], "select tbl, row, col from l.link_rt_rows where upper(item)=?")
    tbl("Заклинание/умение: у каких существ", ["CRE", "имя", "вид"], "select s.resref, n.name, s.kind from cre_spell s left join e.cre_name n on upper(n.resref)=s.resref where upper(s.spell)=? order by 1")
    tbl("Ресурс как цель эффекта (опкод 500/402/146/147…)", ["источник", "ресурс-источник", "опкод", "p1"], "select src, resref, opcode, p1 from v_effect where upper(resource)=? order by 1,2")
    tbl("Существо: где стоит в областях", ["область", "актёр", "EA"], "select area, actor, ea from v_actor where cre=? order by 1")
    tbl("Диалоги: эффекты/действия со ссылкой", ["диалог", "состояние", "вид", "arg1", "arg2"], "select dlg, state, kind, arg1, arg2 from l.link_dlg_effect where upper(arg1)=? or upper(arg2)=? or upper(arg3)=?", (R, R, R))
    tbl("Скрипты: эффекты и ссылки", ["скрипт", "блок", "вид", "fn", "arg1"], "select script, block, kind, fn, arg1 from l.link_script_effect where upper(arg1)=? or upper(arg2)=? or upper(arg3)=? union select script, block, kind, fn, arg1 from l.link_script_ref where upper(arg1)=?", (R, R, R, R))
elif a.cmd == "boss":
    B.boss(types.SimpleNamespace(db=path("atlas_cre.db"), ext=path("atlas_ext.db"), links=path("atlas_links.db"), spl=path("atlas_spl.db"), area=a.area, cr=a.cr, ref=a.ref))
elif a.cmd == "forest":
    print("# Пакет «монстр в лес»\n\nМетки: [F] файл (override), [I] вывод, [H] гипотеза. «Лес» = флаг Forest в ARE (0x48 бит 4) [F]; подходит ли это вашему определению леса [?].\n")
    areas = [r[0].upper() for r in db.execute("select area from e.are where forest=1 order by area")]
    print(f"Областей с флагом: {len(areas)}.\n\n| Область | вр. (враги) | CR мин–макс | HP средн. | XP врагов на партию [I] | rest-энкаунтер | spawn-точек | отдых запрещён |\n|---|---|---|---|---|---|---|---|")
    allcr = collections.Counter()
    for A in areas:
        r = db.execute("select count(*), min(cr), max(cr), round(avg(hp)), sum(xp(cr)) from v_actor where area=? and ea>200 and hp<900", (A,)).fetchone()
        rest = db.execute("select group_concat(distinct ref) from e.are_rest_cre where upper(area)=?", (A,)).fetchone()[0] or "—"
        spn = db.execute("select count(*) from e.are_spawn where upper(area)=?", (A,)).fetchone()[0]
        nd = db.execute("select rest_disabled from e.are where upper(area)=?", (A,)).fetchone()[0]
        for (c,) in db.execute("select cr from v_actor where area=? and ea>200 and hp<900", (A,)): allcr[c] += 1
        print(f"| {A} | {r[0]} | {r[1] if r[0] else '—'}–{r[2] if r[0] else '—'} | {r[3] or '—'} | {r[4] or 0} | {rest} | {spn} | {nd} |")
    print("\n## Распределение CR врагов во всех лесных областях [F]\n| CR | штук |\n|---|---|")
    for c, n in sorted(allcr.items()): print(f"| {c} | {n} |")
    print("\n## Типы существ в лесных областях (имя, CR, сколько раз) [F]\n| имя | CRE | CR | HP | раз | области |\n|---|---|---|---|---|---|")
    ph = ",".join("?" * len(areas))
    for r in db.execute(f"select coalesce(n.name,''), v.cre, v.cr, v.hp, count(*), group_concat(distinct v.area) from v_actor v left join e.cre_name n on upper(n.resref)=v.cre where v.area in ({ph}) and v.ea>200 and v.hp<900 group by v.cre order by v.cr desc, 5 desc limit 40", areas):
        print("| " + " | ".join(map(str, r)) + " |")
    if a.cr:
        print(f"\n## Вписывается ли CR {a.cr} [I]\nМонстр CR {a.cr} даст {B.xp(a.cr)} XP на партию ({"обычная сложность [I]" if B.XP_OFF==0 else "HoF, CR+10 [V]"}).")
        print("Похожие по CR существа вне леса: " + ", ".join(f"{r[0]}({r[1]}, CR{r[2]})" for r in db.execute("select cre,max(coalesce(n.name,'')),cr from v_actor v left join e.cre_name n on upper(n.resref)=v.cre where ea>200 and hp<900 and cr between ? and ? group by cre limit 12", (a.cr-1, a.cr+1))))
    print("\nНе включено: растительность/звуки/освещение области, расписание спавна по времени, проверка в игре.")
