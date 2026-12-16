#!/usr/bin/env python3
# 52_parse_cre.py: разбор CRE V2.2 (IWD2) по IESDP: диалог, скрипты, death variable, EA, инвентарь.
# Смещения взяты со страницы IESDP (gibberlings3.github.io/iesdp .../cre_v2.2.htm); часть смещений скриптов выведена из соседства [H].
# Скрипт сам проверяет себя: hp и xp сверяются с creatures_stats из atlas.db, resref-поля проверяются на допустимые символы.
# Запуск:
#   py 52_parse_cre.py --export "C:\Games\IWD2_Atlas_Raw" --db "C:\Games\IWD2_Atlas_Tools\atlas.db" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > cre_report.txt
import argparse, collections, os, re, sqlite3, struct

ap = argparse.ArgumentParser()
ap.add_argument("--export", required=True)
ap.add_argument("--db", required=True)
ap.add_argument("--links", required=True)
a = ap.parse_args()

OFF = {  # поле: (смещение, формат/размер)
    "flags": (0x10, "<I"), "xp": (0x14, "<I"), "gold": (0x1C, "<I"), "hp": (0x26, "<H"),
    "ea": (0x384, "B"), "general": (0x385, "B"), "race": (0x386, "B"), "class": (0x387, "B"),
    "specific": (0x388, "B"), "sex": (0x389, "B"), "align": (0x38F, "B"),
    "items_slots_off": (0x612, "<I"), "items_off": (0x616, "<I"), "items_cnt": (0x61A, "<I"),
}
RES = {  # 8-байтные resref
    "dialog": 0x626, "scr_override": 0x274, "scr_special2": 0x27C, "scr_combat": 0x284,
    "scr_special3": 0x28C, "scr_movement": 0x294, "scr_team": 0x1AC, "scr_special1": 0x1B4,
}
# [I] по iwd2r CGameSprite::sub_6F5330: база +0x295/+0x296 = флаги (<script>_DEAD, KILL_<race>_CNT), +0x2A2 = death variable, +0x2C2 = kill variables "A:B"; файл = база+8; 0x394 = имя скрипта
STR32 = {"death1": 0x394, "death2": 0x2AA, "death3": 0x2CA}  # death1=имя скрипта, death2=death variable, death3=kill variables
FLAGB = {"f_dead": 0x29D, "f_kill": 0x29E}
SLOTS = ["Helmet", "Armor", "Shield", "Gloves", "L.Ring", "R.Ring", "Amulet", "Belt", "Boots", "Weapon1", "Shield1",
         "Weapon2", "Shield2", "Weapon3", "Shield3", "Weapon4", "Shield4", "Quiver1", "Quiver2", "Quiver3", "Quiver4",
         "Cloak", "Quick1", "Quick2", "Quick3"] + ["Inv%d" % i for i in range(1, 25)] + ["MagicWeapon", "SelWeapon", "SelAbility"]

def res8(b, o):
    r = b[o:o + 8].split(b"\0")[0]
    try:
        return r.decode("ascii")
    except Exception:
        return "?BAD?" + r.hex()

def s32(b, o):
    r = b[o:o + 32].split(b"\0")[0]
    return r.decode("cp1251", errors="replace")

files = {}
for root, _, fs in os.walk(a.export):
    for f in fs:
        if f.lower().endswith(".cre"):
            k = os.path.splitext(f)[0].upper()
            p = os.path.join(root, f)
            if k not in files or ("override" in p.lower() and "override" not in files[k].lower()):
                files[k] = p

dst = sqlite3.connect(a.links)
dst.executescript("""
drop table if exists link_cre; drop table if exists link_cre_item;
create table link_cre(resref text primary key, path text, version text, flags int, xp int, gold int, hp int, ea int,
  general int, race int, class int, specific int, sex int, align int, dialog text, scr_override text, scr_special3 text,
  scr_special2 text, scr_combat text, scr_movement text, scr_team text, scr_special1 text, death1 text, death2 text, death3 text, n_items int, f_dead int, f_kill int);
create table link_cre_item(cre text, slot text, item text, c1 int, c2 int, c3 int, flags int);
create index i_ci on link_cre_item(item);
""")

ver = collections.Counter()
bad_res = collections.Counter()
for res, p in files.items():
    with open(p, "rb") as fh:
        b = fh.read()
    if len(b) < 0x640 or b[:4] != b"CRE ":
        ver["не CRE/короткий"] += 1
        continue
    v = b[4:8].decode("ascii", errors="replace")
    ver[v] += 1
    if v != "V2.2":
        continue
    d = {k: struct.unpack_from(f, b, o)[0] for k, (o, f) in OFF.items()}
    for k, o in RES.items():
        d[k] = res8(b, o)
        if d[k].startswith("?BAD?"):
            bad_res[k] += 1
    for k, o in STR32.items():
        d[k] = s32(b, o)
    # предметы
    items = []
    try:
        for i in range(min(d["items_cnt"], 200)):
            o = d["items_off"] + i * 20
            items.append((res8(b, o), struct.unpack_from("<HHH", b, o + 10), struct.unpack_from("<I", b, o + 16)[0]))
        slots = struct.unpack_from("<52H", b, d["items_slots_off"])
        n = 0
        for si, idx in enumerate(slots):
            if idx != 0xFFFF and idx < len(items):
                it = items[idx]
                dst.execute("insert into link_cre_item values(?,?,?,?,?,?,?)",
                            (res, SLOTS[si], it[0], it[1][0], it[1][1], it[1][2], it[2]))
                n += 1
        d["n_items"] = n
    except Exception:
        d["n_items"] = -1
    dst.execute("insert into link_cre values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (res, p, v, d["flags"], d["xp"], d["gold"], d["hp"], d["ea"], d["general"], d["race"], d["class"],
                 d["specific"], d["sex"], d["align"], d["dialog"], d["scr_override"], d["scr_special3"], d["scr_special2"],
                 d["scr_combat"], d["scr_movement"], d["scr_team"], d["scr_special1"], d["death1"], d["death2"], d["death3"], d["n_items"], b[0x29D], b[0x29E]))
dst.commit()
print("CRE файлов:", len(files), "; версии:", dict(ver))
print("resref-поля с недопустимыми символами (признак неверного смещения):", dict(bad_res))

# самопроверка по atlas.db
src = sqlite3.connect("file:%s?mode=ro" % a.db.replace("\\", "/"), uri=True)
st = {r[0].upper(): r for r in src.execute("select resref,hp,ac,xp from creatures_stats")}
ok_hp = ok_xp = tot = 0
bad = []
for r in dst.execute("select resref,hp,xp from link_cre"):
    s = st.get(r[0])
    if not s:
        continue
    tot += 1
    ok_hp += int(s[1] == r[1])
    ok_xp += int(s[3] == r[2])
    if s[1] != r[1] and len(bad) < 8:
        bad.append((r[0], "hp", s[1], r[1]))
print("\nсамопроверка по creatures_stats: сравнено %d; hp совпало %d; xp совпало %d" % (tot, ok_hp, ok_xp), "; примеры расхождений:", bad)

dl = set(r[0].upper() for r in src.execute("select dlg from dlg_dialogs"))
has_d = dst.execute("select resref,dialog from link_cre where dialog<>''").fetchall()
print("\nCRE с диалогом:", len(has_d), "; уникальных диалогов:", len(set(x[1].upper() for x in has_d)))
miss = sorted(set(x[1].upper() for x in has_d) - dl)
print("диалоги CRE, которых нет в dlg_dialogs:", len(miss), miss[:20])
bound = set(x[1].upper() for x in has_d)
unb = sorted(dl - bound)
print("диалогов 421 без CRE-привязки:", len(unb), "; первые 40:", ", ".join(unb[:40]))

placed = set(r[0].upper() for r in src.execute("select distinct cre_ref from are_actors"))
d_area = collections.defaultdict(set)
for res, dg in has_d:
    if res.upper() in placed:
        d_area[dg.upper()].add(res)
print("диалогов, чьё CRE стоит хотя бы в одной области:", len(d_area), "; CRE с диалогом, но без размещения в ARE:",
      len([1 for res, dg in has_d if res.upper() not in placed]))

# death variables: закрывают ли они «читаются, но не пишутся»
dv = collections.defaultdict(list)
for r in dst.execute("select resref,death1,death2,death3 from link_cre"):
    for x in r[1:]:
        if x:
            dv[x.strip().upper()].append(r[0])
print("\nCRE с непустой death variable:", len(dv))
nw = [r[0] for r in dst.execute("""select var from link_var_usage group by var
        having sum(case when access='write' then 1 else 0 end)=0""")]
hit = [v for v in nw if v in dv]
print("читаемых без писателя переменных: %d; из них объясняются death variable CRE: %d" % (len(nw), len(hit)))
print("примеры объяснённых:", ", ".join("%s<-%s" % (v, dv[v][0]) for v in hit[:15]))
rest = [v for v in nw if v not in dv and not v.endswith("_VISITED")]
print("остаются без писателя (кроме *_VISITED): %d; первые 40: %s" % (len(rest), ", ".join(rest[:40])))

print("\nпроверка по известным фактам из документов:")
for r in ("10BROGAN", "11CAHLHY", "10BLACK", "12BLACK", "10FIRTH", "20TORAK", "20ORCCHF"):
    row = dst.execute("select resref,dialog,scr_override,scr_combat,death1,death2,death3,ea,gold from link_cre where resref=?", (r,)).fetchone()
    its = [x[0] for x in dst.execute("select item from link_cre_item where cre=?", (r,))]
    print(" ", row, "| предметы:", its[:12])
dst.close(); src.close()
