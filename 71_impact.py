#!/usr/bin/env python3
# 71_impact.py: Impact Analysis: что затронет изменение переменной (--var) или диалога (--dlg). Только чтение БД.
#   py 71_impact.py --links atlas_links.db --var US_MALISON_SYNC [--out imp_x.md]
#   py 71_impact.py --links atlas_links.db --dlg 10REIG
import argparse, collections, datetime, sqlite3, sys
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); ap.add_argument("--var", action="append"); ap.add_argument("--dlg", action="append")
ap.add_argument("--out"); ap.add_argument("--max", type=int, default=30); a = ap.parse_args()
if not (a.var or a.dlg): sys.exit("нужен --var или --dlg")
L = sqlite3.connect(a.links)
def q(sql, args=()):
    try: return L.execute(sql, args).fetchall()
    except Exception: return []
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
_gl = {r[0]: r[1] for r in q("select rel_path,game_layer from res_game_layer")}
prov = {(r[0], r[1]): (_gl.get(r[3], r[2] + "(папка экспорта)"), r[3], r[4]) for r in q("select resref,ext,layer,rel_path,sha1 from res_current")}
def layer(name, exts):
    for e in exts:
        if (name.upper(), e) in prov: return "%s %s" % (prov[(name.upper(), e)][0], prov[(name.upper(), e)][2][:8])
    return "нет"
def where_script(s):
    s = s.upper(); res = collections.Counter()
    for (ar,) in q("select area from link_script_area where script=?", (s,)): res[ar + " (скрипт области)"] += 1
    for col in ("scr_override", "scr_special3", "scr_special2", "scr_combat", "scr_movement", "scr_team", "scr_special1"):
        for ar, n in q("select area,count(*) from link_are_actor where upper(%s)=? group by area" % col, (s,)): res[ar + " (актёры ARE)"] += n
    cc = []
    for col in ("scr_override", "scr_special3", "scr_special2", "scr_combat", "scr_movement", "scr_team", "scr_special1"):
        cc += [r[0] for r in q("select resref from link_cre where upper(%s)=?" % col, (s,))]
    return res, sorted(set(cc))
def where_dlg(d):
    return [(r[0], r[1], r[3]) for r in q("select area,actor_name,cre,source from link_dlg_place where dlg=?", (d.upper(),))]
p("# Impact Analysis"); p("Построен %s. Только чтение; метки [F]/[I]/[H]/[?]." % datetime.datetime.now().strftime("%Y-%m-%d %H:%M")); p()
checklist = ["Совпадает ли ресурс с компонентом EE/IEex или другим модом (Components-IWD2EE.txt, WeiDU.log) [?: не проверено автоматически]",
             "Слой ресурса: правка идёт через WeiDU поверх override; BIF-оригинал не трогаем [F правило проекта]",
             "Сохранения: новая переменная безопасна, переименование/смена области ломает старые сейвы [H]",
             "Журнал/XP/предметы, которые пишут затронутые диалоги (раздел эффектов) не должны выдаваться дважды [H]",
             "Тест в игре: путь с переменной = 0 и = 1, затем сейв/загрузка [H]"]
for v in (a.var or []):
    v = v.upper(); p("## Переменная %s" % v)
    rg = q("select status,n_read,n_write,n_engine_write,note from link_var_registry where var=?", (v,))
    p("реестр: %s" % (("статус %s | читателей %s | писателей %s | писателей движка %s | %s" % rg[0]) if rg else "нет в реестре [?]"))
    lab = q("select label,source,note from fact_labels where upper(subject)=?", (v,)); 
    if lab: p("метки фактов: " + "; ".join("[%s] %s (%s)" % x for x in lab))
    sc = q("select scope,access,src_type,src,fn,n from link_var_scoped where var=? order by access desc,scope,src_type,src", (v,))
    p(); p("### Кто читает и пишет [F]"); table(["область", "доступ", "тип", "источник", "функция", "n", "слой"], [r + (layer(r[3], (".baf", ".bcs") if r[2] == "script" else (".d",) if r[2] == "dlg" else ()) if r[2] in ("script", "dlg") else "движок",) for r in sc[:a.max]])
    scopes = {r[0] for r in sc}; rs = {r[0] for r in sc if r[1] == "read"}; ws = {r[0] for r in sc if r[1] == "write"}
    if rs and ws and not (rs & ws): p("\n⚠ чтение и запись в разных областях: читают %s, пишут %s [F]" % (sorted(rs), sorted(ws)))
    p(); p("### Где это работает [F link_dlg_place, link_are_actor, link_script_area]")
    rows = []; areas = set(); cres = set()
    for st, src in sorted({(r[2], r[3]) for r in sc if r[2] in ("script", "dlg")}):
        if st == "dlg":
            for ar, an, sr in where_dlg(src): rows.append(("dlg " + src, ar, an, sr)); areas.add(ar)
        else:
            res, cc = where_script(src)
            for k, n in res.items(): rows.append(("script " + src, k, n, "")); areas.add(k.split(" ")[0])
            cres |= set(cc)
    for st, src in sorted({(r[2], r[3]) for r in sc if r[2] in ("cre", "are_actor")}): rows.append((st + " " + src, "", "", "движок"))
    table(["источник", "область/где", "актёр/число", "привязка"], cut(rows, a.max * 2))
    p("\nзатронутые области: %d %s | CRE со скриптами из списка: %d" % (len(areas), sorted(areas)[:20], len(cres)))
    near = q("select var,status from link_var_registry where status in ('typo_candidate','orphan_reader') and note like ?", ("%" + v + "%",))
    if near: p("связанные находки реестра: " + ", ".join("%s(%s)" % x for x in near[:10]))
    p()
for d in (a.dlg or []):
    d = d.upper(); p("## Диалог %s" % d)
    p("слой: %s" % layer(d, (".d",)))
    wh = where_dlg(d); p("применяется: " + (", ".join("%s/%s (%s)" % x for x in wh) if wh else "нигде [?]")); p()
    ef = q("select kind,arg1,arg2,arg3,count(*) from link_dlg_effect where dlg=? group by 1,2,3,4 order by 5 desc", (d,))
    p("### Что диалог меняет [F link_dlg_effect]"); table(["вид", "arg1", "arg2", "arg3", "n"], cut(ef, a.max)); p()
    jr = q("select journal_kind,strref from link_dlg_journal where dlg=?", (d,)); p("журнал: %d записей (strref: %s)" % (len(jr), ", ".join(str(x[1]) for x in jr[:12]))); p()
    wv = [r[0] for r in q("select distinct upper(var) from link_dlg_var where dlg=? and access='write'", (d,))]
    p("### Кто читает переменные, которые пишет диалог [F link_var_scoped]")
    rows = []
    for v in wv:
        rd = [x for x in q("select src_type,src,scope from link_var_scoped where var=? and access='read'", (v,)) if not (x[0] == "dlg" and x[1] == d)]
        rows.append((v, len(rd), ", ".join("%s:%s" % (x[0], x[1]) for x in rd[:5])))
    table(["переменная", "внешних читателей", "кто (до 5)"], sorted(rows, key=lambda r: -r[1])[:a.max]); p()
    ro = [r for r in rows if r[1] == 0]; p("пишет, но никто вне диалога не читает: %d %s" % (len(ro), [r[0] for r in ro[:15]])); p()
p("## Чек-лист перед правкой")
for c in checklist: p("- " + c)
txt = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt); print("записано", a.out)
else: print(txt)
