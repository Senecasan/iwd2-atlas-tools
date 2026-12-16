# us_shadow.py "<папка D-экспорта>" [out.txt]
# Только чтение. Ищет «затенённые» стартовые состояния диалога: состояние S недостижимо как старт,
# если у более раннего (по WEIGHT/порядку) старта E все условия входят в условия S (либо у E условие пустое/True()).
# Стартовое состояние = в экспорте NI "// from:" пусто. Триггеры с Or(...) сравниваются только при пустом/True() у E.
# Результат — список КАНДИДАТОВ (сверять по файлу/игре).
import sys, os, re
root = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "us_shadow_out.txt"
hdr = re.compile(r"^IF\s+(?:WEIGHT\s+#(-?\d+)\s+)?~(.*?)~\s+THEN\s+BEGIN\s+(\d+)\s*//\s*from:([^\n]*)", re.M | re.S)
def norm(a): return re.sub(r"\s+", "", a).lower()
def atoms(t):
    return [norm(x) for x in t.replace("\r", "").split("\n") if x.strip()]
def always(t):
    a = atoms(t)
    return not a or a == ["true()"]
res = []; nfiles = 0; nstarts = 0
for dp, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.lower().endswith(".d"): continue
        raw = open(os.path.join(dp, f), "rb").read()
        try: txt = raw.decode("utf-8")
        except UnicodeDecodeError: txt = raw.decode("cp1251", "replace")
        ms = re.search(r"^//\s*source\s*:\s*(.*)$", txt, re.M); layer = ms.group(1).strip() if ms else "?"
        nfiles += 1
        starts = []
        for m in hdr.finditer(txt):
            w, trig, sid, frm = m.group(1), m.group(2), int(m.group(3)), m.group(4).strip()
            if frm: continue
            if w is None and not trig.strip(): continue   # пустой триггер без WEIGHT: не отличить от цели EXTERN
            starts.append([int(w) if w is not None else None, trig, sid, w is not None])
        nstarts += len(starts)
        for k, s in enumerate(starts):
            if s[0] is None: s[0] = k
        order = sorted(range(len(starts)), key=lambda k: (starts[k][0], k))
        seq = [starts[k] for k in order]
        for j in range(1, len(seq)):
            sj = seq[j]; aj = atoms(sj[1]); hit = None
            for i in range(j):
                si = seq[i]; ai = atoms(si[1])
                if atoms(si[1]) == ["false()"]: continue
                if always(si[1]):
                    hit = (si, "ВСЕГДА-ИСТИНА"); break
                if any(x.startswith("or(") for x in ai): continue
                if set(ai) <= set(aj) and aj != ai or (ai == aj and i < j):
                    hit = (si, "ПОДМНОЖЕСТВО" if ai != aj else "ТО ЖЕ УСЛОВИЕ"); break
            if hit:
                si, kind = hit
                cut = lambda t: re.sub(r"\s+", " ", t).strip()[:90]
                res.append((f + " [" + layer + "]", sj[2], ("#%d" % sj[0]) if sj[3] else "~%d" % sj[0], cut(sj[1]), si[2], ("#%d" % si[0]) if si[3] else "~%d" % si[0], cut(si[1]), kind))
with open(out, "w", encoding="utf-8") as o:
    o.write(f"D-файлов: {nfiles}; стартовых состояний: {nstarts}; затенённых кандидатов: {len(res)}\n\n")
    for r in res:
        o.write(f"{r[0]}: state {r[1]} (W{r[2]}) [{r[3]}] затенён state {r[4]} (W{r[5]}) [{r[6]}] — {r[7]}\n")
print(open(out, encoding="utf-8").read()[:6000])
