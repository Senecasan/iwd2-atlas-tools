# -*- coding: utf-8 -*-
"""Поиск актёров ARE / CRE по подстрокам имён (для проверки читателей флагов смерти).
Запуск: py us_actor_names_check.py <путь к atlas_links.db> [<путь к atlas.db>]
Только чтение. Схему таблиц не предполагает: ищет по всем текстовым колонкам таблиц link_are_actor и link_cre."""
import sqlite3, sys, re
PATTERNS = ["SWIFT", "CARYNA", "GERBAS", "BASHSHAR", "CHUMBR", "ORC_CHIEF", "ORCCHIEF", "SHAENGARNE", "VILLAGERS"]
TABLES = ("link_are_actor", "link_cre")
def scan(path):
    con = sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)
    cur = con.cursor()
    names = [r[0] for r in cur.execute("select name from sqlite_master where type='table'")]
    for t in names:
        if t not in TABLES:
            continue
        cols = [r[1] for r in cur.execute('pragma table_info("%s")' % t)]
        print("\n== %s.%s  колонки: %s" % (path.split("\\")[-1], t, ", ".join(cols)))
        rx = re.compile("|".join(PATTERNS), re.I)
        n = 0
        for row in cur.execute('select * from "%s"' % t):
            if any(isinstance(v, str) and rx.search(v) for v in row):
                print(" | ".join("%s=%s" % (c, v) for c, v in zip(cols, row) if v not in (None, "")))
                n += 1
        print("-- найдено строк: %d" % n)
    con.close()
if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        scan(p)
