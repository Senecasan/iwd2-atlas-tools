# -*- coding: utf-8 -*-
"""Текстовые упоминания имён ресурсов -> таблица link_text_ref в atlas_links.db (остальные таблицы не трогает).
Один проход по spec_export: каждое слово 3-8 знаков, совпавшее с resref скрипта/диалога/CRE из модели, считается
упоминанием (кроме файла с тем же именем). Перед записью копия БД: .bak_before_text (если нет).
Использование: py us_text_refs.py "<atlas_links.db>" "<spec_export>" [префикс=US] > report.txt"""
import os, re, shutil, sqlite3, sys
from collections import defaultdict

if len(sys.argv) < 3:
    sys.exit(__doc__)
db, root = sys.argv[1], sys.argv[2]
prefix = (sys.argv[3] if len(sys.argv) > 3 else "US").upper()
if not os.path.exists(db + ".bak_before_text"):
    shutil.copy2(db, db + ".bak_before_text")
c = sqlite3.connect(db)
U = lambda s: (s or "").strip().strip('"').upper()

def col(sql):
    try:
        return [U(r[0]) for r in c.execute(sql) if r[0]]
    except Exception:
        return []

scripts = set(col("select resref from link_script"))
dlgs = set()
for t in ("link_dlg_goto", "link_dlg_var", "link_dlg_effect", "link_dlg_place", "link_dlg_journal"):
    dlgs |= set(col("select dlg from %s" % t))
cres = set(col("select resref from link_cre"))
kind = {}
for n in cres: kind[n] = "cre"
for n in dlgs: kind[n] = "dlg"
for n in scripts: kind[n] = "script"
names = set(kind)

tok = re.compile(r"[A-Za-z0-9_#]{3,8}")
cnt = defaultdict(int)
nf = 0
for dp, dn, fn in os.walk(root):
    for f in fn:
        p = os.path.join(dp, f)
        try:
            if os.path.getsize(p) > 200 * 1024 * 1024:
                continue
            data = open(p, "rb").read().decode("latin-1")
        except Exception:
            continue
        nf += 1
        stem = os.path.splitext(f)[0].upper()
        for w in tok.findall(data):
            w = w.upper()
            if w in names and w != stem:
                cnt[(w, f)] += 1

c.executescript("drop table if exists link_text_ref; create table link_text_ref(name text, kind text, file text, n integer); create index if not exists i_ltr on link_text_ref(name);")
c.executemany("insert into link_text_ref values(?,?,?,?)", [(w, kind[w], f, n) for (w, f), n in cnt.items()])
c.commit()
print("файлов просмотрено: %d; строк link_text_ref: %d" % (nf, len(cnt)))

# есть ли ссылки в обычных таблицах модели
refs = set()
for sql in ("select scr_override from link_cre", "select scr_special3 from link_cre", "select scr_special2 from link_cre",
            "select scr_combat from link_cre", "select scr_movement from link_cre", "select scr_team from link_cre",
            "select scr_special1 from link_cre", "select scr_override from link_are_actor", "select scr_special3 from link_are_actor",
            "select scr_special2 from link_are_actor", "select scr_combat from link_are_actor", "select scr_movement from link_are_actor",
            "select scr_team from link_are_actor", "select scr_special1 from link_are_actor", "select script from link_script_area",
            "select arg1 from link_script_ref", "select arg1 from link_script_effect", "select arg2 from link_script_effect",
            "select arg3 from link_script_effect", "select arg1 from link_dlg_effect", "select arg2 from link_dlg_effect",
            "select arg3 from link_dlg_effect", "select value from link_ex_party"):
    refs |= set(col(sql))
text_refs = defaultdict(list)
for w, f in cnt:
    text_refs[w].append(f)

sel = sorted(s for s in scripts if s.startswith(prefix))
no_model = [s for s in sel if s not in refs]
rescued = [s for s in no_model if s in text_refs]
dead = [s for s in no_model if s not in text_refs]
print("\nСкриптов с префиксом %s: %d; без ссылок в таблицах модели: %d" % (prefix, len(sel), len(no_model)))
print("из них найдены в тексте экспорта: %d" % len(rescued))
for s in rescued:
    print("  %-9s %s" % (s, ", ".join(sorted(text_refs[s])[:4]) + (" …" if len(text_refs[s]) > 4 else "")))
print("\nНЕ найдены ни в модели, ни в тексте (кандидаты в мёртвые): %d" % len(dead))
print("  " + ", ".join(dead))
print("\nОговорка: строки, собираемые динамически, и ссылки из не экспортированных ресурсов (BIF) не видны.")
