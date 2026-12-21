#!/usr/bin/env python3
"""us_lua_index.py: индекс Lua-файлов игры (override\\*.lua) -> atlas_lua.db. Read-only.
  py us_lua_index.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --out C:\\Games\\IWD2_Atlas_Tools\\atlas_lua.db
Таблицы: lua_file(file,size,lines,sha1), lua_func(name,file,line,kind) kind: global|local|field|assign;
         lua_hook(file,line,addr,text) -- строки с адресами 0x00400000..0x00BFFFFF (патчи IEex: кандидаты на подмену функций exe);
         meta. Парсинг построчный (регулярные выражения), не полный Lua-парсер [I]."""
import argparse, hashlib, os, re, sqlite3, sys, time
SCHEMA = "1"
RE_FUNC = [(re.compile(r'^\s*local\s+function\s+([A-Za-z_][\w]*)\s*\('), 'local'),
           (re.compile(r'^\s*function\s+([A-Za-z_][\w\.:]*)\s*\('), 'global'),
           (re.compile(r'^\s*(?:local\s+)?([A-Za-z_][\w\.]*)\s*=\s*function\s*\('), 'assign')]
RE_ADDR = re.compile(r'\b0x([0-9A-Fa-f]{6})\b')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--game'); ap.add_argument('--out')
    a = ap.parse_args()
    if not (a.game and a.out): sys.exit(__doc__)
    od = os.path.join(a.game, 'override')
    tmp = a.out + '.new'
    if os.path.exists(tmp): os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.executescript("""create table lua_file(file text primary key, size int, lines int, sha1 text);
create table lua_func(name text, file text, line int, kind text);
create table lua_hook(file text, line int, addr text, text text);
create index i_lf on lua_func(name); create index i_lh on lua_hook(addr);
create table meta(k text primary key, v text);""")
    nf = nfun = nh = 0; t0 = time.time()
    for fn in sorted(os.listdir(od)):
        if not fn.lower().endswith('.lua'): continue
        b = open(os.path.join(od, fn), 'rb').read()
        txt = b.decode('cp1251', 'replace').split('\n')
        db.execute('insert into lua_file values(?,?,?,?)', (fn, len(b), len(txt), hashlib.sha1(b).hexdigest())); nf += 1
        for i, l in enumerate(txt, 1):
            for rx, kind in RE_FUNC:
                m = rx.match(l)
                if m:
                    db.execute('insert into lua_func values(?,?,?,?)', (m.group(1), fn, i, kind)); nfun += 1; break
            for m in RE_ADDR.finditer(l):
                v = int(m.group(1), 16)
                if 0x400000 <= v <= 0xBFFFFF:
                    db.execute('insert into lua_hook values(?,?,?,?)', (fn, i, m.group(1).upper(), l.strip()[:160])); nh += 1
    db.execute("insert into meta values('schema',?)", (SCHEMA,)); db.commit(); db.close()
    bak = r'C:\Games\IWD2_Atlas_Backups'
    if os.path.exists(a.out) and os.path.isdir(bak):
        import shutil; shutil.copy2(a.out, os.path.join(bak, os.path.basename(a.out) + '.' + time.strftime('%Y%m%d_%H%M%S')))
    os.replace(tmp, a.out)
    print('Lua: файлов %d; функций %d; строк с адресами exe %d; %.1f с' % (nf, nfun, nh, time.time() - t0))


if __name__ == '__main__':
    main()
