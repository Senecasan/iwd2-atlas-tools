# -*- coding: utf-8 -*-
"""ТОЛЬКО ЧТЕНИЕ. Сверка link_ex_party/link_ex_banter с остальной моделью.
Использование: py us_ex_check.py "<atlas_links.db>" > out.txt
Разделы: 1) значения таблиц IEex: есть ли такой скрипт/диалог в модели; 2) ключи USxxxx: есть ли CRE;
3) US*-скрипты, на которые нет ссылок (без и с учётом таблиц IEex)."""
import sqlite3, sys
if len(sys.argv) < 2:
    sys.exit(__doc__)
db = sys.argv[1]
c = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
U = lambda s: (s or "").strip().strip('"').upper()

def col(sql):
    try:
        return [U(r[0]) for r in c.execute(sql) if r[0]]
    except Exception as e:
        print("  [!] запрос не выполнен:", sql, "->", e)
        return []

scripts = set(col("select resref from link_script"))
dlgs = set()
for t in ("link_dlg_goto", "link_dlg_var", "link_dlg_effect", "link_dlg_place", "link_dlg_journal"):
    dlgs |= set(col("select dlg from %s" % t))
cres = set(col("select resref from link_cre"))
cre_dlg = set(col("select dialog from link_cre"))

print("== 1. Значения link_ex_party в модели ==")
rows = c.execute("select tbl,key,value,kind from link_ex_party order by kind,key").fetchall()
for tbl, key, val, kind in rows:
    v = U(val)
    if kind.endswith("dlg"):
        where = "DLG есть в модели" if v in dlgs else "DLG НЕТ в link_dlg_* (может быть в BIF/не экспортирован)"
    else:
        where = "BCS есть в link_script" if v in scripts else "BCS НЕТ в link_script"
    print("  %-22s %-9s -> %-9s %s" % (kind, key, val, where))

print("\n== 2. Ключи USxxxx: CRE ==")
for key in sorted({U(r[1]) for r in rows if U(r[1]).startswith("US")}):
    print("  %-8s CRE с таким resref: %s; CRE с dialog=%s: %s" % (key, "да" if key in cres else "нет", key, "да" if key in cre_dlg else "нет"))

print("\n== 3. US*-скрипты без ссылок ==")
refs = set()
for sql in ("select scr_override from link_cre", "select scr_special3 from link_cre", "select scr_special2 from link_cre",
            "select scr_combat from link_cre", "select scr_movement from link_cre", "select scr_team from link_cre",
            "select scr_special1 from link_cre",
            "select scr_override from link_are_actor", "select scr_special3 from link_are_actor", "select scr_special2 from link_are_actor",
            "select scr_combat from link_are_actor", "select scr_movement from link_are_actor", "select scr_team from link_are_actor",
            "select scr_special1 from link_are_actor", "select script from link_script_area",
            "select arg1 from link_script_ref", "select arg1 from link_script_effect", "select arg2 from link_script_effect",
            "select arg3 from link_script_effect", "select arg1 from link_dlg_effect", "select arg2 from link_dlg_effect",
            "select arg3 from link_dlg_effect"):
    refs |= set(col(sql))
ex_vals = {U(r[2]) for r in rows}
us = sorted(s for s in scripts if s.startswith("US"))
only_ex = [s for s in us if s not in refs and s in ex_vals]
none = [s for s in us if s not in refs and s not in ex_vals]
print("  US*-скриптов в link_script: %d; без обычных ссылок: %d" % (len(us), len(only_ex) + len(none)))
print("  объяснены таблицами IEex (%d): %s" % (len(only_ex), ", ".join(only_ex)))
print("  без ссылок вообще (%d): %s" % (len(none), ", ".join(none)))
print("\nПримечание: «нет ссылок» = нет в таблицах модели; динамические имена (строки в LUA, ChangeAIScript из текстовых токенов) не видны.")
