#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""us_lua_func.py - ТОЛЬКО ЧТЕНИЕ. Вырезает тела Lua-функций (от `function NAME` до `end` в первой колонке, максимум --max строк)
и дописывает их в один текстовый файл. Нужен, чтобы не пересылать целиком файлы по МБ.
Запуск: py scripts\\us_lua_func.py --file "<путь к .lua>" --out C:\\Games\\IWD2_Atlas_Raw\\us_lua_funcs.txt NAME[:ЧИСЛО_СТРОК_ЗАПАСА] ...
Если у функции нет `end` в первой колонке в пределах --max строк, берётся --max строк."""
import argparse, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--file", required=True); ap.add_argument("--out", required=True); ap.add_argument("--max", type=int, default=400); ap.add_argument("names", nargs="+")
a = ap.parse_args()
raw = open(a.file, "rb").read()
try: text = raw.decode("utf-8")
except UnicodeDecodeError: text = raw.decode("cp1251", "replace")
lines = text.splitlines()
out = open(a.out, "a", encoding="utf-8")
for name in a.names:
    pat = re.compile(r"^\s*(local\s+)?function\s+" + re.escape(name) + r"\s*\(")
    hit = [i for i, l in enumerate(lines) if pat.match(l)]
    out.write(f"\n===== {name} @ {a.file} (определений: {len(hit)}) =====\n")
    for i in hit:
        j = i
        while j < len(lines) and j - i < a.max and not (j > i and lines[j].rstrip() == "end"): j += 1
        out.write(f"--- строки {i + 1}..{j + 1} ---\n" + "\n".join(lines[i:j + 1]) + "\n")
    print(name, "определений:", len(hit))
