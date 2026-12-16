import sqlite3, sys

def main():
    if len(sys.argv) < 4:
        print("Использование: py 45_cond_full.py ..\\atlas.db 11VALIN 2 17 [...]")
        sys.exit(1)
    db, dlg, states = sys.argv[1], sys.argv[2], sys.argv[3:]
    con = sqlite3.connect(db)
    for st in states:
        print("=" * 70)
        print(f"{dlg} s{st}")
        rows = con.execute(
            "SELECT idx, cond, action, text, target_state FROM dlg_transitions "
            "WHERE dlg=? AND CAST(state AS TEXT)=? ORDER BY idx", (dlg, st)).fetchall()
        if not rows:
            print("  (переходов нет)")
        for idx, cond, action, text, tgt in rows:
            c = (cond or "").replace("\n", " | ")
            a = (action or "").replace("\n", " | ")
            t = (text or "").replace("\n", " ")[:90]
            print(f"  .{idx} -> s{tgt}")
            print(f"     cond  : {c}")
            print(f"     action: {a}")
            print(f"     text  : {t}")

if __name__ == "__main__":
    main()
