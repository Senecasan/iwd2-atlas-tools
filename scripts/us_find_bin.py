#!/usr/bin/env python3
"""Поиск 8-байтового resref (без учёта регистра) в бинарных файлах.
Read-only. Пример: py us_find_bin.py --name 30GOBH00 --root <game>\override --root <game>\override\..\data
Вывод: файл, смещение (hex), контекст — 16 байт до. Для CRE/ARE смещение сверяют с IESDP."""
import argparse, os, re, sys
ap = argparse.ArgumentParser()
ap.add_argument('--name', required=True, nargs='+')
ap.add_argument('--root', required=True, action='append')
ap.add_argument('--ext', default='CRE,ARE,DLG,ITM,SPL,STO,EFF,WMP,BCS,BS')
ap.add_argument('--max', type=int, default=200)
a = ap.parse_args()
exts = {'.' + e.strip().upper() for e in a.ext.split(',')}
pats = {n: re.compile(re.escape(n.encode('latin-1')), re.I) for n in a.name}
n = 0
for root in a.root:
    for dp, _, fs in os.walk(root):
        for f in fs:
            if os.path.splitext(f)[1].upper() not in exts:
                continue
            p = os.path.join(dp, f)
            try:
                b = open(p, 'rb').read()
            except OSError:
                continue
            for name, rx in pats.items():
                for m in rx.finditer(b):
                    # resref целиком: следующий байт 0 или конец (иначе префикс более длинного имени)
                    e = m.end()
                    if e < len(b) and b[e] not in (0,) and len(name) < 8:
                        continue
                    print(f'{name}\t{p}\t0x{m.start():X}')
                    n += 1
                    if n >= a.max:
                        sys.exit(0)
print(f'# совпадений: {n}', file=sys.stderr)
