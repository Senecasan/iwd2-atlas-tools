#!/usr/bin/env python3
# 53_parse_are_actors.py: актёры ARE V9.1 (имя, диалог, скрипты, CRE) + итоговая привязка диалогов к месту.
# Смещения — IESDP ARE V9.1 (gibberlings3.github.io/iesdp .../are_v9.1.htm): заголовок 0x64 (смещение актёров, dword), 0x68 (число, word); структура актёра 0x110.
# Самопроверка: число актёров, CRE и координаты сверяются с are_actors из atlas.db.
# Запуск:
#   py 53_parse_are_actors.py --export "C:\Games\IWD2_Atlas_Raw" --db "C:\Games\IWD2_Atlas_Tools\atlas.db" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > are_report.txt
import argparse, collections, os, sqlite3, struct

ap = argparse.ArgumentParser()
ap.add_argument("--export", required=True)
ap.add_argument("--db", required=True)
ap.add_argument("--links", required=True)
a = ap.parse_args()

def res8(b, o):
    r = b[o:o + 8].split(b"\0")[0]
    try:
        return r.decode("ascii")
    except Exception:
        return "?BAD?"

files = {}
for root, _, fs in os.walk(a.export):
    for f in fs:
        if f.lower().endswith(".are"):
            k = os.path.splitext(f)[0].upper()
            p = os.path.join(root, f)
            if k not in files or ("override" in p.lower() and "override" not in files[k].lower()):
                files[k] = p

dst = sqlite3.connect(a.links)
dst.executescript("""
drop table if exists link_are_actor; drop table if exists link_dlg_place;
create table link_are_actor(area text, idx int, name text, x int, y int, flags int, cre text, dialog text,
  scr_override text, scr_special3 text, scr_special2 text, scr_combat text, scr_movement text, scr_team text, scr_special1 text,
  embedded int, difficulty int);
create table link_dlg_place(dlg text, area text, actor_name text, cre text, source text);
create index i_aa on link_are_actor(cre); create index i_aan on link_are_actor(name);
""")

bad = []
tot = 0
for area, p in files.items():
    with open(p, "rb") as fh:
        b = fh.read()
    if b[:4] != b"AREA" or b[4:8] != b"V9.1":
        bad.append((area, b[:8]))
        continue
    off, = struct.unpack_from("<I", b, 0x64)
    cnt, = struct.unpack_from("<H", b, 0x68)
    for i in range(cnt):
        o = off + i * 0x110
        if o + 0x110 > len(b):
            bad.append((area, "обрыв на актёре %d" % i))
            break
        name = b[o:o + 32].split(b"\0")[0].decode("cp1251", errors="replace")
        x, y = struct.unpack_from("<HH", b, o + 0x20)
        flags, = struct.unpack_from("<I", b, o + 0x28)
        diff = b[o + 0x2F]
        emb_off, emb_size = struct.unpack_from("<II", b, o + 0x88)
        dst.execute("insert into link_are_actor values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (area, i, name, x, y, flags, res8(b, o + 0x80), res8(b, o + 0x48), res8(b, o + 0x50), res8(b, o + 0x58),
                     res8(b, o + 0x60), res8(b, o + 0x68), res8(b, o + 0x70), res8(b, o + 0x78), res8(b, o + 0x90),
                     1 if emb_size else 0, diff))
        tot += 1
dst.commit()
print("ARE файлов:", len(files), "; актёров разобрано:", tot, "; проблемных файлов:", len(bad), bad[:5])

# самопроверка против are_actors
src = sqlite3.connect("file:%s?mode=ro" % a.db.replace("\\", "/"), uri=True)
old = collections.Counter((r[0].upper(), r[1].upper(), r[2], r[3]) for r in src.execute("select location,cre_ref,x,y from are_actors"))
new = collections.Counter((r[0].upper(), r[1].upper(), r[2], r[3]) for r in dst.execute("select area,cre,x,y from link_are_actor"))
print("самопроверка: в атласе %d, у нас %d; совпало по (область, CRE, x, y): %d; только в атласе %d; только у нас %d"
      % (sum(old.values()), sum(new.values()), sum((old & new).values()), sum((old - new).values()), sum((new - old).values())))
print("примеры только у нас:", list((new - old).items())[:5])
print("актёров с встроенным CRE:", dst.execute("select count(*) from link_are_actor where embedded=1").fetchone()[0])

# эффективный диалог: актёр, иначе CRE
dst.execute("""insert into link_dlg_place
  select upper(a.dialog), a.area, a.name, a.cre, 'actor' from link_are_actor a
  where a.dialog<>'' and upper(a.dialog) not in ('NONE')""")
dst.execute("""insert into link_dlg_place
  select upper(c.dialog), a.area, a.name, a.cre, 'cre' from link_are_actor a join link_cre c on upper(c.resref)=upper(a.cre)
  where (a.dialog='' or upper(a.dialog)='NONE') and c.dialog<>'' and upper(c.dialog)<>'NONE'""")
dst.commit()

dl = set(r[0].upper() for r in src.execute("select dlg from dlg_dialogs"))
placed = set(r[0] for r in dst.execute("select distinct dlg from link_dlg_place"))
by_actor = set(r[0] for r in dst.execute("select distinct dlg from link_dlg_place where source='actor'"))
by_cre_any = set(r[0].upper() for r in dst.execute("select distinct dialog from link_cre where dialog<>''"))
print("\nдиалогов привязано через актёра ARE (override диалога):", len(by_actor & dl))
print("диалогов привязано через CRE: ", len(by_cre_any & dl), "; через актёра или размещённый CRE: ", len(placed & dl))
left = sorted(dl - placed - by_cre_any)
print("диалогов без привязки ни через ARE, ни через CRE: %d; первые 60: %s" % (len(left), ", ".join(left[:60])))
print("по префиксам:", dict(collections.Counter(x[:2] for x in left).most_common(15)))

# гипотеза [H]: имя актёра + «_DEAD» объясняет читаемые без писателя *_DEAD
nw = [r[0] for r in dst.execute("""select var from link_var_usage group by var having sum(case when access='write' then 1 else 0 end)=0""")]
names = collections.defaultdict(list)
for r in dst.execute("select name, area from link_are_actor where name<>''"):
    names[r[0].strip().upper()].append(r[1])
cre_dv = set()
for r in dst.execute("select death1,death2,death3 from link_cre"):
    for x in r:
        if x:
            cre_dv.add(x.strip().upper())
expl = [(v, names[v[:-5]][:2]) for v in nw if v.endswith("_DEAD") and v[:-5] in names and v not in cre_dv]
print("\n[H] читаемых *_DEAD без писателя, объяснённых «имя актёра ARE + _DEAD» (и не death variable CRE):", len(expl))
print("примеры:", expl[:15])
rest = [v for v in nw if v not in cre_dv and not v.endswith("_VISITED") and not (v.endswith("_DEAD") and v[:-5] in names)]
print("остаются без писателя: %d; первые 50: %s" % (len(rest), ", ".join(rest[:50])))

print("\nпроверка известных фактов (из документов):")
for nm in ("BLACK_GEOFFREY", "09_BLACK_GEOFFREY", "FIRTHA", "BROHN", "TORAK1", "TORAK2"):
    print(" ", nm, "->", [(r[0], r[1], r[2], r[3]) for r in dst.execute(
        "select area,cre,dialog,scr_override from link_are_actor where upper(name)=?", (nm,))][:4])
for dg in ("10BROGAN", "20NEWKAT", "20TORAK", "41XHAAN", "10REIG"):
    print(" ", dg, "->", [(r[0], r[1], r[2], r[3]) for r in dst.execute(
        "select area,actor_name,cre,source from link_dlg_place where dlg=? limit 4", (dg,))])
dst.close(); src.close()
