# usage: py 30_probe_schema.py [atlas.db]   -> печатает таблицы, колонки, число строк (дёшево по токенам)
import sqlite3, sys
db = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
c = sqlite3.connect(db)
for (n,) in c.execute("select name from sqlite_master where type in ('table','view') order by name"):
    cols = [r[1] for r in c.execute(f'pragma table_info("{n}")')]
    cnt = c.execute(f'select count(*) from "{n}"').fetchone()[0]
    print(f"{n} [{cnt}]: {', '.join(cols)}")
