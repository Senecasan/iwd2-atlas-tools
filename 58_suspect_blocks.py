#!/usr/bin/env python3
# 58_suspect_blocks.py: для подозрительных *_DEAD показывает, ЧТО делает читающий блок (BAF: весь IF..END; D: строки с контекстом).
#   py 58_suspect_blocks.py --export "C:\Games\IWD2_Atlas_Raw" > blocks.txt
import argparse, os, re
ap = argparse.ArgumentParser(); ap.add_argument("--export", required=True); ap.add_argument("--vars", default="")
a = ap.parse_args()
VARS = ("HANNU_DEAD,50NYM_DEAD,53MALAVO_DEAD,53VIIZRA_DEAD,53KADRES_DEAD,53VALAS_DEAD,53ELDERB_DEAD,60GERBASH_DEAD,"
        "10SWIFTH_DEAD,53CARYNA_DEAD,MAGDR_DEAD,CHUMBRA_DEAD,BRASTON_KNOWS_ENNELIA_DEAD,ORC_CHIEF_DEAD,SHAENGARNE_VILLAGERS_DEAD,BASHSHAR_SORCERER_DEAD")
vars_ = [v.strip().upper() for v in (a.vars or VARS).split(",") if v.strip()]
files = {}
for root, _, fs in os.walk(a.export):
    for f in fs:
        st, ext = os.path.splitext(f)
        if ext.lower() in (".baf", ".d"):
            k = (st.upper(), ext.lower())
            p = os.path.join(root, f)
            if k not in files or "2_logic" in p:
                files[k] = p
def rd(p):
    for enc in ("utf-8", "cp1251"):
        try: return open(p, encoding=enc).read()
        except Exception: pass
    return open(p, encoding="utf-8", errors="replace").read()
texts = {k: rd(p) for k, p in files.items()}
for v in vars_:
    print("=" * 70); print(v)
    pat = re.compile(r'"%s"' % re.escape(v), re.I)
    n = 0
    for (st, ext), t in sorted(texts.items()):
        if not pat.search(t):
            continue
        n += 1
        print("\n--- %s%s ---" % (st, ext))
        if ext == ".baf":
            for blk in re.findall(r"IF\b.*?\nEND\b", t, flags=re.S):
                if pat.search(blk):
                    print(re.sub(r"\n\s*\n", "\n", blk)[:900])
        else:
            L = t.splitlines()
            for i, ln in enumerate(L):
                if pat.search(ln):
                    print("\n".join(L[max(0, i - 3):i + 4])[:700]); print("..")
    if not n:
        print("(не найдено)")
