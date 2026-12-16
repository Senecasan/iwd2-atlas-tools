#!/usr/bin/env python3
# 66_game_layer.py: игровой слой ресурса (override или BIF) по строке `// source :` в шапке .d/.baf. Не путать с папкой экспорта (res_registry.layer).
# Пишет res_game_layer(rel_path, resref, ext, game_source, game_layer) и печатает отчёт.
#   py 66_game_layer.py --export "C:\Games\IWD2_Atlas_Raw" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > game_layer_report.txt
import argparse, collections, os, re, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--export", required=True); ap.add_argument("--links", required=True); a = ap.parse_args()
db = sqlite3.connect(a.links)
sid = db.execute("select max(id) from export_snapshot").fetchone()[0]
rows = db.execute("select resref,ext,rel_path from res_registry where snapshot_id=? and ext in ('.d','.baf','.bcs')", (sid,)).fetchall()
db.executescript("drop table if exists res_game_layer; create table res_game_layer(rel_path text, resref text, ext text, game_source text, game_layer text); create index i_gl on res_game_layer(resref, ext);")
pat = re.compile(r"//\s*source\s*:\s*(.+)", re.I); out = []
for resref, ext, rel in rows:
    try:
        with open(os.path.join(a.export, rel), "rb") as f: head = f.read(2048).decode("cp1251", "replace")
    except Exception: head = ""
    m = pat.search(head); src = m.group(1).strip() if m else ""
    low = src.lower()
    lay = "override" if "override" in low else "bif" if ".bif" in low else ("unknown" if src else "no_header")
    out.append((rel, resref, ext, src, lay))
db.executemany("insert into res_game_layer values(?,?,?,?,?)", out); db.commit()
print("снимок %d, файлов %d" % (sid, len(out)))
by = collections.Counter((o[2], o[4]) for o in out)
for k, v in sorted(by.items()): print("  %s %s: %d" % (k[0], k[1], v))
g = collections.defaultdict(set)
for rel, resref, ext, src, lay in out:
    if lay in ("override", "bif"): g[(resref, ext)].add(lay)
mix = sorted(k for k, v in g.items() if len(v) > 1)
print("\nресурсы, у которых разные копии экспорта имеют разные игровые слои: %d" % len(mix))
for k in mix[:40]: print("-", k[0] + k[1])
ex = [o for o in out if o[4] in ("unknown",)][:10]
print("\nнеразобранные источники (до 10):"); [print("-", o[0], "|", o[3]) for o in ex]
