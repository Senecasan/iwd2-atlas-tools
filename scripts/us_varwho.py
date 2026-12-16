# us_varwho.py [db] NAME [NAME ...]   (только чтение)
# Показывает строки link_var_usage для имён переменных: кто читает/пишет по модели.
import sqlite3, sys
args = sys.argv[1:]
db = r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
if args and args[0].lower().endswith(".db"):
    db = args.pop(0)
names = args or ["FATIGUETIMER","HUNGERTIMER","FIRSTWAVE","SECONDWAVE","THIRDWAVE","IM_SPEAKER","SACRIFICETIMER6",
 "SH_FIRSTHALF_FINALBATTLE_OVER","SPELL_LIST_1_INDEX","SPOKETOPLAYERONDAY3","SW_VILLAGERS_FREED","20SABRINA_RESCUED",
 "41EMBRACINGRITUAL","52VEN_LEAVES","AR6051_KILL_ASHRA","AR6051_KILL_INHATRI","AR6051_KILL_RITUAL","AR6001_HIDE_CHULT_PORTAL"]
c = sqlite3.connect(db)
cols = [r[1] for r in c.execute("pragma table_info(link_var_usage)")]
print(cols)
for n in names:
    rows = c.execute("select * from link_var_usage where upper(var)=upper(?)", (n,)).fetchall()
    print("==", n, len(rows))
    for r in rows: print("  ", r)
