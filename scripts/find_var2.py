# -*- coding: utf-8 -*-
# Использование: python find_var.py <файл.json> <имя1> [имя2 ...]
# Печатает контекст вокруг каждого вхождения (по тексту, структура JSON не важна)
# и, если JSON разбирается, путь ключей до значения.
import sys, re, json, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
path, names = sys.argv[1], sys.argv[2:]
text = open(path, encoding="utf-8-sig", errors="replace").read()

def walk(o, p, needle, hits):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, p + [str(k)], needle, hits)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, p + [str(i)], needle, hits)
    elif isinstance(o, str) and needle in o.lower():
        hits.append(("/".join(p), o[:300].replace("\n", " ")))

try:
    data = json.loads(text)
except Exception as e:
    data = None
    print("JSON не разобран:", e)

for n in names:
    print("=== " + n)
    if data is not None:
        hits = []
        walk(data, [], n.lower(), hits)
        print("[по структуре] найдено:", len(hits))
        for p, v in hits:
            print("  ", p, "|", v)
    print("[по тексту]")
    for m in re.finditer(re.escape(n), text, re.I):
        s = max(0, m.start() - 400)
        print("  ...", re.sub(r"\s+", " ", text[s:m.start() + 300]))
        print("  -----")
