"""Поиск подстроки по всем текстовым/числовым колонкам всех таблиц atlas.db (только чтение).
py 41_find_text.py ..\\atlas.db Recruit_Inspired [MAX_PER_TABLE=40]
"""
import sqlite3, sys

def main():
    db, pat = sys.argv[1], sys.argv[2]
    lim = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    con = sqlite3.connect("file:%s?mode=ro" % db, uri=True)
    tabs = [r[0] for r in con.execute("select name from sqlite_master where type in ('table','view')")]
    for t in tabs:
        cols = [r[1] for r in con.execute('pragma table_info("%s")' % t)]
        if not cols:
            continue
        where = " or ".join('cast("%s" as text) like ?' % c for c in cols)
        try:
            rows = con.execute('select * from "%s" where %s limit %d' % (t, where, lim),
                               ["%" + pat + "%"] * len(cols)).fetchall()
        except sqlite3.Error as e:
            print("!! %s: %s" % (t, e)); continue
        if rows:
            print("== %s (%d, cols: %s)" % (t, len(rows), cols))
            for r in rows:
                print("  ", tuple(str(x)[:160] if x is not None else None for x in r))

if __name__ == "__main__":
    main()
