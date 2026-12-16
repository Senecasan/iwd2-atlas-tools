# -*- coding: utf-8 -*-
"""85: need_export.txt - переменные, которые читают диалоги из blind_candidates.csv,
но у которых нет полного набора писателей в D/BAF. Куда смотреть дальше (экспорт из Near Infinity).
Вход (из out_run): q84\var_index.csv, vd\var_domains.csv, blind_candidates.csv
Выход: need_export.csv, need_export.txt (<= 3 КБ)"""
import csv, os, sys, argparse, collections

def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="out_run"); a = ap.parse_args()
    o = a.out
    blind = {r["dlg"].upper() for r in rd(os.path.join(o, "blind_candidates.csv"))}
    dom = {r["var"]: r for r in rd(os.path.join(o, "vd", "var_domains.csv"))}
    readers, writers = collections.defaultdict(set), set()
    for r in rd(os.path.join(o, "q84", "var_index.csv")):
        v = r["var"]
        if r["role"] == "W": writers.add(v)
        elif r["role"] == "R": readers[v].add(os.path.splitext(r["res"])[0].upper())
    act = {}
    ap_ = os.path.join(o, "are_actors.csv")
    if os.path.isfile(ap_):
        for r in rd(ap_): act.setdefault(r["actor_name"].upper(), set()).add(r["area"])
    cre = set(); cp = os.path.join(o, "cre_names.csv")
    cdv = set()
    if os.path.isfile(cp):
        rr = rd(cp); cre = {r["script_name"].upper() for r in rr}
        cdv = {r.get("death_set", "").upper() for r in rr} | {r.get("death_inc", "").upper() for r in rr}; cdv.discard("")
    areas = {r["area"].upper() for r in rd(ap_)} if os.path.isfile(ap_) else set()
    rows = []
    for v, rs in readers.items():
        hit = sorted(rs & blind)
        if not hit: continue
        d = dom.get(v)
        if d is not None and d["files"] and d["closed"] != "1": kind = "open_writer"      # писатель есть, но не константа (IncrementGlobal и т.п.)
        elif d is not None and d["closed"] == "1": continue
        elif v.upper().endswith("_VISITED") and v.upper()[:-8] in areas: continue   # вход в область, пишет движок [V: GAM AR1000]
        elif v.upper() in cdv: continue                                               # переменная смерти в поле CRE (Death variable)
        elif v.upper().endswith("_DEAD") and v.upper()[:-5] in cre: continue          # существо создаётся скриптом, имя = Script name CRE
        elif v.upper().endswith("_DEAD") and v.upper()[:-5] in act: continue  # решено: движок пишет по имени актёра ARE
        elif v.upper().endswith("_DEAD"): kind = "death_var"       # актёра с таким именем в ARE нет
        elif v.upper().endswith("_VISITED"): kind = "visited"      # [H] посещение области, ставит движок или скрипт области
        elif v not in writers or d is None: kind = "no_writer"      # в D/BAF не пишется вообще
        elif d["closed"] != "1": kind = "open_writer"
        else: continue
        rows.append([kind, v, ";".join(hit), d["files"] if d else "", d["open_writers"] if d else "", d["lua"] if d else ""])
    rows.sort(key=lambda r: (r[0], -len(r[2].split(";")), r[1]))
    with open(os.path.join(o, "need_export.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(["kind", "var", "blind_dialogs", "writer_files", "open_writers", "lua"]); w.writerows(rows)
    g = {k: [r for r in rows if r[0] == k] for k in ("death_var", "visited", "no_writer", "open_writer")}
    L = ["# need_export (%d перем.), диалогов в blind: %d" % (len(rows), len(blind)), ""]
    for k, t in (("death_var", "## death_var: *_DEAD, актёра с таким именем в ARE нет (или are_actors.csv не создан) [?]"), ("visited", "## visited: *_VISITED, движок или скрипт области [H]"),
                 ("no_writer", "## no_writer: ARE/CRE/BCS в BIF/Lua/движок [H]"), ("open_writer", "## open_writer: писатель есть, значение не константа [H]")):
        L.append(t)
        for r in g[k][:25]: L.append("%s  <- %s" % (r[1], r[2]))
        L.append("")
    txt = "\n".join(L)
    if len(txt.encode("utf-8")) > 3000: txt = txt.encode("utf-8")[:2900].decode("utf-8", "ignore") + "\n... (полный список: need_export.csv)"
    open(os.path.join(o, "need_export.txt"), "w", encoding="utf-8").write(txt)
    print(txt)

if __name__ == "__main__": main()
