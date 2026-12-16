#!/usr/bin/env python3
# 61_var_registry.py: реестр переменных. Для каждой переменной (имя, верхний регистр) считает читателей и писателей и присваивает статус.
# Пишет таблицу link_var_registry в atlas_links.db и CSV. Только чтение остальных таблиц. Запуск (после 51-53, 59):
#   py 61_var_registry.py --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" --export "C:\Games\IWD2_Atlas_Raw" --csv var_registry.csv > registry_report.txt
# Статусы:
#   ok                  есть читатель и писатель (скрипт или диалог)
#   engine_writer_only  писатель только движок по правилу смерти (CRE/актёр ARE)
#   engine_name         *_VISITED, *_REVEALED, KILL_*_CNT, TEAM_n_ENEMY: ведёт сам движок
#   lua_or_table        нет писателя в BAF/D, но имя встречается в .lua/.2da экспорта (IEex и таблицы)
#   typo_candidate      читается без писателя; есть похожее имя среди записываемых (difflib >= 0.85)
#   dead_content        читается без писателя и только в диалогах, не размещённых в ARE/CRE
#   orphan_reader       читается без писателя, нигде не пишется
#   write_only          пишется, но не читается
import argparse, collections, csv, difflib, os, re, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); ap.add_argument("--export", default=""); ap.add_argument("--csv", default="var_registry.csv")
a = ap.parse_args()
db = sqlite3.connect(a.links)
U = lambda x: (x or "").strip().upper()
rd, wr = collections.defaultdict(set), collections.defaultdict(set)
for v, t, s, ac in db.execute("select var,src_type,src,access from link_var_usage"):
    (wr if ac == "write" else rd)[U(v)].add((t, s))
placed = set(r[0].upper() for r in db.execute("select distinct dlg from link_dlg_place"))
placed |= set(r[0].upper() for r in db.execute("select distinct dialog from link_cre where dialog<>''"))
tokens = set()
if a.export:
    rx = re.compile(r"[A-Za-z0-9_]{4,}")
    for root, _, fs in os.walk(a.export):
        for f in fs:
            if f.lower().endswith((".lua", ".2da")):
                try:
                    tokens.update(x.upper() for x in rx.findall(open(os.path.join(root, f), encoding="cp1251", errors="replace").read()))
                except Exception:
                    pass
ENG = lambda v: v.endswith("_VISITED") or v.endswith("_REVEALED") or (v.startswith("KILL_") and v.endswith("_CNT")) or (v.startswith("TEAM_") and v.endswith("_ENEMY"))
written_main = sorted(v for v, w in wr.items() if any(t not in ("cre", "are_actor", "cre_emb") for t, _ in w))
written_all = sorted(wr)
out = []
for v in sorted(set(rd) | set(wr)):
    R, W = rd.get(v, set()), wr.get(v, set())
    main_w = [x for x in W if x[0] not in ("cre", "are_actor", "cre_emb")]
    if R and main_w: st, note = "ok", ""
    elif R and W: st, note = "engine_writer_only", ",".join(sorted(set(s for _, s in W)))[:60]
    elif R and ENG(v): st, note = "engine_name", ""
    elif R and v in tokens: st, note = "lua_or_table", ""
    elif R:
        cm = difflib.get_close_matches(v, written_all, n=1, cutoff=0.85)
        if cm: st, note = "typo_candidate", cm[0]
        elif all(t == "dlg" and s.upper() not in placed for t, s in R): st, note = "dead_content", ""
        else: st, note = "orphan_reader", ""
    elif W: st, note = "write_only", ""
    else: continue
    out.append((v, st, len(R), len(main_w), len(W) - len(main_w), note,
                ";".join(sorted("%s:%s" % x for x in R))[:120], ";".join(sorted("%s:%s" % x for x in main_w))[:120]))
db.executescript("drop table if exists link_var_registry; create table link_var_registry(var text primary key, status text, n_read int, n_write int, n_engine_write int, note text, readers text, writers text);")
db.executemany("insert into link_var_registry values(?,?,?,?,?,?,?,?)", out); db.commit()
with open(a.csv, "w", newline="", encoding="utf-8-sig") as fh:
    cw = csv.writer(fh); cw.writerow(["var", "status", "n_read", "n_write", "n_engine_write", "note", "readers", "writers"]); cw.writerows(out)
c = collections.Counter(r[1] for r in out)
print("переменных:", len(out), "| статусы:", dict(c.most_common()))
for st in ("typo_candidate", "orphan_reader", "dead_content"):
    print("\n== %s ==" % st)
    for r in out:
        if r[1] == st:
            print("- %s | читают: %s | %s" % (r[0], r[6][:70], r[5]))
