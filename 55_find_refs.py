#!/usr/bin/env python3
# 55_find_refs.py: ищет упоминания имён ресурсов во ВСЕХ файлах экспорта (текст и бинарные, кроме графики и звука).
# Имена берутся из unbound.txt (строки «- ИМЯ: …») плюс список «висячих» диалогов CRE.
# Запуск: py 55_find_refs.py --export "C:\Games\IWD2_Atlas_Raw" --unbound unbound.txt > refs.txt
import argparse, collections, os, re

ap = argparse.ArgumentParser()
ap.add_argument("--export", required=True)
ap.add_argument("--unbound", default="")
ap.add_argument("--names", default="", help="доп. имена через запятую")
a = ap.parse_args()

names = ["USREIG", "USGEOF", "USPAIR", "USSERS", "USVEIR", "USVREK", "USVUNA", "USXHAA", "USZACK", "USEMMA",
         "10AENGS", "10CATW", "60NATHAN", "60WEED", "10SWIFTH_DEAD", "12GABLE_DEAD", "12KADENC_DEAD", "MAGDR_DEAD"]
if a.unbound and os.path.exists(a.unbound):
    for ln in open(a.unbound, encoding="utf-8", errors="replace"):
        m = re.match(r"- ([A-Za-z0-9_]+):", ln)
        if m:
            names.append(m.group(1))
if a.names:
    names += [x.strip() for x in a.names.split(",") if x.strip()]
names = list(dict.fromkeys(n.upper() for n in names))
low = {n: n.lower().encode() for n in names}

SKIP = {".bam", ".mos", ".wav", ".png", ".bmp", ".tis", ".wbm", ".mve", ".acm", ".plt", ".pvrz", ".ogg", ".jpg", ".gif", ".tlk"}
hits = {n: collections.defaultdict(int) for n in names}
nfiles = 0
for root, _, fs in os.walk(a.export):
    for f in fs:
        stem, ext = os.path.splitext(f)
        if ext.lower() in SKIP:
            continue
        p = os.path.join(root, f)
        try:
            if os.path.getsize(p) > 20_000_000:
                continue
            data = open(p, "rb").read().lower()
        except Exception:
            continue
        nfiles += 1
        for n, pat in low.items():
            if stem.upper() == n:
                continue
            i = data.find(pat)
            c = 0
            while i != -1:
                b = data[i - 1:i] if i else b" "
                e = data[i + len(pat):i + len(pat) + 1]
                if not (b.isalnum() or b == b"_") and not (e.isalnum() or e == b"_"):
                    c += 1
                i = data.find(pat, i + 1)
            if c:
                hits[n][os.path.relpath(p, a.export)] += c
print("просмотрено файлов:", nfiles, "; имён:", len(names))
for n in names:
    h = hits[n]
    exts = collections.Counter(os.path.splitext(k)[1].lower() for k in h)
    top = sorted(h.items(), key=lambda kv: -kv[1])[:6]
    print("- %s: файлов %d %s | %s" % (n, len(h), dict(exts), "; ".join("%s ×%d" % kv for kv in top) or "ничего"))
