# us_binref.py "<game_root>" [out.txt] [NAME ...]
# Read-only. Ищет имена ресурсов (по умолчанию 14 кандидатов) как 8-байтные/текстовые строки в бинарных ресурсах:
# override\* и data\*.bif (CRE/ARE/BCS/DLG внутри BIF не распакованы, ищем сырые байты, без учёта регистра).
# v2 (13.12): границы слова ослаблены, чтобы не терять совпадения в бинарных записях (ARE/CRE/DLG),
# где соседний байт может быть буквой/цифрой. Слева границы нет; справа граница только для имён короче 8 симв.
# (они дополнены нулями), у 8-символьных имён границы справа нет. Возможны ложные совпадения (подстрока), но не пропуски.
# v2.1 (13.12): лимит вывода на пару файл+имя (было 5 на файл: BCS.BIF скрывал имена), сводка по именам в конце.
# Печатает смещение и 40 байт контекста.
import sys, os, re, mmap
root = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "us_binref_out.txt"
names = sys.argv[3:] or "USABINNA USANDORA USBANTTM USBSNTEL USGEOFLV USJOIN2 USLEMURE USNOPLOT USOMNIRS USOMNIVI USSAATGN USSTRL UST3001A USTW220".split()
names = sorted(set(n.upper() for n in names), key=lambda x: -len(x))
pat = re.compile(b"|".join(b"(" + re.escape(n.encode()) + b")" + (rb"(?![A-Za-z0-9_])" if len(n) < 8 else b"") for n in names), re.I)
tot = {}
def scan_file(p, rel, o, stats):
    try:
        sz = os.path.getsize(p)
        if sz == 0: return
        with open(p, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            n = 0; per = {}
            for mt in pat.finditer(m):
                n += 1
                key = mt.group(0).upper()
                per[key] = per.get(key, 0) + 1
                tot[key] = tot.get(key, 0) + 1
                if per[key] <= 3:
                    a = max(0, mt.start() - 16); b = min(sz, mt.end() + 24)
                    ctx = bytes(m[a:b]).replace(b"\x00", b".").decode("latin1", "replace")
                    o.write(f"{mt.group(0).decode('latin1').upper()[:len(mt.group(0))]:9} {rel} @{mt.start()}  ..{ctx}..\n")
            if n: stats[rel] = n
    except (ValueError, OSError) as e:
        o.write(f"# не прочитан {rel}: {e}\n")
stats = {}
nfiles = 0
with open(out, "w", encoding="utf-8") as o:
    o.write("Имена: " + ", ".join(names) + "\n")
    for sub in ("override", "data"):
        d = os.path.join(root, sub)
        for dp, _, fs in os.walk(d):
            for f in fs:
                if sub == "data" and not f.lower().endswith(".bif"): continue
                p = os.path.join(dp, f); nfiles += 1
                scan_file(p, os.path.relpath(p, root), o, stats)
    o.write("\nСВОДКА по именам (всего совпадений; печатается до 3 на пару файл+имя):\n")
    for n in names:
        k = [t for t in tot if t.upper().startswith(n.encode().upper()) or n.encode().upper() in t.upper()]
        o.write(f"  {n}: {sum(tot[t] for t in k)}\n")
    o.write(f"\nФайлов просмотрено: {nfiles}; файлов с совпадениями: {len(stats)}\n")
print(open(out, encoding="utf-8").read()[-3500:])
