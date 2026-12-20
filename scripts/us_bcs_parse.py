#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_bcs_parse.py - ТОЛЬКО ЧТЕНИЕ игры. Разбор скомпилированных BCS (override + BIF) -> atlas_bcs.db.
Не зависит от экспорта BAF из Near Infinity. Имена функций берёт из TRIGGER.IDS/ACTION.IDS (override, иначе BIF).
Формат BCS: IESDP «BCS / BS file format»; раскладку проверяет разбор образца 60ATALA.BCS (3214 строк, все 208 действий и 311 триггеров сошлись).
Запуск:
  py scripts\\us_bcs_parse.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --out C:\\Games\\IWD2_Atlas_Tools\\atlas_bcs.db
  py scripts\\us_bcs_parse.py --file образец.BCS --ids-dir каталог_с_IDS            (разбор одного файла в текст)
Метки: структура строк [F] (образец + IESDP); привязка параметров к int-слотам p1/p2/p3 [I]; разбиение «область+имя» в действиях [I].
"""
import argparse, os, re, sqlite3, struct, sys, time

TOK = re.compile(r'"[^"]*"|\[[^\]]*\]|-?\d+|[A-Z]{2}')
SCHEMA = "2"


# ---------- IDS ----------
def parse_sig(txt):
    """'Global(S:Name*,S:Area*,I:Value*)' -> ('Global', [('S','Name',''),...])"""
    m = re.match(r'^\s*([A-Za-z_0-9]+)\s*\((.*)\)\s*$', txt)
    if not m: return txt.strip(), []
    ps = []
    for p in [x.strip() for x in m.group(2).split(',') if x.strip()]:
        t, _, rest = p.partition(':')
        t = t.strip().upper()
        if t == '0': t = 'O'              # опечатка «0:Object» в IDS
        name, _, ref = rest.partition('*')
        ps.append((t[:1], name.strip(), ref.strip()))
    return m.group(1), ps


def load_ids_text(txt, sig=False):
    """-> {id: [(name, params)]}  для TRIGGER/ACTION (sig=True) или {id: name} для прочих."""
    out = {}
    for i, ln in enumerate(txt.splitlines()):
        ln = ln.strip()
        m = re.match(r'^(0[xX][0-9A-Fa-f]+|-?\d+)\s+(.+)$', ln)
        if not m:
            continue                       # заголовок (число строк, «slo188» и т.п.)
        v = int(m.group(1), 0)
        if sig:
            out.setdefault(v, []).append(parse_sig(m.group(2)))
        else:
            out.setdefault(v, []).append(m.group(2).split()[0])
    return out


def pick(cands, s1, s2):
    """Дубли ID (HaveSpell/HaveSpellRES, SpellNoDec/SpellNoDecRES): по наличию строк."""
    if not cands: return None
    if len(cands) == 1: return cands[0]
    has = bool(s1 or s2)
    ns = lambda c: sum(1 for p in c[1] if p[0] == 'S')
    return max(cands, key=ns) if has and max(map(ns, cands)) > 0 else min(cands, key=ns)


# ---------- BCS ----------
class Err(Exception):
    pass


def parse_bcs(data):
    """-> список блоков: {'conds':[...], 'resps':[(weight,[actions])]}; бросает Err."""
    txt = data.decode('latin-1')
    tk = TOK.findall(txt)
    pos = [0]

    def nxt():
        if pos[0] >= len(tk): raise Err('конец данных')
        t = tk[pos[0]]; pos[0] += 1; return t

    def peek():
        return tk[pos[0]] if pos[0] < len(tk) else None

    def exp(w):
        t = nxt()
        if t != w: raise Err('ожидалось %s, встретилось %s (токен %d)' % (w, t, pos[0]))

    def num():
        t = nxt()
        if not re.match(r'^-?\d+$', t): raise Err('ожидалось число, встретилось %s (токен %d)' % (t, pos[0]))
        return int(t)

    def st():
        t = nxt()
        if not t.startswith('"'): raise Err('ожидалась строка, встретилось %s (токен %d)' % (t, pos[0]))
        return t[1:-1]

    def obj():
        exp('OB')
        f = [num() for _ in range(13)]
        r = nxt()
        if not r.startswith('['): raise Err('ожидался прямоугольник, встретилось %s' % r)
        nm = st(); t1 = num(); t2 = num()
        exp('OB')
        return {'f': f[:8], 'ids': f[8:], 'rect': r, 'name': nm, 'tail': (t1, t2)}

    exp('SC'); blocks = []
    while peek() == 'CR':
        exp('CR'); exp('CO'); conds = []
        while peek() == 'TR':
            exp('TR'); tid = num(); p1 = num(); fl = num(); p2 = num(); p3 = num(); s1 = st(); s2 = st(); o = obj(); exp('TR')
            conds.append({'id': tid, 'p1': p1, 'flags': fl, 'p2': p2, 'p3': p3, 's1': s1, 's2': s2, 'obj': o})
        exp('CO'); exp('RS'); resps = []
        while peek() == 'RE':
            exp('RE'); w = num(); acts = []
            while peek() == 'AC':
                exp('AC'); aid = num(); os_ = [obj(), obj(), obj()]
                p1 = num(); x = num(); y = num(); p2 = num(); p3 = num(); s1 = st(); s2 = st(); exp('AC')
                acts.append({'id': aid, 'objs': os_, 'p1': p1, 'x': x, 'y': y, 'p2': p2, 'p3': p3, 's1': s1, 's2': s2})
            exp('RE'); resps.append((w, acts))
        exp('RS'); exp('CR'); blocks.append({'conds': conds, 'resps': resps})
    exp('SC')
    if pos[0] != len(tk): raise Err('лишние токены после SC: %d' % (len(tk) - pos[0]))
    return blocks


# ---------- семантика параметров ----------
VAR_FN_ACT = re.compile(r'^(SetGlobal|IncrementGlobal|IncrementGlobalOnce|BitGlobal|GlobalBitGlobal|SetGlobalRandom|GivePartyGoldGlobal|AddexperiencePartyGlobal)$', re.I)
KIND_BY_PARAM = {'DIALOGFILE': 'dialog', 'STORE': 'store', 'SCRIPTFILE': 'script', 'SCRIPT': 'script', 'CUTSCENE': 'script',
                 'NEWOBJECT': 'cre', 'TEXTLIST': '2da', 'INATEABILITY': 'spl'}


def split_area(fn_is_action, params, s1, s2):
    """(name, area) для функций с S:Name/S:Area. Две формы в файлах [F, сверка с BAF-экспортом]:
    раздельно (s1=имя, s2=область) и склеено (s1=область(6)+имя, s2 пусто; IESDP: область всегда 6 символов)."""
    if s2 == '' and len(s1) > 6:
        return s1[6:].lstrip(':'), s1[:6]       # «MYAREA:ИМЯ» -> ИМЯ (сверка с BAF: 30 скриптов давали ':ИМЯ') [I]
    return s1.lstrip(':'), s2


def refs_for(side, fn, params, p, objtxt):
    """Нормализованные ссылки: [(kind, val, extra)]."""
    out = []
    names = [x[1].upper() for x in params]
    sidx = [i for i, x in enumerate(params) if x[0] == 'S']
    ints = [x for x in params if x[0] == 'I']
    strs = [p['s1'], p['s2']]
    if ('NAME' in names and 'AREA' in names) or any(n.startswith('STRING') for n in names):
        if 'NAME' in names:
            nm, ar = split_area(side == 'A', params, p['s1'], p['s2'])
            if nm:
                if re.search(r'Timer', fn): kind = 'timer'
                elif side == 'A': kind = 'var_write'
                else: kind = 'var_read'
                out.append((kind, nm, ar))
        else:                              # BitGlobal / GlobalBitGlobal: String1/String2
            if p['s1']:
                nm, ar = split_area(side == 'A', params, p['s1'], '')
                out.append(('var_write' if side == 'A' else 'var_read', nm, ar))
            if p['s2'] and len(sidx) >= 3:
                out.append(('var_read', p['s2'][6:] if len(p['s2']) > 6 else p['s2'], p['s2'][:6]))
    else:
        for k, i in enumerate(sidx):
            v = strs[k] if k < 2 else ''
            if not v: continue
            pn = params[i][1].upper(); f = fn
            if re.search(r'Item|Acquired|Unusable|Contains|CreateItem|HasItem', f, re.I) and pn in ('ITEM', 'RESREF', 'OBJECT', 'RES'):
                kind = 'item'
            elif (f.upper().endswith('RES') and pn in ('RES', 'SPELL')) or pn == 'SPELLS':
                kind = 'spl'
            elif f in ('CreateCreature',) and pn == 'NEWOBJECT':
                kind = 'cre'
            elif f in ('LeaveArea', 'LeaveAreaLUA', 'LeaveAreaLUAPanic', 'MoveGlobal', 'RevealAreaOnMap', 'OverrideAreaDifficulty'):
                kind = 'area'
            elif f in ('StartMovie',): kind = 'movie'
            elif f == 'IEex_Lua' or f == 'IEex_LuaTrigger': kind = 'lua'
            elif pn in KIND_BY_PARAM: kind = KIND_BY_PARAM[pn]
            else: kind = 'str:' + params[i][1]
            out.append((kind, v, ''))
    for k, (t, n, ref) in enumerate(ints):
        v = [p['p1'], p['p2'], p['p3']][k] if k < 3 else None
        if v is None: continue
        if ref.upper() == 'SPELL' or n.upper() == 'SPELL':
            if v: out.append(('spell_id', str(v), ''))          # 0 = «нет заклинания», не ссылка
        elif n.upper() in ('STRREF', 'STRREF*'): out.append(('strref', str(v), ''))
    if objtxt['name']:
        out.append(('objname', objtxt['name'], ''))
    return out


def obj_txt(o, objids=None):
    ids = [i for i in o['ids'] if i]
    dec = [objids.get(i, [str(i)])[0] if objids else str(i) for i in ids]
    parts = []
    if o['name']: parts.append('"%s"' % o['name'])
    if dec: parts.append('/'.join(reversed(dec)))          # [F] порядок: список идентификаторов читается справа налево - уточнить по OBJECT.IDS [?]
    fl = [f for f in o['f'] if f]
    if fl: parts.append('F%s' % ','.join(map(str, o['f'])))
    return ' '.join(parts) if parts else ''


def flatten(blocks, ids_t, ids_a, objids, res):
    """-> строки для таблиц."""
    conds, acts, refs = [], [], []
    for bi, b in enumerate(blocks):
        for ci, c in enumerate(b['conds']):
            cand = pick(ids_t.get(c['id']), c['s1'], c['s2'])
            fn, ps = cand if cand else ('?%d' % c['id'], [])
            sig = '%s(%s)' % (fn, ','.join('%s:%s' % (t, n) for t, n, _ in ps))
            ot = obj_txt(c['obj'], objids)
            conds.append((res, bi, ci, c['id'], fn, c['flags'] & 1, c['p1'], c['p2'], c['p3'], c['s1'], c['s2'], ot, c['flags'], '|'.join('%s:%s' % (t, n) for t, n, _ in ps)))
            for k, v, e in refs_for('C', fn, ps, c, c['obj']):
                refs.append((res, bi, 'C', fn, k, v, e))
        for ri, (w, al) in enumerate(b['resps']):
            for ai, a in enumerate(al):
                cand = pick(ids_a.get(a['id']), a['s1'], a['s2'])
                fn, ps = cand if cand else ('?%d' % a['id'], [])
                ots = [obj_txt(o, objids) for o in a['objs']]
                acts.append((res, bi, ri, ai, w, a['id'], fn, a['p1'], a['x'], a['y'], a['p2'], a['p3'], a['s1'], a['s2'], ots[0], ots[1], ots[2], '|'.join('%s:%s' % (t, n) for t, n, _ in ps)))
                for k, v, e in refs_for('A', fn, ps, a, a['objs'][1]):
                    refs.append((res, bi, 'A', fn, k, v, e))
                for o in (a['objs'][0], a['objs'][2]):
                    if o['name']: refs.append((res, bi, 'A', fn, 'objname', o['name'], ''))
    return conds, acts, refs


def trim(*v):
    v = list(v)
    while v and not v[-1]: v.pop()
    return [str(x) for x in v]


def render(res, blocks, ids_t, ids_a, objids=None):
    """Текст в стиле BAF для просмотра. Не является официальной декомпиляцией."""
    L = []
    for b in blocks:
        L.append('IF')
        for c in b['conds']:
            fn, ps = pick(ids_t.get(c['id']), c['s1'], c['s2']) or ('?%d' % c['id'], [])
            args = [obj_txt(c['obj'], objids)] if any(p[0] == 'O' for p in ps) else []
            args += trim(c['p1'], c['p2'], c['p3']) + ['"%s"' % s for s in (c['s1'], c['s2']) if s]
            L.append('  %s%s(%s)' % ('!' if c['flags'] & 1 else '', fn, ', '.join(args)))
        L.append('THEN')
        for w, al in b['resps']:
            L.append('  RESPONSE #%d' % w)
            for a in al:
                fn, ps = pick(ids_a.get(a['id']), a['s1'], a['s2']) or ('?%d' % a['id'], [])
                no = sum(1 for p in ps if p[0] == 'O')
                act = obj_txt(a['objs'][0], objids)
                args = [t for t in (obj_txt(o, objids) for o in a['objs'][1:1 + no]) if t]
                args += trim(a['p1'], a['p2'], a['p3']) + (['[%d.%d]' % (a['x'], a['y'])] if a['x'] or a['y'] else []) + ['"%s"' % s for s in (a['s1'], a['s2']) if s]
                L.append('    %s%s(%s)' % ('[от %s] ' % act if act else '', fn, ', '.join(args)))
        L.append('END')
    return '\n'.join(L)


# ---------- чтение игры ----------
def read_bif(path, idxs):
    out = {}
    with open(path, 'rb') as f:
        h = f.read(20)
        if h[:4] != b'BIFF': return out, 'не BIFF V1 (сжатый?): ' + os.path.basename(path)
        nf, nt, fo = struct.unpack_from('<III', h, 8)
        f.seek(fo); tab = f.read(16 * nf); ent = {}
        for i in range(nf):
            loc, off, size, typ, _ = struct.unpack_from('<IIIHH', tab, 16 * i); ent[loc & 0x3FFF] = (off, size)
        for ix in idxs:
            if ix in ent:
                f.seek(ent[ix][0]); out[ix] = f.read(ent[ix][1])
    return out, ''


def ci_path(base, rel):
    p = os.path.join(base, rel.replace('\\', os.sep).replace('/', os.sep))
    if os.path.isfile(p): return p
    d = os.path.dirname(p)
    if os.path.isdir(d):
        for x in os.listdir(d):
            if x.lower() == os.path.basename(p).lower(): return os.path.join(d, x)
    return None


def game_ids(game, bif_res, name):
    """IDS: override, иначе BIF."""
    p = ci_path(os.path.join(game, 'override'), name + '.IDS')
    if p: return open(p, 'rb').read().decode('latin-1'), 'override'
    for rr, bif, ix in bif_res:
        if rr == name and rr:
            bp = ci_path(game, bif)
            if bp:
                d, e = read_bif(bp, [ix])
                if ix in d: return d[ix].decode('latin-1'), 'BIF'
    return None, ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game'); ap.add_argument('--out'); ap.add_argument('--file'); ap.add_argument('--ids-dir')
    ap.add_argument('--only', help='список resref через запятую (для проверки)')
    a = ap.parse_args()
    if a.file:                               # режим образца
        d = a.ids_dir or os.path.dirname(os.path.abspath(a.file))
        rd = lambda n: open(ci_path(d, n) or sys.exit('нет %s в %s' % (n, d)), 'rb').read().decode('latin-1')
        ids_t = load_ids_text(rd('TRIGGER.IDS'), True); ids_a = load_ids_text(rd('ACTION.IDS'), True)
        objids = load_ids_text(rd('OBJECT.IDS')) if ci_path(d, 'OBJECT.IDS') else None
        bl = parse_bcs(open(a.file, 'rb').read())
        print(render(os.path.basename(a.file), bl, ids_t, ids_a, objids)); return
    if not (a.game and a.out): sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import us_key_index
    kres = us_key_index.parse(os.path.join(a.game, 'chitin.key'))
    bif_res = [(r, b, i) for r, e, b, i in kres if e == 'IDS']
    ids = {}
    for nm in ('TRIGGER', 'ACTION', 'OBJECT'):
        t, lay = game_ids(a.game, bif_res, nm)
        if t is None:
            if nm == 'OBJECT': print('ВНИМАНИЕ: OBJECT.IDS не найден, идентификаторы объектов останутся числами'); ids[nm] = None; continue
            sys.exit('СТОП: нет %s.IDS ни в override, ни в BIF' % nm)
        ids[nm] = load_ids_text(t, nm != 'OBJECT'); print('%s.IDS: %d id, слой %s' % (nm, len(ids[nm]), lay))
    jobs = {}                                # resref -> (layer, src, has_bif)
    bifs = {}
    for r, e, b, i in kres:
        if e == 'BCS': bifs.setdefault(b, []).append((r, i))
    for b, lst in bifs.items():
        for r, i in lst: jobs[r] = ['BIF', (b, i), 1]
    od = os.path.join(a.game, 'override')
    for fn in os.listdir(od):
        if fn.lower().endswith('.bcs'):
            r = os.path.splitext(fn)[0].upper(); had = r in jobs
            jobs[r] = ['override', os.path.join(od, fn), 1 if had else 0]
    if a.only:
        keep = {x.strip().upper() for x in a.only.split(',')}; jobs = {k: v for k, v in jobs.items() if k in keep}
    tmp = a.out + '.new'
    if os.path.exists(tmp): os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""
create table bcs_script(res text primary key, layer text, has_bif int, bif text, size int, n_blocks int, n_cond int, n_act int, err text);
create table bcs_cond(res text, blk int, ord int, tid int, fn text, neg int, p1 int, p2 int, p3 int, s1 text, s2 text, obj text, flags int, sig text);
create table bcs_act(res text, blk int, resp int, ord int, weight int, aid int, fn text, p1 int, x int, y int, p2 int, p3 int, s1 text, s2 text, o0 text, o1 text, o2 text, sig text);
create table bcs_ref(res text, blk int, side text, fn text, kind text, val text, extra text);
create table meta(k text primary key, v text);""")
    bifcache = {}; nerr = 0; t0 = time.time(); unk = {}
    for b, lst in bifs.items():
        p = ci_path(a.game, b)
        if not p: print('нет BIF:', b); continue
        d, e = read_bif(p, [i for r, i in lst if jobs.get(r, [0, 0])[1] == (b, i)])
        if e: print(e)
        bifcache[b] = d
    for r, (lay, src, hb) in sorted(jobs.items()):
        bifn = ''
        if lay == 'BIF':
            bifn, ix = src; data = bifcache.get(bifn, {}).get(ix)
            if data is None: db.execute('insert into bcs_script values(?,?,?,?,?,?,?,?,?)', (r, lay, hb, bifn, 0, 0, 0, 0, 'нет данных в BIF')); nerr += 1; continue
        else:
            data = open(src, 'rb').read()
        try:
            bl = parse_bcs(data)
        except Err as e:
            db.execute('insert into bcs_script values(?,?,?,?,?,?,?,?,?)', (r, lay, hb, bifn, len(data), 0, 0, 0, str(e))); nerr += 1; continue
        c, ac, rf = flatten(bl, ids['TRIGGER'], ids['ACTION'], ids['OBJECT'], r)
        for x in c:
            if x[4].startswith('?'): unk[('T', x[3])] = unk.get(('T', x[3]), 0) + 1
        for x in ac:
            if x[6].startswith('?'): unk[('A', x[5])] = unk.get(('A', x[5]), 0) + 1
        db.execute('insert into bcs_script values(?,?,?,?,?,?,?,?,?)', (r, lay, hb, bifn, len(data), len(bl), len(c), len(ac), ''))
        db.executemany('insert into bcs_cond values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)', c)
        db.executemany('insert into bcs_act values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', ac)
        db.executemany('insert into bcs_ref values(?,?,?,?,?,?,?)', rf)
    known = {r for r, e, b, i in kres if e == 'SPL'} | {os.path.splitext(f)[0].upper() for f in os.listdir(od) if f.lower().endswith('.spl')}
    PFX = {1: 'SPPR', 2: 'SPWI', 3: 'SPIN', 4: 'SPCL'}       # [I] гипотеза: номер N -> префикс по тысячам + N%1000; принимается только если файл существует
    res_n = unr = 0
    for rid, val in db.execute("select rowid, val from bcs_ref where kind='spell_id'").fetchall():
        n = int(val); g = PFX.get(n // 1000, '??') + '%03d' % (n % 1000)
        if g in known:
            db.execute("update bcs_ref set extra=? where rowid=?", ('->%s [I]' % g, rid)); res_n += 1
        else: unr += 1
    db.execute("insert into meta values('spell_id_resolved', ?)", ('%d из %d' % (res_n, res_n + unr),))
    db.executescript('create index i_c on bcs_cond(res); create index i_a on bcs_act(res); create index i_r on bcs_ref(kind,val); create index i_r2 on bcs_ref(res);')
    for k, v in (('schema', SCHEMA), ('game', a.game), ('built', time.strftime('%Y-%m-%d %H:%M:%S')), ('scripts', str(len(jobs))), ('errors', str(nerr))):
        db.execute('insert into meta values(?,?)', (k, v))
    db.commit(); n = db.execute('select count(*), sum(n_cond), sum(n_act) from bcs_script').fetchone()
    nr = db.execute('select layer, count(*) from bcs_script group by layer').fetchall()
    db.close()
    if os.path.exists(a.out):
        import shutil
        bk = r'C:\Games\IWD2_Atlas_Backups'
        if os.path.isdir(bk): shutil.copy2(a.out, os.path.join(bk, 'atlas_bcs.%s.bak' % time.strftime('%Y%m%d_%H%M%S')))
    os.replace(tmp, a.out)
    print('spell_id -> resref по существованию файла [I]: %d из %d' % (res_n, res_n + unr)); print('скриптов %d (триггеров %s, действий %s), по слоям %s, ошибок разбора %d, %.1f c' % (n[0], n[1], n[2], nr, nerr, time.time() - t0))
    if unk:
        print('ID без имени в IDS (тип, id): число вхождений ->', sorted(unk.items())[:20])


if __name__ == '__main__':
    main()
