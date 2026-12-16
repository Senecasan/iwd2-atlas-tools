#!/usr/bin/env python3
# 67_script_layer.py: игровой слой скриптов (BAF/BCS не имеют шапки `// source`). Правило: ресурс с .bcs в папке override экспорта = override, иначе = bif (вывод).
# Правило проверяется на .d: для диалогов известен слой из шапки, сравниваем с наличием .dlg в override. Обновляет res_game_layer.
#   py 67_script_layer.py --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" > script_layer_report.txt
import argparse, collections, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); a = ap.parse_args()
db = sqlite3.connect(a.links)
sid = db.execute("select max(id) from export_snapshot").fetchone()[0]
ov = collections.defaultdict(set)
for resref, ext in db.execute("select resref,ext from res_registry where snapshot_id=? and layer='override'", (sid,)): ov[ext].add(resref)
print("снимок %d; в папке override экспорта: %s" % (sid, {k: len(v) for k, v in sorted(ov.items(), key=lambda x: -len(x[1]))[:8]}))
# валидация на .d
agree = collections.Counter()
for resref, lay in db.execute("select resref,game_layer from res_game_layer where ext='.d' and game_layer in ('override','bif')"):
    rule = "override" if resref in ov[".dlg"] else "bif"
    agree[(lay, rule)] += 1
print("\nВалидация правила на диалогах (слой из шапки -> слой по правилу): %s" % dict(agree))
tot = sum(agree.values()); ok = agree[("override", "override")] + agree[("bif", "bif")]
print("совпадение: %d из %d (%.1f%%)" % (ok, tot, 100.0 * ok / tot if tot else 0))
bad = [(r, l) for r, l in db.execute("select resref,game_layer from res_game_layer where ext='.d' and game_layer in ('override','bif')") if ("override" if r in ov[".dlg"] else "bif") != l]
print("расхождения (до 15):", bad[:15])
# применение к скриптам
rows = db.execute("select rel_path,resref,ext from res_game_layer where ext in ('.baf','.bcs')").fetchall()
upd = []
for rel, resref, ext in rows:
    lay = "override" if resref in ov[".bcs"] else "bif"
    upd.append((lay, "rule: .bcs в override экспорта" if lay == "override" else "rule: .bcs нет в override (вывод)", rel))
db.executemany("update res_game_layer set game_layer=?, game_source=? where rel_path=?", upd); db.commit()
print("\nскрипты: %s" % dict(collections.Counter(u[0] for u in upd)))
us = [r for (r,) in db.execute("select distinct resref from res_game_layer where ext in ('.baf','.bcs') and game_layer='bif' and (substr(resref,1,2)='US' or instr(resref,'US_')>0)")]
print("скриптов с префиксом US в слое bif (подозрительно, ожидается 0):", us[:15])
