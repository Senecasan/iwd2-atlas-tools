# -*- coding: utf-8 -*-
"""34_dlg_compact.py — сжатая запись диалогов из atlas.db.
Запуск: py 34_dlg_compact.py 11GARRAD 11DENHAM 11RAGNIB [--text N] [--states 48,49]   (N — длина обрезки; --states — только эти состояния)
Результат: reports\\dlgc_<первый>.md. Повторяющиеся переходы заменены ссылкой '= sN.k'."""
import sqlite3, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
DB = os.path.join(ROOT, 'atlas.db'); REP = os.path.join(ROOT, 'reports')
ws = re.compile(r'\s+')
def flat(s): return ws.sub(' ', (s or '').replace('\n', ' ')).strip()
def cut(s, n): s = flat(s); return s if len(s) <= n else s[:n] + '…'
def main():
    args = sys.argv[1:]; n = 45
    if '--text' in args:
        i = args.index('--text'); n = int(args[i + 1]); del args[i:i + 2]
    only = None
    if '--states' in args:
        i = args.index('--states'); only = set(int(x) for x in args[i + 1].split(',')); del args[i:i + 2]
    if not args: print(__doc__); return
    con = sqlite3.connect(DB); cur = con.cursor(); out = []
    for dlg in args:
        d = cur.execute('select layer,source,states,transitions,journals from dlg_dialogs where dlg=?', (dlg,)).fetchone()
        if not d: out += ['# %s: нет в atlas.db' % dlg, '']; continue
        out += ['# %s  layer=%s src=%s states=%s trans=%s journals=%s' % ((dlg,) + tuple(d)), '']
        seen = {}
        states = cur.execute('select state,weight,trigger,say_strref,text,from_refs from dlg_states where dlg=? order by state', (dlg,)).fetchall()
        for st, wt, trig, sref, text, fr in states:
            if only is not None and st not in only: continue
            head = 's%s' % st
            if wt not in (None, ''): head += ' W%s' % wt
            if flat(trig): head += ' [%s]' % flat(trig)
            head += ' from:%s' % (flat(fr) or '—')
            out.append('%s #%s "%s"' % (head, sref, cut(text, n)))
            for idx, cond, rs, rt, act, jk, js, tt, td, ts in cur.execute(
                'select idx,cond,reply_strref,text,action,journal_kind,journal_strref,target_type,target_dlg,target_state from dlg_transitions where dlg=? and state=? order by idx', (dlg, st)):
                sig = (flat(cond), rs, flat(act), js, tt, td, ts)
                tgt = tt if ts is None else '%s%s' % ((td + ':') if td else '', ts)
                if sig in seen:
                    out.append('  .%s = %s' % (idx, seen[sig])); continue
                seen[sig] = 's%s.%s' % (st, idx)
                parts = ['  .%s' % idx]
                if flat(cond): parts.append('[%s]' % flat(cond))
                parts.append('#%s "%s"' % (rs, cut(rt, n)) if rs is not None else '(auto)')
                if flat(act): parts.append('DO ' + flat(act))
                if js: parts.append('J#%s' % js)
                parts.append('→ %s' % tgt)
                out.append(' '.join(parts))
        out.append('')
    os.makedirs(REP, exist_ok=True)
    path = os.path.join(REP, 'dlgc_%s.md' % args[0])
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(path, os.path.getsize(path), 'bytes')
main()
