# 39_pattern_scan.py - read-only scan of atlas.db for known dialog defect patterns.
# usage: py 39_pattern_scan.py ..\atlas.db [PREFIX ...]   (PREFIX = dialog resref prefix, e.g. 10 11 12 20 21)
import sqlite3, sys, re

TEXT_HINT = ("action", "trigger", "text", "do", "script")
PATTERNS = {
    "P1 StartCutScene without StartCutSceneMode":
        lambda s: re.search(r"StartCutScene\(", s, re.I) and not re.search(r"StartCutSceneMode\(", s, re.I),
    "P2 GiveItem( (not GiveItemCreate)":
        lambda s: re.search(r"\bGiveItem\(", s, re.I) is not None,
    "P3 RESREF/variable with trailing space inside quotes":
        lambda s: any(t.strip() and t != t.strip() for t in re.findall(r'"([^"]*)"', s)),
    "P4 AddXPVar without SetGlobal in same action":
        lambda s: re.search(r"AddXPVar\(", s, re.I) and not re.search(r"SetGlobal\(", s, re.I),
}

def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    db = sqlite3.connect("file:%s?mode=ro" % sys.argv[1], uri=True)
    prefixes = [p.upper() for p in sys.argv[2:]]
    tabs = [r[0] for r in db.execute("select name from sqlite_master where type='table'")]
    ttabs = [t for t in tabs if "trans" in t.lower()]
    print("tables with 'trans':", ttabs)
    for t in ttabs:
        cols = [r[1] for r in db.execute("pragma table_info(%s)" % t)]
        print("table", t, "columns:", cols)
        txt = [c for c in cols if any(h in c.lower() for h in TEXT_HINT)]
        key = [c for c in cols if any(h in c.lower() for h in ("dlg", "dialog", "resref", "file"))][:1]
        idc = [c for c in cols if c.lower() in ("state", "state_id", "state_idx", "idx", "trans", "trans_idx", "id")][:2]
        if not txt:
            print("  no text columns found"); continue
        rows = db.execute("select %s from %s" % (",".join(key + idc + txt), t)).fetchall()
        nk, ni = len(key), len(idc)
        for name, fn in PATTERNS.items():
            hits = []
            for r in rows:
                dlg = str(r[0]) if nk else "?"
                if prefixes and not any(dlg.upper().startswith(p) for p in prefixes):
                    continue
                for c, v in zip(txt, r[nk + ni:]):
                    if v and fn(str(v)):
                        hits.append((dlg, [x for x in r[nk:nk + ni]], c, str(v).replace("\n", " ")[:160]))
                        break
            print("\n== %s: %d hit(s)" % (name, len(hits)))
            for h in hits[:200]:
                print("  ", h)

if __name__ == "__main__":
    main()
