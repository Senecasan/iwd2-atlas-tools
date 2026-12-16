#!/usr/bin/env python3
# 65_scope_blocks.py: для переменных показывает области/писателей/читателей и сами блоки BAF (IF..END) или строки D, где она встречается.
#   py 65_scope_blocks.py --links atlas_links.db --export "C:\Games\IWD2_Atlas_Raw" --var US_MALISON_SYNC --var VILLAGERS_DEAD [--max 6]
import argparse, hashlib, os, re, sqlite3
ap = argparse.ArgumentParser(); ap.add_argument("--links", required=True); ap.add_argument("--export", required=True)
ap.add_argument("--var", action="append", required=True); ap.add_argument("--max", type=int, default=6); ap.add_argument("--full", action="store_true", help="не обрезать блоки BAF"); ap.add_argument("--src", action="append", default=[], help="показывать текст только этих источников (скрипт/диалог), таблица доступа остаётся полной"); ap.add_argument("--summary", action="store_true", help="только таблицы доступа, без текста блоков"); ap.add_argument("--no-dedupe", action="store_true", help="не сворачивать одинаковые блоки"); a = ap.parse_args()
db = sqlite3.connect(a.links)
def src_file(name, exts):
    q = "select layer,rel_path,sha1 from res_current where resref=? and ext in (%s) order by (ext='.baf') desc, (layer='override') desc" % ",".join("'%s'" % e for e in exts)
    r = db.execute(q, (name.upper(),)).fetchone()
    return r
def read(rel):
    with open(os.path.join(a.export, rel), "rb") as f: return f.read().decode("cp1251", "replace")
seen_blocks = {}
for v in a.var:
    v = v.upper(); print("\n" + "=" * 70 + "\n# %s" % v)
    rows = db.execute("select scope,access,src_type,src,fn,n from link_var_scoped where var=? order by access desc,scope,src_type,src", (v,)).fetchall()
    for r in rows: print("- %-7s %-5s %-6s %-10s %s x%d" % r)
    pat = re.compile(re.escape(v).replace("_", "[_ ]?"), re.I)
    for scope, acc, st, src, fn, n in {(r[0], r[1], r[2], r[3], "", 0) for r in rows} if False else []: pass
    seen = set()
    for scope, acc, st, src, fn, n in rows:
        if (st, src) in seen or st not in ("script", "dlg"): continue
        if a.src and src.upper() not in {x.upper() for x in a.src}: continue
        seen.add((st, src))
        f = src_file(src, (".baf", ".bcs") if st == "script" else (".d",))
        if not f: print("\n[%s %s] исходник не найден в res_current" % (st, src)); continue
        layer, rel, sha = f; txt = read(rel)
        print("\n[%s %s] слой %s | %s | sha1 %s" % (st, src, layer, rel, sha[:10]))
        if st == "script":
            blocks = re.findall(r"IF\b.*?\bEND\b", txt, re.S)
            hit = [b for b in blocks if pat.search(b)]
            if a.summary: print("(блоков с переменной: %d; текст не выводится: --summary)" % len(hit)); continue
            shown = 0; dup = 0
            for bi, b in enumerate(hit):
                if shown >= a.max: break
                key = hashlib.sha1(re.sub(r"\s+", " ", b).encode("utf-8", "replace")).hexdigest()
                if not a.no_dedupe and key in seen_blocks:
                    print("= блок идентичен [script %s блок #%d] (текст выше)\n  ---" % seen_blocks[key]); dup += 1; shown += 1; continue
                seen_blocks[key] = (src, bi + 1); bt = b.strip()
                if a.full or len(bt) <= 900: print(bt + "\n  ---")
                else: print(bt[:900] + "\n  [ОБРЕЗАНО: показано 900 из %d символов; --full]\n  ---" % len(bt))
                shown += 1
            print("(блоков с переменной: %d, показано %d, из них свёрнуто как повтор: %d%s)" % (len(hit), shown, dup, "; ПОКАЗАНЫ НЕ ВСЕ: --max" if len(hit) > shown else ""))
        else:
            if a.summary: print("(строк D: текст не выводится: --summary)"); continue
            ls = txt.splitlines(); k = 0; total = sum(1 for l in ls if pat.search(l))
            for i, l in enumerate(ls):
                if pat.search(l) and k < a.max: print("%5d: %s" % (i + 1, l.strip()[:200])); k += 1
            print("(строк D с переменной: %d, показано %d%s)" % (total, k, "; ПОКАЗАНЫ НЕ ВСЕ: --max" if total > k else ""))
