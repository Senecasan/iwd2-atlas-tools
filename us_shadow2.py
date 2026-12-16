# us_shadow2.py "<папка D-экспорта>" [out.txt]   (только чтение; расширение us_shadow.py)
# Кандидаты на старт диалога: (A) состояния с пустым "// from:" и условием/WEIGHT (как в us_shadow.py);
# (B) ДОПОЛНИТЕЛЬНО состояния, у которых есть входящие переходы, но есть собственное условие/WEIGHT [H, документация WeiDU/IESDP: условие состояния делает его стартовым кандидатом].
# Состояние S затенено, если у более раннего кандидата E (по WEIGHT, иначе по порядку в файле) все условия входят в S, либо у E условие пустое/True().
# Метка пары: A — оба состояния без входящих; B — хотя бы у одного есть входящие. Результат — КАНДИДАТЫ, сверять по файлу/игре.
import sys, os, re
root = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "us_shadow2_out.txt"
hdr = re.compile(r"^IF\s+(?:WEIGHT\s+#(-?\d+)\s+)?~(.*?)~\s+THEN\s+BEGIN\s+(\d+)\s*//\s*from:([^\n]*)", re.M | re.S)
def norm(a): return re.sub(r"\s+", "", a).lower()
def atoms(t): return [norm(x) for x in t.replace("\r", "").split("\n") if x.strip()]
def always(t):
    a = atoms(t); return not a or a == ["true()"]
res = []; nfiles = 0; nA = nB = 0
for dp, _, fs in os.walk(root):
    for f in sorted(fs):
        if not f.lower().endswith(".d"): continue
        raw = open(os.path.join(dp, f), "rb").read()
        try: txt = raw.decode("utf-8")
        except UnicodeDecodeError: txt = raw.decode("cp1251", "replace")
        ms = re.search(r"^//\s*source\s*:\s*(.*)$", txt, re.M); layer = ms.group(1).strip() if ms else "?"
        nfiles += 1; st = []
        for m in hdr.finditer(txt):
            w, trig, sid, frm = m.group(1), m.group(2), int(m.group(3)), m.group(4).strip()
            has_in = bool(frm)
            if w is None and not trig.strip(): continue   # пустое условие без WEIGHT: не кандидат
            st.append([int(w) if w is not None else None, trig, sid, w is not None, has_in, frm])
        nA += sum(1 for s in st if not s[4]); nB += sum(1 for s in st if s[4])
        for k, s in enumerate(st):
            if s[0] is None: s[0] = k
        seq = [st[k] for k in sorted(range(len(st)), key=lambda k: (st[k][0], k))]
        for j in range(1, len(seq)):
            sj = seq[j]; aj = atoms(sj[1]); hit = None
            for i in range(j):
                si = seq[i]; ai = atoms(si[1])
                if ai == ["false()"]: continue
                if always(si[1]): hit = (si, "ВСЕГДА-ИСТИНА"); break
                if any(x.startswith("or(") for x in ai): continue
                if set(ai) <= set(aj) and (aj != ai or i < j): hit = (si, "ПОДМНОЖЕСТВО" if ai != aj else "ТО ЖЕ УСЛОВИЕ"); break
            if hit:
                si, kind = hit; cut = lambda t: re.sub(r"\s+", " ", t).strip()[:80]
                tag = "B" if (sj[4] or si[4]) else "A"
                res.append((tag, f + " [" + layer + "]", sj[2], sj[5][:30], cut(sj[1]), si[2], si[5][:30], cut(si[1]), kind))
with open(out, "w", encoding="utf-8") as o:
    o.write(f"D-файлов: {nfiles}; кандидатов-стартов без входящих: {nA}; с входящими: {nB}\n")
    for tag in "AB":
        sel = [r for r in res if r[0] == tag]
        o.write(f"\n## {tag}: {len(sel)}  ({'оба без входящих (как us_shadow.py)' if tag=='A' else 'у затенённого или затеняющего есть входящие переходы'})\n")
        for r in sel:
            o.write(f"{r[1]}: state {r[2]} (from: {r[3] or '-'}) [{r[4]}] затенён state {r[5]} (from: {r[6] or '-'}) [{r[7]}] — {r[8]}\n")
print("готово:", out, "| A:", sum(1 for r in res if r[0]=="A"), "| B:", sum(1 for r in res if r[0]=="B"))
