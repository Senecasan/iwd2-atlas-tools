#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_dlg_parse.py - ТОЛЬКО ЧТЕНИЕ игры. Разбор DLG V1 (override + BIF) -> atlas_dlg.db: состояния, переходы, триггеры/действия (текст), ссылки.
Не зависит от экспорта NI и от legacy atlas.db. Раскладка: IESDP «DLG file format» (заголовок 0x34, состояние 0x10, переход 0x20, записи таблиц строк 8 байт) [F].
Триггеры и действия в DLG хранятся текстом (синтаксис BAF); имена функций сверяются с TRIGGER.IDS/ACTION.IDS, параметры - по сигнатурам [I].
Запуск:
  py repo\\scripts\\us_dlg_parse.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --out C:\\Games\\IWD2_Atlas_Tools\\atlas_dlg.db
  py repo\\scripts\\us_dlg_parse.py --file X.DLG [--game ...]       (один файл -> текст в stdout; IDS из --game либо рядом)
"""
import argparse, os, re, sqlite3, struct, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import us_bcs_parse as B

SCHEMA = "1"
CALL = re.compile(r'(!?)\s*([A-Za-z_][A-Za-z_0-9]*)\s*\(')


class DErr(Exception):
    pass


def split_args(s):
    out, cur, d, q = [], '', 0, False
    for ch in s:
        if ch == '"': q = not q
        elif not q:
            if ch == '(': d += 1
            elif ch == ')': d -= 1
            elif ch == ',' and d == 0: out.append(cur.strip()); cur = ''; continue
        cur += ch
    if cur.strip() or out: out.append(cur.strip())
    return out


def calls(text):
    """[(neg, fn, [args])] - вызовы верхнего уровня в тексте триггера/действия."""
    res, i = [], 0
    while True:
        m = CALL.search(text, i)
        if not m: break
        j, d, q = m.end(), 1, False
        while j < len(text) and d:
            ch = text[j]
            if ch == '"': q = not q
            elif not q:
                if ch == '(': d += 1
                elif ch == ')': d -= 1
            j += 1
        res.append((m.group(1) == '!', m.group(2), split_args(text[m.end():j - 1])))
        i = j
    return res


def parse_dlg(data):
    if data[:4] != b'DLG ' or data[4:8] != b'V1.0': raise DErr('не DLG V1.0: %r' % data[:8])
    ns, so, nt, to, sto, nst, tto, ntt, ao, na = struct.unpack_from('<10I', data, 8)
    flags = struct.unpack_from('<I', data, 0x30)[0] if len(data) >= 0x34 else 0

    def strtab(off, n):
        out = []
        for i in range(n):
            o, ln = struct.unpack_from('<II', data, off + 8 * i)
            if o + ln > len(data): raise DErr('строка вне файла: таблица %d, запись %d' % (off, i))
            out.append(data[o:o + ln].decode('latin-1'))
        return out
    st_trg, tr_trg, acts = strtab(sto, nst), strtab(tto, ntt), strtab(ao, na)
    states, trans = [], []
    for i in range(ns):
        sref, ft, ntr, ti = struct.unpack_from('<IIII', data, so + 16 * i)
        states.append((i, sref, ft, ntr, st_trg[ti] if ti != 0xFFFFFFFF and ti < nst else ''))
    for i in range(nt):
        fl, txt, jr, tri, aci = struct.unpack_from('<IIIII', data, to + 32 * i)
        nres = data[to + 32 * i + 20:to + 32 * i + 28].split(b'\0')[0].decode('latin-1').upper()
        nsti = struct.unpack_from('<I', data, to + 32 * i + 28)[0]
        trans.append({'i': i, 'flags': fl, 'text': txt if fl & 1 else -1, 'journal': jr if fl & 16 else -1,
                      'trig': tr_trg[tri] if (fl & 2) and tri < ntt else '', 'act': acts[aci] if (fl & 4) and aci < na else '',
                      'end': 1 if fl & 8 else 0, 'next_dlg': '' if fl & 8 else nres, 'next_state': -1 if fl & 8 else nsti})
    return states, trans, flags


def text_refs(side, text, sigs):
    """-> [(fn, kind, val, extra)] для текста триггера/действий."""
    out = []
    for neg, fn, args in calls(text):
        cand = sigs.get(fn.lower())
        if not cand: out.append((fn, 'unknown_fn', fn, '')); continue
        ps = cand[1]
        p = {'s1': '', 's2': '', 'p1': 0, 'p2': 0, 'p3': 0}
        si = ii = 0; objname = ''
        for k, par in enumerate(ps):
            if k >= len(args): break
            v = args[k]
            if par[0] == 'S':
                v = v.strip('"')
                if si < 2: p['s%d' % (si + 1)] = v
                si += 1
            elif par[0] == 'I':
                try: val = int(v, 0)
                except ValueError: val = 0
                if ii < 3: p['p%d' % (ii + 1)] = val
                ii += 1
            elif par[0] == 'O' and v.startswith('"') and not objname:
                objname = v.strip('"')
        for kd, val, ex in B.refs_for(side, cand[0], ps, p, {'name': objname}):
            out.append((cand[0], kd, val, ex))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game'); ap.add_argument('--out'); ap.add_argument('--file'); ap.add_argument('--only')
    a = ap.parse_args()
    sys.path.insert(0, H)
    import us_key_index
    kres = us_key_index.parse(os.path.join(a.game, 'chitin.key')) if a.game else []
    ids_res = [(r, b, i) for r, e, b, i in kres if e == 'IDS']
    sigs = {}
    for nm in ('TRIGGER', 'ACTION'):
        t, lay = B.game_ids(a.game, ids_res, nm) if a.game else (None, '')
        if t is None: sys.exit('СТОП: нет %s.IDS (нужен --game)' % nm)
        for v, lst in B.load_ids_text(t, True).items():
            for n, ps in lst: sigs.setdefault(n.lower(), (n, ps))
    if a.file:
        st, tr, fl = parse_dlg(open(a.file, 'rb').read())
        print('# %s: состояний %d, переходов %d, interrupt-флаги %d' % (os.path.basename(a.file), len(st), len(tr), fl))
        for i, sref, ft, ntr, trig in st:
            print('S%d strref=%d trig=%r переходы %d..%d' % (i, sref, trig, ft, ft + ntr - 1))
            for t in tr[ft:ft + ntr]:
                print('   T%d fl=0x%X text=%d journal=%d trig=%r act=%r -> %s' % (t['i'], t['flags'], t['text'], t['journal'], t['trig'], t['act'], 'END' if t['end'] else '%s:%d' % (t['next_dlg'], t['next_state'])))
        return
    if not (a.game and a.out): sys.exit(__doc__)
    jobs = {}; bifs = {}
    for r, e, b, i in kres:
        if e == 'DLG': bifs.setdefault(b, []).append((r, i)); jobs[r] = ['BIF', (b, i), 1]
    od = os.path.join(a.game, 'override')
    for fn in os.listdir(od):
        if fn.lower().endswith('.dlg'):
            r = os.path.splitext(fn)[0].upper(); jobs[r] = ['override', os.path.join(od, fn), 1 if r in jobs else 0]
    if a.only:
        keep = {x.strip().upper() for x in a.only.split(',')}; jobs = {k: v for k, v in jobs.items() if k in keep}
    tmp = a.out + '.new'
    if os.path.exists(tmp): os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""
create table dlg_file(res text primary key, layer text, has_bif int, size int, n_states int, n_trans int, interrupt int, err text);
create table dlg_state(res text, st int, strref int, first_tr int, n_tr int, trig text);
create table dlg_trans(res text, st int, tr int, flags int, text int, journal int, trig text, act text, is_end int, next_dlg text, next_state int);
create table dlg_ref(res text, st int, tr int, side text, fn text, kind text, val text, extra text);
create table meta(k text primary key, v text);""")
    cache = {}
    for b, lst in bifs.items():
        p = B.ci_path(a.game, b)
        if not p: print('нет BIF:', b); continue
        want = [i for r, i in lst if jobs.get(r, [0, 0])[1] == (b, i)]
        d, e = B.read_bif(p, want)
        if e: print(e)
        cache[b] = d
    nerr = 0; t0 = time.time(); unk = {}
    for r, (lay, src, hb) in sorted(jobs.items()):
        if lay == 'BIF':
            data = cache.get(src[0], {}).get(src[1])
            if data is None: db.execute('insert into dlg_file values(?,?,?,?,?,?,?,?)', (r, lay, hb, 0, 0, 0, 0, 'нет данных в BIF')); nerr += 1; continue
        else:
            data = open(src, 'rb').read()
        try:
            st, tr, fl = parse_dlg(data)
        except (DErr, struct.error) as e:
            db.execute('insert into dlg_file values(?,?,?,?,?,?,?,?)', (r, lay, hb, len(data), 0, 0, 0, str(e))); nerr += 1; continue
        db.execute('insert into dlg_file values(?,?,?,?,?,?,?,?)', (r, lay, hb, len(data), len(st), len(tr), fl, ''))
        db.executemany('insert into dlg_state values(?,?,?,?,?,?)', [(r,) + s for s in st])
        owner = {}
        for i, sref, ft, ntr, trig in st:
            for k in range(ft, ft + ntr): owner[k] = i
            for fn, kd, v, ex in text_refs('C', trig, sigs):
                db.execute('insert into dlg_ref values(?,?,?,?,?,?,?,?)', (r, i, -1, 'C', fn, kd, v, ex))
                if kd == 'unknown_fn': unk[v] = unk.get(v, 0) + 1
        for t in tr:
            s_ = owner.get(t['i'], -1)
            db.execute('insert into dlg_trans values(?,?,?,?,?,?,?,?,?,?,?)', (r, s_, t['i'], t['flags'], t['text'], t['journal'], t['trig'], t['act'], t['end'], t['next_dlg'], t['next_state']))
            for side, txt in (('C', t['trig']), ('A', t['act'])):
                for fn, kd, v, ex in text_refs(side, txt, sigs):
                    db.execute('insert into dlg_ref values(?,?,?,?,?,?,?,?)', (r, s_, t['i'], side, fn, kd, v, ex))
                    if kd == 'unknown_fn': unk[v] = unk.get(v, 0) + 1
            if t['next_dlg']:
                db.execute('insert into dlg_ref values(?,?,?,?,?,?,?,?)', (r, s_, t['i'], 'A', 'next', 'dialog_next', t['next_dlg'], str(t['next_state'])))
    db.executescript('create index i1 on dlg_ref(kind,val); create index i2 on dlg_ref(res); create index i3 on dlg_trans(res); create index i4 on dlg_state(res);')
    for k, v in (('schema', SCHEMA), ('game', a.game), ('built', time.strftime('%Y-%m-%d %H:%M:%S')), ('files', str(len(jobs))), ('errors', str(nerr))): db.execute('insert into meta values(?,?)', (k, v))
    db.commit()
    n = db.execute('select count(*), sum(n_states), sum(n_trans) from dlg_file').fetchone(); lay = db.execute('select layer, count(*) from dlg_file group by layer').fetchall(); db.close()
    if os.path.exists(a.out):
        import shutil
        bk = r'C:\Games\IWD2_Atlas_Backups'
        if os.path.isdir(bk): shutil.copy2(a.out, os.path.join(bk, 'atlas_dlg.%s.bak' % time.strftime('%Y%m%d_%H%M%S')))
    os.replace(tmp, a.out)
    print('диалогов %d (состояний %s, переходов %s), по слоям %s, ошибок %d, %.1f c' % (n[0], n[1], n[2], lay, nerr, time.time() - t0))
    if unk: print('функции текста без имени в IDS (имя: число):', sorted(unk.items(), key=lambda x: -x[1])[:25])


if __name__ == '__main__':
    main()
