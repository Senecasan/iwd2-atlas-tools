# us_usref.py "<game_root>" [out.txt] [--names FILE]
# Read-only. Для каждого ресурса US* в override (стем <=8 симв.) ищет, кто на него ссылается:
# имя как целое слово (без учёта регистра) в override\*, data\*.bif и текстовых файлах корня игры.
# v2 (13.12): в бинарных ресурсах слева границы слова нет, справа граница только для имён короче 8 симв. (дополнены нулями);
# в текстовых файлах границы слова прежние. Нужно, чтобы не терять ссылки вида ARE-актёр -> CRE/скрипт.
# Файл сам на себя не считается. По умолчанию имена = стемы файлов US* в override;
# --names FILE: только стемы из списка (по одному на строку, можно "File: USxxx.SPL, Name: ..." из NI).
import sys, os, re, mmap
from collections import defaultdict
args = sys.argv[1:]
names_file = None
prev_file = None
if "--prev" in args:
    i = args.index("--prev"); prev_file = args[i+1]; del args[i:i+2]
if "--names" in args:
    i = args.index("--names"); names_file = args[i+1]; del args[i:i+2]
root = args[0]; out = args[1] if len(args) > 1 else "us_usref_out.txt"
ov = os.path.join(root, "override")
owned = defaultdict(set)  # STEM -> {EXT}
for f in os.listdir(ov):
    s, e = os.path.splitext(f)
    if s.upper().startswith("US") and len(s) <= 8:
        owned[s.upper()].add(e.lstrip(".").upper())
if names_file:
    want = set()
    for ln in open(names_file, encoding="utf-8", errors="replace"):
        m = re.search(r"\b(US[A-Za-z0-9_]{0,6})(?:\.\w+)?\b", ln)
        if m: want.add(m.group(1).upper())
    owned = {k: v for k, v in owned.items() if k in want}
tok_text = re.compile(rb"(?<![A-Za-z0-9_])(US[A-Za-z0-9_]{0,6})(?![A-Za-z0-9_])", re.I)
tok_bin = re.compile(rb"(US[A-Za-z0-9_]{6})|(US[A-Za-z0-9_]{0,5})(?![A-Za-z0-9_])", re.I)
def is_text(rel):
    return os.path.splitext(rel)[1].lower() in TEXT

refs = defaultdict(lambda: defaultdict(int))  # STEM -> {relfile: count}
TEXT = {".tp2", ".tra", ".d", ".baf", ".lua", ".ini", ".txt", ".2da", ".log", ".menu", ".tph", ".tpa"}
def scan(p, rel):
    try:
        if os.path.getsize(p) == 0: return
        with open(p, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            tk = tok_text if is_text(rel) else tok_bin
            for mt in tk.finditer(m):
                n = (mt.group(1) or mt.group(2)).decode("latin1").upper()
                if n in owned and rel.lower() != (n.lower()):
                    refs[n][rel] += 1
    except (ValueError, OSError):
        pass
nfiles = 0
for f in os.listdir(root):
    p = os.path.join(root, f)
    if os.path.isfile(p) and os.path.splitext(f)[1].lower() in TEXT:
        scan(p, f); nfiles += 1
for sub in ("override", "data"):
    for dp, _, fs in os.walk(os.path.join(root, sub)):
        for f in fs:
            if sub == "data" and not f.lower().endswith(".bif"): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, root); nfiles += 1
            scan(p, rel)
def own_files(n):
    return {n + "." + e for e in owned[n]}
rows = []
for n in sorted(owned):
    own = {x.lower() for x in own_files(n)}
    rr = {k: v for k, v in refs.get(n, {}).items() if os.path.basename(k).lower() not in own}
    rows.append((n, sorted(owned[n]), rr))
zero = [r for r in rows if not r[2]]
with open(out, "w", encoding="utf-8") as o:
    o.write(f"Ресурсов US*: {len(rows)}; файлов просмотрено: {nfiles}; без внешних ссылок: {len(zero)}\n\n")
    o.write("## БЕЗ ССЫЛОК (стем: расширения)\n")
    for n, ex, _ in zero: o.write(f"{n}\t{','.join(ex)}\n")
    o.write("\n## ЕСТЬ ССЫЛКИ (стем: расширения; число файлов; первые 3)\n")
    for n, ex, rr in rows:
        if rr:
            top = sorted(rr.items(), key=lambda kv: -kv[1])[:3]
            o.write(f"{n}\t{','.join(ex)}\t{len(rr)}\t" + "; ".join(f"{k}x{v}" for k, v in top) + "\n")
if prev_file:
    prev_zero = set()
    sec = False
    for ln in open(prev_file, encoding="utf-8", errors="replace"):
        if ln.startswith("## БЕЗ ССЫЛОК"): sec = True; continue
        if ln.startswith("## ЕСТЬ ССЫЛКИ"): sec = False
        if sec and ln.strip():
            prev_zero.add(ln.split("\t")[0].strip().upper())
    now_zero = {r[0] for r in zero}
    found_new = sorted(prev_zero - now_zero)
    with open(out, "a", encoding="utf-8") as o:
        o.write(f"\n## СРАВНЕНИЕ С {prev_file}\nбыло без ссылок: {len(prev_zero)}; стало: {len(now_zero)}; ссылки найдены у: {len(found_new)}\n")
        for n in found_new:
            rr = next(r[2] for r in rows if r[0] == n)
            o.write(n + "\t" + "; ".join(sorted(rr)[:3]) + "\n")
print(open(out, encoding="utf-8").read()[:2000])
