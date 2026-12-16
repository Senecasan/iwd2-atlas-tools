# -*- coding: utf-8 -*-
"""33_quest_pack.py — компактный пакет по переменным/предметам из atlas.db (+ bcs_full_report.json).
Запуск: py 33_quest_pack.py Garradun_Quest,Garradun_Dead,11GenGLe [имя_пакета]
Результат: reports\\pack_<имя>.md (UTF-8). В консоль печатается только путь и размер."""
import sqlite3, re, os, sys, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DB = os.path.join(ROOT, 'atlas.db')
REP = os.path.join(ROOT, 'reports')
ws = re.compile(r'\s+')
def flat(s): return ws.sub(' ', (s or '').replace('\n', ' ')).strip()
def calls(text, tok):
    """вызовы вида Fn(...tok...) из строки; триггеры/действия разделены переводами строк или склеены."""
    t = (text or '').replace('\n', ' ')
    out = []
    for m in re.finditer(r'([A-Za-z_]+)\(((?:[^()]|\([^()]*\))*)\)', t):
        if tok.lower() in m.group(2).lower():
            args = flat(m.group(2)).replace('"GLOBAL",', '').replace('"GLOBAL"', '')
            out.append('%s(%s)' % (m.group(1), args))
    return out
def extras(action, jr):
    ex = []
    for m in re.finditer(r'(AddXp\w*\([^)]*\))', action or '', re.I): ex.append(flat(m.group(1)))
    if jr: ex.append('J#%s' % jr)
    return ex
def collapse(places, cap=10):
    p = places[:cap]
    return ','.join(p) + ('+%d' % (len(places) - cap) if len(places) > cap else '')
def main():
    if len(sys.argv) < 2: print(__doc__); return
    toks = [x.strip() for x in sys.argv[1].split(',') if x.strip()]
    name = sys.argv[2] if len(sys.argv) > 2 else toks[0]
    con = sqlite3.connect(DB); cur = con.cursor()
    layer = dict(cur.execute('select dlg, layer from dlg_dialogs'))
    out = ['# Пакет: %s' % ', '.join(toks), '', 'Источник: atlas.db (dlg_*), reports\\bcs_full_report.json. [F] если не помечено иначе. Слои: B=BIF, O=override.', '']
    for t in toks:
        out.append('## %s' % t)
        like = '%' + t + '%'
        groups = collections.OrderedDict()
        # переходы
        for dlg, st, idx, cond, action, jr, tt, td, ts in cur.execute(
            "select dlg,state,idx,cond,action,journal_strref,target_type,target_dlg,target_state from dlg_transitions where cond like ? or action like ? order by dlg,state,idx", (like, like)):
            place = 's%s.%s' % (st, idx)
            for kind, text in (('W', action), ('R', cond)):
                cs = calls(text, t)
                if not cs: continue
                key = (dlg, kind, ' ; '.join(cs), ' '.join(extras(action, jr)) if kind == 'W' else '')
                groups.setdefault(key, []).append(place)
        # условия состояний
        for dlg, st, wt, trig in cur.execute("select dlg,state,weight,trigger from dlg_states where trigger like ? order by dlg,state", (like,)):
            cs = calls(trig, t)
            if cs:
                groups.setdefault((dlg, 'R', ' ; '.join(cs), ('state W%s' % wt) if wt not in (None, '') else 'state'), []).append('s%s' % st)
        for kind, title in (('W', 'Пишут / выдают / забирают'), ('R', 'Читают')):
            rows = [(k, v) for k, v in groups.items() if k[1] == kind]
            out.append('**%s** (%d групп):' % (title, len(rows)))
            for (dlg, _, c, ex), pl in rows:
                out.append('- %s[%s] %s: %s%s' % (dlg, (layer.get(dlg) or '?')[:1].upper(), collapse(pl), c, ('  ' + ex) if ex else ''))
        out.append('')
    # BCS
    out.append('## BCS-отчёт (скрипты/создания; не диалоги отмечены ★)')
    rp = os.path.join(REP, 'bcs_full_report.json')
    if os.path.exists(rp):
        data = json.load(open(rp, encoding='utf-8'))
        hits = []
        def walk(o, key):
            if isinstance(o, dict):
                if 'globals_set' in o or 'create_items' in o:
                    gs = ['%s=%s' % (g.get('name'), g.get('value')) for g in o.get('globals_set', []) if any(t.lower() in str(g.get('name')).lower() for t in toks)]
                    ci = [i for i in o.get('create_items', []) if any(t.lower() == i.lower() for t in toks)]
                    ti = [i for i in o.get('take_items', []) if any(t.lower() == i.lower() for t in toks)]
                    if gs or ci or ti:
                        hits.append('%s%s: set %s; create %s; take %s' % ('' if o.get('type') == 'dialogue' else '★', key, sorted(set(gs)), ci, ti))
                for k, v in o.items(): walk(v, k if isinstance(k, str) else key)
            elif isinstance(o, list):
                for v in o: walk(v, key)
        walk(data, '?')
        out += ['- ' + h for h in sorted(set(hits))] or ['- нет попаданий']
    else:
        out.append('- bcs_full_report.json не найден')
    os.makedirs(REP, exist_ok=True)
    path = os.path.join(REP, 'pack_%s.md' % re.sub(r'\W+', '_', name))
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(path, os.path.getsize(path), 'bytes')
main()
