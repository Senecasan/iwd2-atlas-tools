#!/usr/bin/env python3
# 74_rt_tables.py: таблицы случайной добычи (RT_NORM, RT_FURY, RNDTRES). Для предмета показывает строки-заглушки (первый столбец), где он встречается;
# для строки (--row) выводит все варианты. Формат 2DA: строка 1 заголовок, строка 2 значение по умолчанию, строка 3 имена столбцов, далее строки.
# Семантика столбцов не подтверждена (читаем только структуру) [H].
#   py 74_rt_tables.py --export "C:\Games\IWD2_Atlas_Raw" --item USHFPN04 --item 00POTN04 --row USPNHF04 --row 00RTAVE1 --out rt.md
import argparse, collections, os
ap = argparse.ArgumentParser(); ap.add_argument("--export", required=True); ap.add_argument("--item", action="append", default=[]); ap.add_argument("--row", action="append", default=[])
ap.add_argument("--table", action="append", default=["RT_NORM", "RT_FURY", "RNDTRES"]); ap.add_argument("--out"); a = ap.parse_args()
def find(name):
    best = None
    for root, _, fs in os.walk(a.export):
        for f in fs:
            if f.upper() == name.upper() + ".2DA":
                pth = os.path.join(root, f)
                if best is None or ("override" in pth.lower() and "override" not in best.lower()): best = pth
    return best
def load(pth):
    txt = open(pth, "rb").read().decode("cp1251", "replace").splitlines()
    lines = [l.split() for l in txt if l.strip()]
    default = lines[1][0] if len(lines) > 1 and len(lines[1]) == 1 else ""
    hdr_i = 2 if default != "" else 1
    cols = lines[hdr_i] if len(lines) > hdr_i else []
    rows = collections.OrderedDict()
    for l in lines[hdr_i + 1:]: rows[l[0].upper()] = l[1:]
    return default, cols, rows
out = []
def p(s=""): out.append(s)
p("# Таблицы случайной добычи [F RT_*.2DA]; семантика столбцов [H]")
for t in a.table:
    pth = find(t)
    if not pth: p("\n## %s: файл не найден в экспорте [?]" % t); continue
    default, cols, rows = load(pth)
    p("\n## %s (%s)" % (t, pth)); p("строк %d, столбцов в заголовке %d, default `%s`, первые столбцы: %s" % (len(rows), len(cols), default, " ".join(cols[:8])))
    for it in a.item:
        it = it.upper(); hits = [(r, [(i, c) for i, c in enumerate(v) if c.upper() == it]) for r, v in rows.items() if any(c.upper() == it for c in v)]
        p("\n### предмет %s: строк с ним %d" % (it, len(hits)))
        if hits:
            p("| строка (заглушка) | позиции (индекс столбца) | значимых ячеек в строке |"); p("|---|---|---|")
            for r, pos in hits[:40]:
                sig = [c for c in rows[r] if c != default and c != "*"]
                p("| %s | %s | %d |" % (r, ",".join(str(i + 1) for i, _ in pos), len(sig)))
    for rw in a.row:
        rw = rw.upper(); v = rows.get(rw)
        p("\n### строка %s" % rw)
        if v is None: p("нет такой строки [?]"); continue
        cells = [(i + 1, c) for i, c in enumerate(v) if c != default and c != "*"]
        p("значимых ячеек %d из %d" % (len(cells), len(v))); cnt = collections.Counter(c for _, c in cells)
        p("| столбец | значение |"); p("|---|---|")
        for i, c in cells[:60]: p("| %s | %s |" % (cols[i - 1] if i - 1 < len(cols) else i, c))
        p("повторы: %s" % dict(cnt.most_common(8)))
txt = "\n".join(out)
if a.out: open(a.out, "w", encoding="utf-8").write(txt); print("записано", a.out)
else: print(txt)
