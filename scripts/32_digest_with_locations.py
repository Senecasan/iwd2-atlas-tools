# -*- coding: utf-8 -*-
"""Имена NPC + локации в дайджесте главы.
Запуск: py 32_digest_with_locations.py story_digest_ch2.md ..\reports\cre_names_dialogs_report.json ..\atlas.db
Номер главы берётся из имени входного файла (story_digest_ch<N>.md).
Выход: story_digest_ch<N>_named.md, story_index_ch<N>.md (в текущей папке)."""
import sys, re, os, json, sqlite3
from collections import defaultdict
src, rep, dbp = sys.argv[1:4]
m = re.search(r'ch(\d+)', os.path.basename(src))
ch = m.group(1) if m else '1'
d = json.load(open(rep, encoding='utf-8'))
con = sqlite3.connect(dbp)
cols = [r[1] for r in con.execute("PRAGMA table_info(locations)")]
namecol = next((c for c in cols if c in ('name', 'title', 'area_name', 'label')), None)
locname = {}
if namecol:
    locname = {r[0]: r[1] for r in con.execute(f"SELECT area_code,{namecol} FROM locations")}
cre_loc = defaultdict(set)
for loc, cre in con.execute("SELECT location, cre_ref FROM are_actors"):
    cre_loc[(cre or '').upper()].add(loc)
by = defaultdict(list)
for cre, v in d.items():
    if v.get('dialog'): by[v['dialog'].upper()].append((cre, v['name']))
def locs_for(dlg):
    s = set()
    for cre, _ in by.get(dlg.upper(), []): s |= cre_loc.get(cre.upper(), set())
    return sorted(s)
def fmt(l):
    n = locname.get(l)
    return f'{l} ({n})' if n and n != l else l
txt = open(src, encoding='utf-8').read()
parts = re.split(r'(?m)^(?=## )', txt)
out, idx = [parts[0]], ['# Индекс главы %s (диалог — NPC — области — суть)\n' % ch,
        '| Диалог | NPC | Области | Сост. | Квестовые переменные |', '|---|---|---|---|---|']
noloc = 0
for b in parts[1:]:
    m2 = re.match(r'## (\S+) \((\w+)\) — (\d+) сост\., (\d+) перех\.', b)
    if not m2: out.append(b); continue
    dlg, layer, ns, nt = m2.groups()
    names = by.get(dlg.upper(), [])
    title = ' / '.join(sorted({n for _, n in names})) or '(CRE не найден)'
    ls = locs_for(dlg); noloc += not ls
    cres = ', '.join(c for c, _ in names[:6]) + ('…' if len(names) > 6 else '')
    out.append(b.replace(m2.group(0), f'## {dlg} — {title} ({layer}) — {ns} сост., {nt} перех.\n'
        f'- CRE: {cres or "—"}\n- Области: {"; ".join(fmt(l) for l in ls[:8]) or "— (в ARE не размещён)"}', 1))
    q = re.search(r'- Квестовые переменные: (.*)', b)
    idx.append(f'| {dlg} | {title} | {", ".join(ls[:4]) or "—"} | {ns} | {(q.group(1)[:80] if q else "—")} |')
open(f'story_digest_ch{ch}_named.md', 'w', encoding='utf-8').write(''.join(out))
open(f'story_index_ch{ch}.md', 'w', encoding='utf-8').write('\n'.join(idx) + '\n')
print(f'глава {ch}: диалогов {len(parts)-1}, без области {noloc}, колонка имени локации: {namecol}')
