# us_engtext.py [spec_export_dir] [out.txt]   (только чтение)
# Ищет в экспортах .D реплики SAY/REPLY, где текст без кириллицы и с >=3 латинскими словами (непереведённые строки dialog.tlk).
import sys, os, re, glob
from collections import defaultdict
root = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Raw\us_engtext.txt"
pat = re.compile(r"(SAY|REPLY)\s+#(\d+)\s*/\*\s*~(.*?)~\s*\*/", re.S)
found = defaultdict(lambda: [None, set()])
nfiles = 0
for p in sorted(glob.glob(os.path.join(root, "*.D")) + glob.glob(os.path.join(root, "*.d"))):
    raw = open(p, "rb").read(); nfiles += 1
    try: t = raw.decode("utf-8")
    except UnicodeDecodeError: t = raw.decode("cp1251", "replace")
    for m in pat.finditer(t):
        s = re.sub(r"\s+", " ", m.group(3)).strip()
        if re.search(r"[А-Яа-яЁё]", s): continue
        if len(re.findall(r"[A-Za-z]{2,}", s)) < 3: continue
        e = found[int(m.group(2))]; e[0] = s; e[1].add(os.path.basename(p))
with open(out, "w", encoding="utf-8") as o:
    o.write(f"Файлов .D: {nfiles}; strref с английским текстом: {len(found)}\n\n")
    for k in sorted(found):
        s, fs = found[k]
        o.write(f"#{k}\t{','.join(sorted(fs))[:60]}\t{s[:110]}\n")
print(open(out, encoding="utf-8").read()[:1500])
