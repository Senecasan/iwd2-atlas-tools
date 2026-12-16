#!/usr/bin/env python3
# 64_scope_provenance.py: закрывает пробелы модели 1 и 2 (область видимости, происхождение), готовит таблицу меток достоверности (пробел 3, часть).
#  link_var_scoped(var,scope,src_type,src,access,fn,n)  : из link_dlg_var + link_script_var + писатели движка (GLOBAL)
#  link_var_scope_check(var,status,read_scopes,write_scopes,note) : чтение в области X при записи только в области Y
#  res_current(resref,ext,layer,rel_path,sha1,snapshot_id) : актуальная версия ресурса (приоритет override > root > прочее)
#  card_stamp(kind,resref,sha1,snapshot_id,built_at) : для устаревших карточек (заполняется при построении)
#  fact_labels(subject_type,subject,label,source,note) : метки F/V/I/H по отдельным фактам (засеяны проверенными)
#   py 64_scope_provenance.py --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > scope_report.txt
import argparse, collections, sqlite3, sys
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); a = ap.parse_args()
db = sqlite3.connect(a.links)
def tables(): return {r[0] for r in db.execute("select name from sqlite_master where type='table'")}
T = tables()
need = {"link_dlg_var", "link_script_var", "link_var_usage"}
if not need <= T:
    sys.exit("нет таблиц: %s" % sorted(need - T))
db.executescript("""drop table if exists link_var_scoped; drop table if exists link_var_scope_check;
create table link_var_scoped(var text, scope text, src_type text, src text, access text, fn text, n int);
create index i_vs on link_var_scoped(var, scope);""")
db.execute("""insert into link_var_scoped select upper(var), upper(coalesce(scope,'')), 'dlg', dlg, access, fn, count(*) from link_dlg_var group by 1,2,4,5,6""")
db.execute("""insert into link_var_scoped select upper(var), upper(coalesce(scope,'')), 'script', script, access, fn, count(*) from link_script_var group by 1,2,4,5,6""")
db.execute("""insert into link_var_scoped select var, 'GLOBAL', src_type, src, access, fn, n from link_var_usage where src_type in ('cre','are_actor')""")
db.commit()
n = db.execute("select count(*), count(distinct var) from link_var_scoped").fetchone()
print("link_var_scoped: строк %d, переменных %d" % n)
print("области:", dict(db.execute("select scope,count(*) from link_var_scoped group by 1 order by 2 desc limit 15").fetchall()))
# проверка областей. LOCALS привязаны к владельцу, поэтому сравниваем только по (var, scope)
rd = collections.defaultdict(set); wr = collections.defaultdict(set)
for var, sc, acc in db.execute("select var,scope,access from link_var_scoped"):
    (wr if acc == "write" else rd)[var].add(sc)
rows = []
for v in set(rd) | set(wr):
    r, w = rd.get(v, set()), wr.get(v, set())
    if r and not w: st, note = "no_writer_any_scope", ""
    elif r and w and not (r & w): st, note = "scope_mismatch", "читают в %s, пишут в %s" % (sorted(r), sorted(w))
    elif r and w and (r - w): st, note = "partial_scope", "читают также в %s, где записи нет" % sorted(r - w)
    else: continue
    rows.append((v, st, ",".join(sorted(r)), ",".join(sorted(w)), note))
db.executemany("insert into link_var_scope_check values(?,?,?,?,?)", rows) if False else None
db.execute("create table link_var_scope_check(var text,status text,read_scopes text,write_scopes text,note text)")
db.executemany("insert into link_var_scope_check values(?,?,?,?,?)", rows); db.commit()
c = collections.Counter(r[1] for r in rows)
print("\nпроверка областей:", dict(c))
for st in ("scope_mismatch", "partial_scope"):
    sel = [r for r in rows if r[1] == st]
    print("\n== %s (%d), до 40 ==" % (st, len(sel)))
    for r in sorted(sel)[:40]:
        print("- %s | %s" % (r[0], r[4]))
# происхождение
if "res_registry" in T:
    sid = db.execute("select max(id) from export_snapshot").fetchone()[0]
    db.executescript("drop table if exists res_current; create table res_current(resref text,ext text,layer text,rel_path text,sha1 text,snapshot_id int);")
    rank = {"override": 0, "root": 1}
    best = {}
    for resref, ext, layer, rel, sha in db.execute("select resref,ext,layer,rel_path,sha1 from res_registry where snapshot_id=?", (sid,)):
        k = (resref, ext); r = rank.get(layer, 5)
        if k not in best or r < best[k][0]: best[k] = (r, layer, rel, sha)
    db.executemany("insert into res_current values(?,?,?,?,?,?)", [(k[0], k[1], v[1], v[2], v[3], sid) for k, v in best.items()])
    db.execute("create index if not exists i_rc on res_current(resref,ext)")
    print("\nres_current: %d ресурсов (снимок %d)" % (len(best), sid))
    print("слои победителей:", dict(collections.Counter(v[1] for v in best.values()).most_common(8)))
    print("\nконфликты:")
    for r in db.execute("select resref,ext,layers,paths from res_conflicts"): print("-", r)
    # покрытие: сущности связей без ресурса в экспорте
    def miss(tbl, col, exts):
        have = {r[0] for r in db.execute("select resref from res_current where ext in (%s)" % ",".join("'%s'" % e for e in exts))}
        allv = {r[0].upper() for r in db.execute("select distinct %s from %s" % (col, tbl))}
        return sorted(allv - have)
    for tbl, col, exts in (("link_dlg_var", "dlg", (".d", ".dlg")), ("link_script_var", "script", (".baf", ".bcs"))):
        m = miss(tbl, col, exts); print("%s.%s без исходника в экспорте: %d %s" % (tbl, col, len(m), m[:15]))
db.executescript("""create table if not exists card_stamp(kind text,resref text,sha1 text,snapshot_id int,built_at text);
create table if not exists fact_labels(subject_type text,subject text,label text,source text,note text);""")
db.execute("delete from fact_labels where source like 'seed:%'")
seed = [("rule", "death_var_engine", "F", "seed:iwd2r sub_6F5330", "death var CRE 0x2AA и kill vars 0x2CA пишутся движком независимо от флагов"),
        ("rule", "are_actor_name_overrides_script_name", "F", "seed:iwd2r LoadAreaInformation 0x70EC70", "имя актёра ARE перекрывает script name CRE"),
        ("var", "GABLE_DEAD", "V", "seed:GAM dump 2026-11-20", "ставится при убийстве Gable"),
        ("var", "KADENCE_DEAD", "V", "seed:GAM dump 2026-11-20", "ставится при убийстве Kadence"),
        ("var", "12GABLE_DEAD", "V", "seed:GAM dump 2026-11-20", "не ставится движком при убийстве (читает AR1200/12KADEN0)"),
        ("var", "12KADENC_DEAD", "V", "seed:GAM dump 2026-11-20", "не ставится движком при убийстве (читает AR1200/12GABLE0)")]
db.executemany("insert into fact_labels values(?,?,?,?,?)", seed); db.commit()
print("\nfact_labels засеяно: %d" % len(seed))
