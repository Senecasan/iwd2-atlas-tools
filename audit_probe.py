#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_probe.py v0.1 - ТОЛЬКО ЧТЕНИЕ. Ничего в базах, скриптах и out_run не меняет.

Делает две вещи и пишет один текстовый файл probe_out.txt (в текущей папке):
  1. Схема обеих SQLite-баз (CREATE-тексты, индексы, число строк) - открывает базы в режиме mode=ro.
  2. Проверка уникальности ключей рёбер в quest_edge.csv (три варианта ключа) + устойчивость к сдвигу индексов.

Запуск (Windows, из любой папки, лучше НЕ из scripts, чтобы файл не лёг рядом со скриптами):
  py audit_probe.py --tools "C:\\Games\\IWD2_Atlas_Tools" --edge "C:\\Games\\IWD2_Atlas_Tools\\scripts\\out_run\\q84\\quest_edge.csv"
Если базы лежат не под --tools, укажите --db путь1 --db путь2.
Присылайте probe_out.txt.
"""
import argparse, csv, os, sqlite3, sys
from collections import defaultdict, Counter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

def find_dbs(root):
    out = {}
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if f.lower() in ("atlas.db", "atlas_links.db"):
                out.setdefault(f.lower(), []).append(os.path.join(dp, f))
    return out

def dump_db(path, w):
    w("=" * 70)
    w("DB: %s  (%d bytes)" % (path, os.path.getsize(path)))
    try:
        con = sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)
    except Exception as e:
        w("ОШИБКА открытия: %s" % e)
        return
    cur = con.cursor()
    rows = cur.execute("select type,name,tbl_name,sql from sqlite_master where name not like 'sqlite_%' order by type desc,name").fetchall()
    tabs = [r for r in rows if r[0] == "table"]
    w("таблиц: %d, индексов: %d, view: %d" % (len(tabs), sum(1 for r in rows if r[0] == "index"), sum(1 for r in rows if r[0] == "view")))
    for t, n, tn, sql in rows:
        if t == "table":
            try:
                cnt = cur.execute('select count(*) from "%s"' % n).fetchone()[0]
            except Exception as e:
                cnt = "?(%s)" % e
            w("")
            w("-- TABLE %s  rows=%s" % (n, cnt))
            w((sql or "").strip())
        elif t == "index":
            w("-- INDEX %s ON %s: %s" % (n, tn, (sql or "(auto)").replace("\n", " ")))
        elif t == "view":
            w("-- VIEW %s: %s" % (n, (sql or "").replace("\n", " ")[:300]))
    con.close()

def edges(path, w):
    w("=" * 70)
    w("EDGES: %s" % path)
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        rd = list(csv.reader(f, delimiter=";"))
    if not rd:
        w("пусто")
        return
    hdr = rd[0]
    body = rd[1:] if hdr and hdr[0].lower() in ("variable", "var", "quest", "переменная") else rd
    w("заголовок: %s" % (";".join(hdr) if body is not rd else "(нет, первая строка - данные)"))
    w("строк: %d; столбцов в первой строке: %d; разные длины строк: %s" % (len(body), len(body[0]) if body else 0, sorted(Counter(len(r) for r in body).items())))
    # позиции: 0 var, 1 dlg, 2 state, 3 trans, 4 reply strref, 5 to
    A = defaultdict(list); B = defaultdict(list); C = defaultdict(list); D = defaultdict(list)
    for i, r in enumerate(body):
        if len(r) < 6:
            continue
        v, d, s, t, rp, to = [x.strip() for x in r[:6]]
        A[(v, d, s, t)].append(i)
        B[(v, d, s, rp, to)].append(i)
        C[(v, d, s, rp)].append(i)
        D[(d, s, t)].append(i)
    def rep(name, dct, descr):
        dup = {k: v for k, v in dct.items() if len(v) > 1}
        w("")
        w("%s %s: ключей %d, с повтором %d" % (name, descr, len(dct), len(dup)))
        for k, v in list(dup.items())[:15]:
            w("  повтор %s -> строки %s" % (" | ".join(k), [x + 2 for x in v][:6]))
    rep("A", A, "(переменная, диалог, состояние, переход)")
    rep("B", B, "(переменная, диалог, состояние, strref реплики, to) - устойчив к сдвигу номеров переходов")
    rep("C", C, "(переменная, диалог, состояние, strref реплики)")
    w("")
    w("D (диалог, состояние, переход) без переменной: ключей %d, в среднем строк на ключ %.2f (несколько переменных на один переход - норма)" % (len(D), len(body) / max(1, len(D))))
    # реплики без strref
    nostr = sum(1 for r in body if len(r) > 4 and not r[4].strip())
    w("строк без strref реплики (поле пусто): %d" % nostr)
    # переменные с разным регистром/областью
    names = defaultdict(set)
    for r in body:
        if r:
            names[r[0].strip().upper()].add(r[0].strip())
    mixed = {k: v for k, v in names.items() if len(v) > 1}
    w("переменных с разным написанием регистра: %d %s" % (len(mixed), list(mixed.items())[:5]))
    # диалоги, которые мод наверняка трогал (для сравнения до/после)
    for dl in ("12SHAWFO", "60JERMS2", "60GERBA2", "60NATHA2", "41NATE"):
        n = sum(1 for r in body if len(r) > 1 and r[1].strip().upper() == dl)
        w("строк по диалогу %s: %d" % (dl, n))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", default=r"C:\Games\IWD2_Atlas_Tools")
    ap.add_argument("--db", action="append", default=[])
    ap.add_argument("--edge", default="")
    ap.add_argument("--out", default="probe_out.txt")
    a = ap.parse_args()
    lines = []
    def w(s=""):
        lines.append(s)
        print(s)
    dbs = list(a.db)
    if not dbs and os.path.isdir(a.tools):
        found = find_dbs(a.tools)
        for k, v in found.items():
            w("найдено %s: %s" % (k, v))
            dbs.append(v[0])
    for p in dbs:
        if os.path.isfile(p):
            dump_db(p, w)
        else:
            w("нет файла %s" % p)
    if a.edge and os.path.isfile(a.edge):
        edges(a.edge, w)
    else:
        w("quest_edge.csv не указан или не найден: %s" % a.edge)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\nЗаписано: %s (%d строк)" % (os.path.abspath(a.out), len(lines)))

if __name__ == "__main__":
    main()
