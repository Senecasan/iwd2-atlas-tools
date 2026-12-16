#!/usr/bin/env python3
# 70_context.py: Context Package по области (--area) или диалогу (--dlg). Собирает всё известное из atlas.db и atlas_links.db в один markdown
# с метками [F]/[I]/[?], происхождением (слой, sha1) и тремя оценками полноты: resources, links, verified.
#   py 70_context.py --db "C:\Games\IWD2_Atlas_Tools\atlas.db" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" --area AR1000 --out ctx_AR1000.md
#   py 70_context.py --db ... --links ... --dlg 10CRANDA
import argparse, collections, datetime, hashlib, sqlite3, sys
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--links", required=True)
ap.add_argument("--area"); ap.add_argument("--dlg"); ap.add_argument("--out"); ap.add_argument("--max", type=int, default=40)
ap.add_argument("--stamp", action="store_true", help="записать отпечаток в card_stamp")
a = ap.parse_args()
if not (a.area or a.dlg): sys.exit("нужен --area или --dlg")
L = sqlite3.connect(a.links); A = sqlite3.connect(a.db)
def tabs(c): return {r[0] for r in c.execute("select name from sqlite_master where type in ('table','view')")}
TL, TA = tabs(L), tabs(A)
def cols(c, t): return [r[1] for r in c.execute("pragma table_info(%s)" % t)] if t in tabs(c) else []
def q(c, sql, args=()):
    try: return c.execute(sql, args).fetchall()
    except Exception as e: return []
out = []
def p(s=""): out.append(s)
class Cut(list): pass
def cut(rows, n):
    c = Cut(rows[:n]); c.total = len(rows); return c
def table(head, rows):
    _table0(head, rows)
    if getattr(rows, "total", len(rows)) > len(rows): p("… показано %d из %d (ПОКАЗАНЫ НЕ ВСЕ: увеличьте --max)" % (len(rows), rows.total))
def _table0(head, rows):
    p("| " + " | ".join(head) + " |"); p("|" + "---|" * len(head))
    for r in rows: p("| " + " | ".join(str(x if x not in (None, "") else "") for x in r) + " |")
prov = {}   # (resref, ext) -> (layer, rel, sha1)
_gl = {r[0]: r[1] for r in q(L, "select rel_path,game_layer from res_game_layer")}
for resref, ext, layer, rel, sha in q(L, "select resref,ext,layer,rel_path,sha1 from res_current"): prov[(resref, ext)] = (_gl.get(rel, layer + "(папка экспорта)"), rel, sha)
def src_of(name, exts):
    for e in exts:
        if (name.upper(), e) in prov: return prov[(name.upper(), e)]
used_sha = []; need = collections.Counter(); have = collections.Counter()
def need_res(kind, name, exts):
    if not name: return None
    need[kind] += 1; r = src_of(name, exts)
    if r: have[kind] += 1; used_sha.append(r[2])
    return r
def dlg_info(d):
    r = q(A, "select layer,source,states,transitions,replies,journals from dlg_dialogs where dlg=?", (d,))
    return r[0] if r else None
varset = collections.defaultdict(set)   # var -> {источники}
def scoped(var): return q(L, "select scope,access,src_type,src,fn,n from link_var_scoped where var=?", (var,))
BLOCK = {"typo_candidate", "orphan_reader", "dead_content", "нет в реестре"}
reg = {r[0]: r for r in q(L, "select var,status,n_read,n_write,n_engine_write,note from link_var_registry")}
labels = collections.defaultdict(list)
for st, sj, lb, sr, nt in q(L, "select subject_type,subject,label,source,note from fact_labels"): labels[sj.upper()].append((lb, sr, nt))
stamp_kind = stamp_res = None
if a.area:
    ar = a.area.upper(); stamp_kind, stamp_res = "area", ar
    p("# Context Package: область %s" % ar); p("Построен %s. Метки: [F] из БД/файла, [I] вывод, [?] неизвестно." % datetime.datetime.now().strftime("%Y-%m-%d %H:%M")); p()
    loc = q(A, "select area_type,can_rest,area_script from locations where area_code=?", (ar,))
    p("## 1. Область [F locations]")
    p(("тип: %s | can_rest=%s | area_script=%s" % loc[0]) if loc else "строки в `locations` нет [?]")
    asr = [r[0] for r in q(L, "select script from link_script_area where area=?", (ar,))] or ([loc[0][2]] if loc and loc[0][2] else [])
    for s in asr:
        r = need_res("script", s, (".baf", ".bcs")); nb = q(L, "select n_blocks from link_script where resref=?", (s,))
        p("- скрипт области %s: блоков %s | слой %s | sha1 %s" % (s, nb[0][0] if nb else "?", r[0] if r else "НЕТ ИСХОДНИКА", r[2][:10] if r else "-"))
        for v, in q(L, "select distinct var from link_script_var where script=?", (s,)): varset[v.upper()].add("script:" + s)
    p()
    reg_rows = q(A, "select region_name,target_area,x,y from are_regions where location=?", (ar,))
    tr = [r for r in reg_rows if r[1]]; oth = [r for r in reg_rows if not r[1]]
    p("## 2. Переходы [F are_regions] (%d)" % len(tr)); table(["регион", "куда", "x", "y"], cut(tr, a.max)); p()
    p("Прочие регионы без целевой области (подсказки, ловушки, инфо) [F]: %d: %s" % (len(oth), ", ".join(r[0] for r in oth[:25]))); p()
    nc = q(A, "select count(*) from are_containers where location=?", (ar,))[0][0]; ni = q(A, "select count(*) from are_container_items where location=?", (ar,))[0][0]
    nd = q(A, "select count(*), sum(is_locked), sum(has_trap) from are_doors where location=?", (ar,))[0]; ng = q(A, "select count(*) from are_ground_items where location=?", (ar,))[0][0]
    p("## 3. Объекты [F]"); p("- контейнеров %d (предметов в них %d), дверей/объектов %d (заперто %s, с ловушкой %s), предметов на земле %d" % (nc, ni, nd[0], nd[1] or 0, nd[2] or 0, ng)); p()
    ci = q(A, "select c.container_name,c.item_resref,coalesce(i.name,'') from are_container_items c left join items_stats i on upper(i.resref)=upper(c.item_resref) where c.location=? order by c.container_idx", (ar,))
    _nm = {r[0].upper(): r[1] for r in q(A, "select resref,coalesce(name,'') from items_stats")}
    _rt = collections.defaultdict(lambda: collections.defaultdict(list))
    for t_, r_, it_ in q(L, "select tbl,row,item from link_rt_rows"): _rt[r_.upper()][t_].append(it_)
    def rt_text(res):
        d = _rt.get(res.upper())
        if not d: return ""
        grp = collections.OrderedDict()
        for t_ in sorted(d):
            c_ = collections.Counter(d[t_]); txt_ = ", ".join("%s%s%s" % (k, " «%s»" % _nm[k.upper()] if _nm.get(k.upper()) and not _nm[k.upper()].startswith("Неизвестный") else "", " x%d" % n if n > 1 else "") for k, n in c_.most_common(6))
            grp.setdefault(txt_, []).append(t_)
        return " ; ".join("%s: %s" % ("=".join(ts), tx) for tx, ts in grp.items())
    ci2 = [(c_, i_, n_, rt_text(i_)) for c_, i_, n_ in ci]; nst = sum(1 for r in ci2 if r[3])
    p("Содержимое контейнеров [F are_container_items + items_stats; заглушки RT: link_rt_rows, подмена движком [H]] (%d, из них заглушек RT %d):" % (len(ci), nst)); table(["контейнер", "предмет", "название", "варианты по RT_* [F таблица / H подмена]"], cut(ci2, a.max * 2))
    gi = q(A, "select g.item_resref,coalesce(i.name,''),g.x,g.y from are_ground_items g left join items_stats i on upper(i.resref)=upper(g.item_resref) where g.location=?", (ar,))
    p(); p("Предметы на земле [F are_ground_items] (%d):" % len(gi)); table(["предмет", "название", "x", "y"], cut(gi, a.max * 2)); p()
    ccols = cols(L, "link_cre"); extra = [c for c in ("ea", "xp", "hp", "f_dead", "f_kill", "death1", "death2", "death3") if c in ccols]
    actors = q(L, "select idx,name,cre,dialog,scr_override,scr_special3,scr_special2,scr_combat,scr_movement,scr_team,scr_special1 from link_are_actor where area=?", (ar,))
    p("## 4. Актёры ARE [F link_are_actor + link_cre] (%d)" % len(actors))
    rows = []; unresolved = 0; dlg_by_place = {(r[0], r[1]): r for r in q(L, "select dlg,actor_name,cre,source from link_dlg_place where area=?", (ar,))}
    ploc = collections.defaultdict(list)
    for idx, name, cre, dlg, *scr in actors:
        c = q(L, "select %s from link_cre where resref=?" % ",".join(["resref"] + extra), (cre,)) if cre else []
        if cre and not c: unresolved += 1
        cinfo = dict(zip(["resref"] + extra, c[0])) if c else {}
        rows.append((cre, cinfo.get("ea", ""), cinfo.get("hp", ""), cinfo.get("xp", ""), dlg or "", ",".join(s for s in scr if s), cinfo.get("death2", ""), cinfo.get("f_dead", ""), name))
        for s in scr:
            if s: need_res("script", s, (".baf", ".bcs")); [varset[v.upper()].add("script:" + s) for v, in q(L, "select distinct var from link_script_var where script=?", (s,))]
        if c:
            if cinfo.get("death2"): varset[cinfo["death2"].upper().strip()].add("engine:cre:" + cre)   # death variable (0x2AA); death1 = имя скрипта, не переменная
    grp = collections.OrderedDict()
    for r in rows: grp.setdefault(r[:8], []).append(r[8])
    p("Одинаковые актёры сгруппированы (CRE, EA, HP, XP, диалог, скрипты, death var, f_dead): %d групп." % len(grp))
    table(["CRE", "EA", "HP", "XP", "диалог ARE", "скрипты", "death var", "f_dead", "n", "имена"], [k + (len(v), ", ".join(v[:4]) + (" ..." if len(v) > 4 else "")) for k, v in list(grp.items())[:a.max]])
    # 4b. инвентарь существ с разворотом заглушек RT (rt_text/_nm определены в разделе 3)
    inv_cnt = collections.Counter(r[0].upper() for r in rows if r[0])
    p(); p("### 4b. Инвентарь существ [F link_cre_item; заглушки RT: link_rt_rows, подмена движком [H]]")
    for c_, n_ in sorted(inv_cnt.items()):
        it_ = q(L, "select item,slot from link_cre_item where upper(cre)=?", (c_,))
        if not it_: continue
        # одинаковые предметы в служебных слотах (SelWeapon/SelAbility/Quick*) схлопываем по (предмет)
        agg = collections.OrderedDict()
        for i_, sl_ in it_: agg.setdefault(i_, []).append(sl_)
        rr = [("%s%s" % (i_, " «%s»" % _nm[i_.upper()] if _nm.get(i_.upper()) else ""), ", ".join(sl_), rt_text(i_)) for i_, sl_ in agg.items()]
        p("**%s** (экз. %d; предметов %d, заглушек RT %d)" % (c_, n_, len(agg), sum(1 for r in rr if r[2]))); table(["предмет", "слоты", "варианты RT_*"], cut(rr, a.max))
    p(); dl = q(L, "select dlg,actor_name,cre,source from link_dlg_place where area=?", (ar,))
    dlgs = sorted({r[0] for r in dl}); p("## 5. Диалоги области [F link_dlg_place] (%d)" % len(dlgs))
    drows = []
    for d, an, cre, srcx in dl[:a.max * 2]:
        i = dlg_info(d); r = need_res("dlg", d, (".d",))
        j = q(L, "select count(*) from link_dlg_journal where dlg=?", (d,))[0][0]
        ef = q(L, "select kind,count(*) from link_dlg_effect where dlg=? group by kind", (d,))
        drows.append((d, an, srcx, i[0] if i else "?", i[2] if i else "", j, ", ".join("%s:%d" % e for e in ef[:5]), r[2][:8] if r else "НЕТ"))
    table(["диалог", "актёр", "привязка", "слой", "состояний", "журнал", "эффекты", "sha1"], cut(drows, a.max)); p()
    for d in dlgs:
        for v, in q(L, "select distinct var from link_dlg_var where dlg=?", (d,)): varset[v.upper()].add("dlg:" + d)
    need_cre = [r[2] for r in actors if r[2]]; need["cre"] = len(need_cre); have["cre"] = len(need_cre) - unresolved
    comp_actor = (len(need_cre) - unresolved) / len(need_cre) if need_cre else 1.0
else:
    d = a.dlg.upper(); stamp_kind, stamp_res = "dlg", d
    p("# Context Package: диалог %s" % d); p("Построен %s." % datetime.datetime.now().strftime("%Y-%m-%d %H:%M")); p()
    i = dlg_info(d); r = need_res("dlg", d, (".d",))
    p("## 1. Ресурс [F]"); p("слой/источник: %s | состояний/реплик/журналов: %s | исходник D: %s" % (("%s, %s" % (i[0], i[1])) if i else "нет в dlg_dialogs [?]", ("%s/%s/%s" % (i[2], i[4], i[5])) if i else "?", ("%s, sha1 %s" % (r[1], r[2][:10])) if r else "НЕТ")); p()
    pl = q(L, "select area,actor_name,cre,source from link_dlg_place where dlg=?", (d,))
    p("## 2. Где применяется [F link_dlg_place] (%d)" % len(pl)); table(["область", "актёр", "CRE", "привязка"], cut(pl, a.max)); p()
    jr = q(L, "select journal_kind,strref,count(*) from link_dlg_journal where dlg=? group by 1,2", (d,))
    p("## 3. Журнал (strref) [F] (%d)" % len(jr)); table(["вид", "strref", "n"], cut(jr, a.max)); p()
    ef = q(L, "select kind,arg1,arg2,arg3,count(*) from link_dlg_effect where dlg=? group by 1,2,3,4 order by 5 desc", (d,))
    p("## 4. Эффекты [F] (%d групп)" % len(ef)); table(["вид", "arg1", "arg2", "arg3", "n"], cut(ef, a.max)); p()
    gt = q(L, "select target_type,target_dlg,count(*) from link_dlg_goto where dlg=? and target_dlg!='' and target_dlg!=? group by 1,2", (d, d))
    p("## 5. Внешние переходы [F]"); table(["тип", "в диалог", "n"], cut(gt, a.max)); p()
    for v, in q(L, "select distinct var from link_dlg_var where dlg=?", (d,)): varset[v.upper()].add("dlg:" + d)
    comp_actor = 1.0
# общие скрипты: используются актёрами в >= 5 областях
_sc = collections.defaultdict(set)
for row in q(L, "select area,scr_override,scr_special3,scr_special2,scr_combat,scr_movement,scr_team,scr_special1 from link_are_actor"):
    for s_ in row[1:]:
        if s_: _sc[s_.upper()].add(row[0])
shared = {k for k, v in _sc.items() if len(v) >= 5}
# переменные
p("## %s. Переменные [F link_var_registry, link_var_scoped]" % ("6" if a.area else "6")); p("всего переменных в контексте: %d" % len(varset))
nonok = []; vrows = []; shrows = []
waived = {r[0].upper(): r for r in q(L, "select var,label,reason,evidence from link_var_waivers")}
for v in sorted(varset):
    srcs = varset[v]
    if srcs and all(x.startswith("script:") and x[7:].upper() in shared for x in srcs):
        rg_ = reg.get(v); shrows.append((v, rg_[1] if rg_ else "нет в реестре", rg_[2] if rg_ else "")); continue
    rg = reg.get(v)
    sc = scoped(v); scopes = sorted({s[0] for s in sc}); st = rg[1] if rg else "нет в реестре"
    wv = waived.get(v)
    if st in BLOCK and not wv: nonok.append(v)
    if st in BLOCK and wv: st = "%s (допуск [%s]: %s; %s)" % (st, wv[1], wv[2], wv[3])
    vl = ",".join(sorted({x[0] for x in labels.get(v, [])}))
    vrows.append((v, st, rg[2] if rg else "", (rg[3] + rg[4]) if rg else "", ",".join(scopes), vl))
c = collections.Counter(r[1] for r in vrows); p("по статусам (специфичные): %s" % dict(c))
p("общие скрипты, переменные только из них: %d, статусы %s" % (len(shrows), dict(collections.Counter(r[1] for r in shrows))))
p(); p("Не ok (специфичные), до %d. Блокирующие статусы: %s; остальные информативны:" % (a.max, ", ".join(sorted(BLOCK)))); table(["переменная", "статус", "читателей", "писателей", "области", "метки фактов"], [r for r in vrows if r[1] != "ok"][:a.max]); p()
# оценки
res_need = sum(need[k] for k in ("script", "dlg")); res_have = sum(have[k] for k in ("script", "dlg"))
s_res = (res_have + have.get("cre", 0)) / ((res_need + need.get("cre", 0)) or 1)
s_links = min(comp_actor, 1 - (len(nonok) / len(vrows)) if vrows else 1.0)
nver = sum(1 for r in vrows if "V" in r[5]); s_ver = nver / len(vrows) if vrows else 0.0
p("## Полнота"); p("- resources: %.0f%% (исходники скриптов/диалогов в экспорте и CRE в link_cre)" % (100 * s_res))
p("- links: %.0f%% (минимум из доли актёров с разрешённым CRE и доли специфичных переменных без блокирующего статуса)" % (100 * s_links))
p("- verified: %.0f%% (переменные с меткой [V] в fact_labels; проверка в игре)" % (100 * s_ver))
blockers = []
if s_res < 1: blockers.append("нет исходников у части ресурсов")
if nonok: blockers.append("%d переменных в блокирующем статусе (%s): %s" % (len(nonok), "/".join(sorted(BLOCK)), ", ".join(nonok[:8])))
p("- правка допустима: %s" % ("да, с обычными проверками [H]" if not blockers else "НЕТ, сначала закрыть: " + "; ".join(blockers) + " [H]"))
p("- слой квестов: не построен [?]; EE/IEex-компоненты, меняющие эти ресурсы: не проверены [?]")
txt = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt); print("записано", a.out)
else: print(txt)
if a.stamp and TL >= {"card_stamp", "export_snapshot"}:
    sid = q(L, "select max(id) from export_snapshot")[0][0]
    L.execute("insert into card_stamp values(?,?,?,?,?)", (stamp_kind, stamp_res, hashlib.sha1("".join(sorted(used_sha)).encode()).hexdigest(), sid, datetime.datetime.now().isoformat(timespec="seconds"))); L.commit()
