# -*- coding: utf-8 -*-
"""19b_import_dlg_to_db.py — импорт dlg_deep_report.json / dlg_deep_meta.json в atlas.db.
Таблицы: dlg_dialogs, dlg_states, dlg_transitions, dlg_vars (пересоздаются целиком).
Запуск: py 19b_import_dlg_to_db.py [DB_PATH] [REPORTS_DIR]"""
import sqlite3, json, os, sys

DB = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
REP = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\reports"

report = json.load(open(os.path.join(REP, 'dlg_deep_report.json'), encoding='utf-8'))
meta = json.load(open(os.path.join(REP, 'dlg_deep_meta.json'), encoding='utf-8'))

c = sqlite3.connect(DB)
cur = c.cursor()
for t in ('dlg_dialogs', 'dlg_states', 'dlg_transitions', 'dlg_vars'):
    cur.execute(f"DROP TABLE IF EXISTS {t}")
cur.execute("CREATE TABLE dlg_dialogs (dlg TEXT PRIMARY KEY, layer TEXT, source TEXT, encoding TEXT, states INTEGER, transitions INTEGER, replies INTEGER, journals INTEGER)")
cur.execute("CREATE TABLE dlg_states (dlg TEXT, state INTEGER, weight INTEGER, trigger TEXT, say_strref INTEGER, text TEXT, from_refs TEXT, PRIMARY KEY (dlg, state))")
cur.execute("""CREATE TABLE dlg_transitions (dlg TEXT, state INTEGER, idx INTEGER, cond TEXT, reply_strref INTEGER, text TEXT, action TEXT,
               journal_kind TEXT, journal_strref INTEGER, journal_text TEXT, target_type TEXT, target_dlg TEXT, target_state INTEGER,
               PRIMARY KEY (dlg, state, idx))""")
cur.execute("CREATE TABLE dlg_vars (dlg TEXT, var TEXT, scope TEXT, access TEXT, fn TEXT, place TEXT)")
cur.execute("CREATE INDEX idx_dlg_vars_var ON dlg_vars(var)")

for d, states in report.items():
    m = meta.get(d, {})
    cur.execute("INSERT INTO dlg_dialogs VALUES (?,?,?,?,?,?,?,?)",
                (d, m.get('layer'), m.get('source'), m.get('encoding'), m.get('states'), m.get('transitions'), m.get('replies'), m.get('journals')))
    for s in states:
        sid = int(s['state'])
        cur.execute("INSERT INTO dlg_states VALUES (?,?,?,?,?,?,?)",
                    (d, sid, s.get('weight'), s.get('trigger'), s.get('npc_strref'), s.get('npc_text'), s.get('from')))
        for i, t in enumerate(s['replies']):
            j = t.get('journal') or {}
            tg = t.get('target') or {}
            cur.execute("INSERT INTO dlg_transitions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (d, sid, i, t['condition'], t.get('reply_strref'), t['player_text'], t['action'],
                         j.get('kind'), j.get('strref'), j.get('text'), tg.get('type'), tg.get('dlg'), tg.get('state')))
    for var, v in m.get('vars', {}).items():
        fn = ",".join(v.get('fn', []))
        for kind in ('reads', 'writes'):
            for place in v[kind]:
                cur.execute("INSERT INTO dlg_vars VALUES (?,?,?,?,?,?)", (d, var, v['scope'], kind[:-1], fn, place))
c.commit()
for t in ('dlg_dialogs', 'dlg_states', 'dlg_transitions', 'dlg_vars'):
    print(t, cur.execute(f"select count(*) from {t}").fetchone()[0])
c.close()
