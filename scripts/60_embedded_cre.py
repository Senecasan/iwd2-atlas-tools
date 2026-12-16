#!/usr/bin/env python3
# 60_embedded_cre.py: CRE, встроенные в ARE V9.1 (актёры без resref CRE: данные лежат внутри ARE). Разбирает их так же, как 52, и добавляет
# писателей движка в link_var_usage (src_type='cre_emb'). Идемпотентен. Запуск (после 52, 53, 59):
#   py 60_embedded_cre.py --export "C:\Games\IWD2_Atlas_Raw" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > embedded_report.txt
import argparse, collections, os, sqlite3, struct
ap = argparse.ArgumentParser(); ap.add_argument("--export", required=True); ap.add_argument("--links", required=True); a = ap.parse_args()
U = lambda x: (x or "").strip().upper()
def s32(b, o): return b[o:o + 32].split(b"\0")[0].decode("cp1251", errors="replace")
def res8(b, o):
    r = b[o:o + 8].split(b"\0")[0]
    try: return r.decode("ascii")
    except Exception: return "?BAD?"
files = {}
for root, _, fs in os.walk(a.export):
    for f in fs:
        if f.lower().endswith(".are"):
            k = os.path.splitext(f)[0].upper(); p = os.path.join(root, f)
            if k not in files or ("override" in p.lower() and "override" not in files[k].lower()):
                files[k] = p
db = sqlite3.connect(a.links)
db.executescript("""drop table if exists link_cre_embedded;
create table link_cre_embedded(area text, idx int, actor_name text, script_name text, version text, flags int, xp int, hp int, ea int,
  dialog text, scr_override text, death_var text, kill_vars text, f_dead int, f_kill int, size int);""")
db.execute("delete from link_var_usage where src_type='cre_emb'")
n = collections.Counter(); tot = 0; bad = collections.Counter()
def add(var, src, fn):
    if var:
        db.execute("insert into link_var_usage values(?,?,?,?,?,?)", (var, "cre_emb", src, "write", fn, 1)); n[fn] += 1
for area, p in files.items():
    b = open(p, "rb").read()
    if b[:8] != b"AREAV9.1":
        continue
    off, = struct.unpack_from("<I", b, 0x64); cnt, = struct.unpack_from("<H", b, 0x68)
    for i in range(cnt):
        o = off + i * 0x110
        eo, es = struct.unpack_from("<II", b, o + 0x88)
        if not es:
            continue
        c = b[eo:eo + es]
        if len(c) < 0x640 or c[:4] != b"CRE ":
            bad["не CRE"] += 1; continue
        name = s32(b, o)
        ver = c[4:8].decode("ascii", "replace")
        flags, xp = struct.unpack_from("<II", c, 0x10)
        hp, = struct.unpack_from("<H", c, 0x26)
        d2, d3, sn = s32(c, 0x2AA), s32(c, 0x2CA), s32(c, 0x394)
        fd, fk = c[0x29D], c[0x29E]
        db.execute("insert into link_cre_embedded values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (area, i, name, sn, ver, flags, xp, hp, c[0x384], res8(c, 0x626), res8(c, 0x274), d2, d3, fd, fk, es))
        tot += 1
        src = "%s:%s" % (area, name)
        add(U(d2), src, "death_var")
        for part in U(d3).split(":"):
            add(part, src, "kill_var")
        if fd and name.strip():
            add(U(name) + "_DEAD", src, "flag_dead_actor_name")
db.commit()
print("встроенных CRE разобрано:", tot, "| не CRE:", dict(bad), "| добавлено писателей:", dict(n))
w, r = set(), set()
for v, ac in db.execute("select var,access from link_var_usage"):
    (w if ac == "write" else r).add(U(v))
ENG = lambda v: v.endswith("_VISITED") or v.endswith("_REVEALED") or v.startswith("KILL_") or (v.startswith("TEAM_") and v.endswith("_ENEMY"))
left = sorted(v for v in r if v not in w and not ENG(v))
print("читаются без писателя (без движковых суффиксов): %d" % len(left))
print("\nвстроенные CRE с death/kill variable (первые 40):")
for row in db.execute("select area,actor_name,script_name,death_var,kill_vars,f_dead from link_cre_embedded where death_var<>'' or kill_vars<>'' limit 40"):
    print("  ", row)
print("\nоставшиеся без писателя:", ", ".join(left))
