#!/usr/bin/env python3
# 54_card.py: компактные карточки из atlas.db + atlas_links.db (только чтение). Вывод в Markdown на stdout.
#   py 54_card.py --db atlas.db --links atlas_links.db --dlg 10BROGAN
#   py 54_card.py ... --var DOCK_GOBLIN_QUEST
#   py 54_card.py ... --area AR1000
#   py 54_card.py ... --cre 10BROGAN
#   py 54_card.py ... --unbound --export "C:\Games\IWD2_Atlas_Raw"   (откуда достижимы диалоги без привязки к ARE/CRE)
import argparse, collections, os, re, sqlite3

ap = argparse.ArgumentParser()
ap.add_argument("--db", required=True)
ap.add_argument("--links", required=True)
ap.add_argument("--dlg"); ap.add_argument("--var"); ap.add_argument("--area"); ap.add_argument("--cre")
ap.add_argument("--unbound", action="store_true"); ap.add_argument("--export", default="")
ap.add_argument("--max", type=int, default=14)
a = ap.parse_args()
M = a.max
src = sqlite3.connect("file:%s?mode=ro" % a.db.replace("\\", "/"), uri=True)
lk = sqlite3.connect("file:%s?mode=ro" % a.links.replace("\\", "/"), uri=True)

def L(sql, args=()):
    try:
        return lk.execute(sql, args).fetchall()
    except Exception as e:
        return [("ERR", str(e)[:100])]

def S(sql, args=()):
    try:
        return src.execute(sql, args).fetchall()
    except Exception as e:
        return [("ERR", str(e)[:100])]

def cut(s, n=90):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n - 1] + "…"

def usage(var):
    w = [r for r in L("select src_type,src,fn,sum(n) from link_var_usage where var=? and access='write' group by 1,2,3", (var,))]
    r = [r for r in L("select src_type,src,fn,sum(n) from link_var_usage where var=? and access='read' group by 1,2,3", (var,))]
    return w, r

def places(dlg):
    return L("select area,actor_name,cre,source from link_dlg_place where dlg=? limit 8", (dlg.upper(),))

if a.dlg:
    d = a.dlg.upper()
    print("# Диалог %s" % d)
    print(S("select layer,source,states,transitions,replies,journals from dlg_dialogs where upper(dlg)=?", (d,)))
    print("\n**Размещение:**", "; ".join("%s/%s (CRE %s, %s)" % p for p in places(d)) or "нет привязки к ARE/CRE")
    print("\n**Журнал (первые %d):**" % M)
    for r in S("""select state,idx,journal_kind,journal_strref,journal_text from dlg_transitions
                  where upper(dlg)=? and journal_strref is not null and journal_strref<>'' limit ?""", (d, M)):
        print("- s%s.%s %s #%s: %s" % (r[0], r[1], r[2], r[3], cut(r[4])))
    print("\n**Эффекты (опорные):**")
    for k in ("xp_var", "xp_party", "item_create", "item_give", "item_take", "item_destroy", "gold_take", "join", "leave", "store", "ea_change", "spawn", "dialog_set"):
        rows = L("select state,idx,arg1,arg2 from link_dlg_effect where dlg=? and kind=?", (d, k))
        if rows:
            print("- %s (%d): %s" % (k, len(rows), "; ".join("s%s.%s %s %s" % (r[0], r[1], r[2], r[3]) for r in rows[:M // 2])))
    print("\n**Переменные:**")
    mine = L("select var,access,group_concat(distinct place) from link_dlg_var where dlg=? group by var,access", (d,))
    wr = [m for m in mine if m[1] == "write"]; rd = [m for m in mine if m[1] == "read"]
    for m in wr[:M]:
        w, r = usage(m[0])
        print("- пишет %s [%s]; всего писателей %d, читателей %d" % (m[0], cut(m[2], 40), len(w), len(r)))
    print("- читает: %s" % ", ".join(m[0] for m in rd[:M * 2]))
    print("\n**Внешние переходы:**", "; ".join(sorted(set("%s:%s" % (r[0], r[1]) for r in L(
        "select target_dlg,target_state from link_dlg_goto where dlg=? and target_dlg<>'' and upper(target_dlg)<>?", (d, d))))[:M]))

elif a.var:
    v = a.var.upper()
    print("# Переменная %s" % v)
    w, r = usage(v)
    print("**Писатели (%d):**" % len(w))
    for x in w[:M]:
        print("- %s %s: %s ×%s" % x)
    print("**Читатели (%d):**" % len(r))
    for x in r[:M * 2]:
        pl = places(x[1]) if x[0] == "dlg" else []
        print("- %s %s: %s ×%s%s" % (x + ((" | " + pl[0][0] + "/" + pl[0][1]) if pl else "",)))
    cres = L("select resref from link_cre where upper(death1)=? or upper(death2)=? or upper(death3)=?", (v, v, v))
    if cres:
        print("**Death variable у CRE:**", ", ".join(c[0] for c in cres))
    if v.endswith("_DEAD"):
        print("**Актёры ARE с именем %s:**" % v[:-5], L("select area,cre from link_are_actor where upper(name)=?", (v[:-5],)))

elif a.area:
    ar = a.area.upper()
    print("# Область %s" % ar)
    print("скрипт области:", S("select area_script,area_type,can_rest from locations where upper(area_code)=?", (ar,)))
    print("выходы:", sorted(set(r[0] for r in S("select target_area from are_regions where upper(location)=? and target_area<>''", (ar,))))[:M])
    acts = L("select name,cre,dialog,scr_override from link_are_actor where area=? order by name", (ar,))
    print("\n**Актёры (%d), с диалогом или скриптом:**" % len(acts))
    for x in [x for x in acts if (x[2] or x[3])][:M * 2]:
        print("- %s: CRE %s, диалог %s, скрипт %s" % x)
    sc = L("select script from link_script_area where area=?", (ar,))
    for (s,) in sc:
        print("\n**Скрипт %s:** блоков %s" % (s, L("select n_blocks from link_script where resref=?", (s,))))
        for k, n in L("select kind,count(*) from link_script_effect where script=? group by 1 order by 2 desc", (s,)):
            print("- %s ×%d" % (k, n))
        print("- пишет:", ", ".join(r[0] for r in L("select distinct var from link_script_var where script=? and access='write' limit ?", (s, M * 2))))

elif a.cre:
    c = a.cre.upper()
    print("# CRE %s" % c)
    print(L("select ea,xp,gold,hp,dialog,scr_override,scr_combat,death1,death2,death3 from link_cre where upper(resref)=?", (c,)))
    print("размещён:", L("select area,name,dialog from link_are_actor where upper(cre)=? limit ?", (c, M)))
    print("инвентарь:", ", ".join("%s:%s" % (r[0], r[1]) for r in L("select slot,item from link_cre_item where upper(cre)=?", (c,))))

elif a.unbound:
    dl = set(r[0].upper() for r in S("select dlg from dlg_dialogs"))
    placed = set(r[0] for r in L("select distinct dlg from link_dlg_place"))
    bycre = set(r[0].upper() for r in L("select distinct dialog from link_cre where dialog<>''"))
    left = sorted(dl - placed - bycre)
    hits = collections.defaultdict(set)
    if a.export:
        pats = {d: re.compile(r'"%s"' % re.escape(d), re.I) for d in left}
        for root, _, fs in os.walk(a.export):
            for f in fs:
                if f.lower().endswith(".baf"):
                    try:
                        t = open(os.path.join(root, f), encoding="cp1251", errors="replace").read()
                    except Exception:
                        continue
                    for d, p in pats.items():
                        if p.search(t):
                            hits[d].add(os.path.splitext(f)[0].upper())
    print("# Диалоги без привязки к ARE/CRE: %d" % len(left))
    cls = collections.Counter()
    for d in left:
        frm = sorted(set(r[0] for r in L("select dlg from link_dlg_goto where upper(target_dlg)=? and upper(dlg)<>?", (d, d))))
        sc = sorted(hits.get(d, []))
        k = "из диалогов" if frm else ("из скриптов" if sc else "нигде не вызывается")
        cls[k] += 1
        print("- %s: %s | от диалогов: %s | в скриптах: %s" % (d, k, ", ".join(frm[:5]) or "-", ", ".join(sc[:5]) or "-"))
    print("\nпо классам:", dict(cls))
else:
    print("нужен один из флагов: --dlg, --var, --area, --cre, --unbound")
