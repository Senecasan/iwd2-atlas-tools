# -*- coding: utf-8 -*-
"""Разбор IEex_WEIDU.LUA: таблицы ex_on_join_*/ex_on_leave_*/ex_timed_banter_list -> таблицы в atlas_links.db.
Меняет ТОЛЬКО свои таблицы link_ex_party и link_ex_banter. Перед записью делает копию БД (.bak_before_ex), если её нет.
Использование: py us_ex_links.py "<IEex_WEIDU.LUA>" "<atlas_links.db>"
"""
import re, shutil, sqlite3, sys, os, io

if len(sys.argv) < 3:
    sys.exit(__doc__)
lua_path, db_path = sys.argv[1], sys.argv[2]
text = io.open(lua_path, encoding="utf-8", errors="replace").read()

KIND = {
    "ex_on_join_party_special_script_1_set": "join_special_script_1",
    "ex_on_join_party_team_script_set": "join_team_script",
    "ex_on_join_party_dlg_set": "join_dlg",
    "ex_on_leave_party_team_script_set": "leave_team_script",
    "ex_on_leave_party_dlg_set": "leave_dlg",
}
pair_re = re.compile(r'\[\s*"([^"]+)"\s*\]\s*=\s*"([^"]*)"')

party = []
for line in text.splitlines():
    m = re.match(r'\s*(ex_on_[a-z0-9_]+)\s*=\s*\{(.*)\}\s*$', line)
    if not m or m.group(1) not in KIND:
        continue
    for k, v in pair_re.findall(m.group(2)):
        party.append((m.group(1), k, v, KIND[m.group(1)]))

banter = []
bm = re.search(r'ex_timed_banter_list\s*=\s*\{(.*)\}\s*$', text, re.M)
if bm:
    body = bm.group(1)
    for ent in re.finditer(r'\{\s*\["dlgs"\]\s*=\s*\{([^}]*)\}\s*,\s*\["id"\]\s*=\s*(\d+)\s*,\s*\["globals"\]\s*=\s*\{(.*?)\}\s*\}', body):
        dl = re.findall(r'"([^"]+)"', ent.group(1))
        banter.append((int(ent.group(2)), dl[0] if dl else "", dl[1] if len(dl) > 1 else "", ent.group(3).strip()))

bak = db_path + ".bak_before_ex"
if not os.path.exists(bak):
    shutil.copy2(db_path, bak)
c = sqlite3.connect(db_path)
c.executescript("""
drop table if exists link_ex_party;
drop table if exists link_ex_banter;
create table link_ex_party(tbl text, key text, value text, kind text);
create table link_ex_banter(id integer, dlg1 text, dlg2 text, globals_raw text);
create index i_exp_v on link_ex_party(value);
""")
c.executemany("insert into link_ex_party values(?,?,?,?)", party)
c.executemany("insert into link_ex_banter values(?,?,?,?)", banter)
c.commit()
print("link_ex_party:", len(party), "строк; link_ex_banter:", len(banter), "строк")
for k, n in c.execute("select kind,count(*) from link_ex_party group by kind"):
    print(" ", k, n)
c.close()
