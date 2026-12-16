#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""exp60key_extract.py v0.1 - ТОЛЬКО ЧТЕНИЕ. Выгрузка сырых фактов по одному квесту для read-only эксперимента.

Ничего не меняет: базы открываются как mode=ro, CSV читаются, результат пишется в ОДИН новый файл (по умолчанию
exp60key_raw.txt в текущей папке; не кладите его в scripts и out_run).

Что выгружает (по переменной --var, по умолчанию 60KEY_QUEST, и по диалогам --dlg):
  quest_edge.csv и var_index.csv: строки переменной; atlas.db: dlg_dialogs, dlg_states, dlg_transitions (только те, где
  cond/action упоминают переменную или предмет), dlg_vars; atlas_links.db: link_dlg_var, link_dlg_place, link_cre,
  link_are_actor, link_dlg_effect, link_dlg_journal, link_script_var, link_script, link_script_area, link_script_effect,
  link_var_registry/usage/scoped/scope_check/waivers, fact_labels, export_snapshot, res_current, res_game_layer,
  res_registry, res_conflicts; предмет --item (по умолчанию 60KEY): link_cre_item, items_stats, are_container_items,
  are_ground_items.

Запуск (Windows):
  py exp60key_extract.py --tools "C:\\Games\\IWD2_Atlas_Tools" --q84 "C:\\Games\\IWD2_Atlas_Tools\\scripts\\out_run\\q84"
Присылайте exp60key_raw.txt.
"""
import argparse, csv, os, sqlite3, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

DEF_DLGS = ["60JERMS2", "60GERBA2", "60NATHA2", "60SHEEM2", "60CONLA2"]
CUT = 200

def find_db(root, name):
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f.lower() == name:
                return os.path.join(dp, f)
    return None

def opn(path):
    return sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)

def cut(v):
    s = "" if v is None else str(v).replace("\r", " ").replace("\n", " ").replace("\t", " ")
    return s if len(s) <= CUT else s[:CUT] + "..."

class Out:
    def __init__(self):
        self.lines = []
    def w(self, s=""):
        self.lines.append(s)
    def section(self, title, cols, rows):
        self.w("")
        self.w("== %s  (строк: %d)" % (title, len(rows)))
        if cols:
            self.w("\t".join(cols))
        for r in rows:
            self.w("\t".join(cut(x) for x in r))

def q(con, sql, params=()):
    try:
        cur = con.execute(sql, params)
        return [d[0] for d in cur.description], cur.fetchall()
    except Exception as e:
        return ["ошибка"], [(str(e) + " | " + sql[:80],)]

def inlist(n):
    return ",".join("?" * n) if n else "''"

def csv_rows(path, var, o, title):
    if not path or not os.path.isfile(path):
        o.section(title + " (файла нет: %s)" % path, [], [])
        return
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        rd = list(csv.reader(f, delimiter=";"))
    hdr = rd[0] if rd else []
    rows = [r for r in rd[1:] if r and r[0].strip().upper() == var.upper()]
    o.section(title, hdr, rows)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", default=r"C:\Games\IWD2_Atlas_Tools")
    ap.add_argument("--q84", default="")
    ap.add_argument("--var", default="60KEY_QUEST")
    ap.add_argument("--item", default="60KEY")
    ap.add_argument("--dlg", action="append", default=[])
    ap.add_argument("--out", default="exp60key_raw.txt")
    a = ap.parse_args()
    o = Out()
    o.w("exp60key_extract v0.1; var=%s item=%s" % (a.var, a.item))
    atlas = find_db(a.tools, "atlas.db")
    links = find_db(a.tools, "atlas_links.db")
    o.w("atlas.db: %s" % atlas)
    o.w("atlas_links.db: %s" % links)
    if a.q84:
        csv_rows(os.path.join(a.q84, "quest_edge.csv"), a.var, o, "quest_edge.csv: переменная")
        csv_rows(os.path.join(a.q84, "var_index.csv"), a.var, o, "var_index.csv: переменная")
    L = opn(links) if links else None
    A = opn(atlas) if atlas else None
    vl = "%" + a.var.upper() + "%"
    il = a.item.upper()
    dlgs = set(x.upper() for x in (a.dlg or DEF_DLGS))
    scripts = set()
    if L:
        c, r = q(L, "select distinct dlg from link_dlg_var where upper(var) like ?", (vl,))
        dlgs |= set(x[0].upper() for x in r if x and x[0])
        c, r = q(L, "select distinct script from link_script_var where upper(var) like ?", (vl,))
        scripts = set(x[0] for x in r if x and x[0])
    dl = sorted(dlgs)
    sl = sorted(scripts)
    o.w("")
    o.w("диалоги в выборке: %s" % dl)
    o.w("скрипты в выборке: %s" % sl)
    if A:
        c, r = q(A, "select * from dlg_dialogs where upper(dlg) in (%s)" % inlist(len(dl)), dl)
        o.section("atlas.db: dlg_dialogs", c, r)
        c, r = q(A, "select dlg,state,idx,cond,reply_strref,text,action,journal_kind,journal_strref,journal_text,target_type,target_dlg,target_state "
                    "from dlg_transitions where upper(dlg) in (%s) and (upper(cond) like ? or upper(action) like ? or upper(cond) like ? or upper(action) like ?) order by dlg,state,idx"
                 % inlist(len(dl)), dl + [vl, vl, "%" + il + "%", "%" + il + "%"])
        o.section("atlas.db: dlg_transitions, где cond/action упоминает переменную или предмет", c, r)
        pairs = sorted(set((x[0], x[1]) for x in r))
        rows = []
        for d, s in pairs:
            cc, rr = q(A, "select dlg,state,weight,trigger,say_strref,text,from_refs from dlg_states where dlg=? and state=?", (d, s))
            rows += rr
        o.section("atlas.db: dlg_states этих состояний", ["dlg", "state", "weight", "trigger", "say_strref", "text", "from_refs"], rows)
        c, r = q(A, "select * from dlg_vars where upper(var) like ? order by dlg", (vl,))
        o.section("atlas.db: dlg_vars по переменной", c, r)
        c, r = q(A, "select source,target,type from graph_edges where upper(source) like ? or upper(target) like ? limit 60", (vl, vl))
        o.section("atlas.db: graph_edges (устаревшая ветка)", c, r)
        c, r = q(A, "select resref,name,item_type,name_source from items_stats where upper(resref) like ?", (il + "%",))
        o.section("atlas.db: items_stats по предмету", c, r)
        c, r = q(A, "select * from are_container_items where upper(item_resref) like ?", (il + "%",))
        o.section("atlas.db: are_container_items по предмету", c, r)
        c, r = q(A, "select * from are_ground_items where upper(item_resref) like ?", (il + "%",))
        o.section("atlas.db: are_ground_items по предмету", c, r)
    if L:
        for t, col in (("link_dlg_var", "var"), ("link_var_registry", "var"), ("link_var_usage", "var"), ("link_var_scoped", "var"), ("link_var_scope_check", "var")):
            c, r = q(L, "select * from %s where upper(%s) like ?" % (t, col), (vl,))
            o.section("links: " + t, c, r)
        c, r = q(L, "select * from link_var_waivers where upper(var) like ?", (vl,))
        o.section("links: link_var_waivers", c, r)
        c, r = q(L, "select * from fact_labels where upper(subject) like ? or upper(subject) like ?", (vl, "%" + il + "%"))
        o.section("links: fact_labels", c, r)
        c, r = q(L, "select * from export_snapshot")
        o.section("links: export_snapshot", c, r)
        if dl:
            c, r = q(L, "select * from link_dlg_place where upper(dlg) in (%s)" % inlist(len(dl)), dl)
            o.section("links: link_dlg_place", c, r)
            c, r = q(L, "select resref,dialog,scr_override,scr_special1,scr_special2,scr_special3,death1,death2,death3,f_dead,f_kill from link_cre where upper(dialog) in (%s)" % inlist(len(dl)), dl)
            o.section("links: link_cre с этими диалогами", c, r)
            cres = [x[0] for x in r if x and x[0]]
            c, r = q(L, "select * from link_are_actor where upper(dialog) in (%s) or upper(cre) in (%s)" % (inlist(len(dl)), inlist(len(cres))), dl + [x.upper() for x in cres])
            o.section("links: link_are_actor (по диалогу актёра или CRE)", c, r)
            c, r = q(L, "select * from link_dlg_effect where upper(dlg) in (%s) and (upper(raw) like ? or upper(arg1) like ? or upper(arg1) like ?)" % inlist(len(dl)), dl + [vl, vl, "%" + il + "%"])
            o.section("links: link_dlg_effect (переменная или предмет)", c, r)
            c, r = q(L, "select * from link_dlg_journal where upper(dlg) in (%s)" % inlist(len(dl)), dl)
            o.section("links: link_dlg_journal этих диалогов (все строки)", c, r)
        if sl:
            c, r = q(L, "select * from link_script where upper(resref) in (%s)" % inlist(len(sl)), [x.upper() for x in sl])
            o.section("links: link_script", c, r)
            c, r = q(L, "select * from link_script_var where upper(var) like ? order by script,block", (vl,))
            o.section("links: link_script_var по переменной", c, r)
            c, r = q(L, "select * from link_script_area where upper(script) in (%s)" % inlist(len(sl)), [x.upper() for x in sl])
            o.section("links: link_script_area", c, r)
        c, r = q(L, "select * from link_script_effect where upper(arg1) like ? or upper(arg2) like ? or upper(arg3) like ?", ("%" + il + "%",) * 3)
        o.section("links: link_script_effect (предмет)", c, r)
        c, r = q(L, "select * from link_cre_item where upper(item) like ?", (il + "%",))
        o.section("links: link_cre_item (предмет)", c, r)
        res = sorted(set([x.upper() for x in dl] + [x.upper() for x in sl]))
        if res:
            for t in ("res_current", "res_game_layer", "res_registry", "res_conflicts"):
                c, r = q(L, "select * from %s where upper(resref) in (%s)" % (t, inlist(len(res))), res)
                o.section("links: " + t, c, r)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(o.lines))
    print("Записано: %s (%d строк)" % (os.path.abspath(a.out), len(o.lines)))

if __name__ == "__main__":
    main()
