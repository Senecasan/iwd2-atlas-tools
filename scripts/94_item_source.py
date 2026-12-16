# -*- coding: utf-8 -*-
"""94: откуда берётся предмет, который квест принимает (TakePartyItem). Только чтение, ничего не меняет.
py 94_item_source.py --out out_run --exp C:\\Games\\IWD2_Atlas_Raw\\spec_export\\2_logic
Вход: out_run\\q84\\quest_edge.csv (84 v0.2, колонка take), папка экспорта D/BAF. Выход: out_run\\item_source.csv, out_run\\item_source.md.
Идея [H]: настоящий FedEx = предмет выдан диалогом/скриптом (GiveItemCreate/GiveItem/CreateItem) и должен быть доставлен адресату;
если предмета нет среди выдач в D/BAF, то он лежит в мире (ARE/контейнер/магазин/добыча) = квест-сбор (GATHER?), не FedEx. Отсутствие в D/BAF НЕ доказывает, что предмет из ARE: ARE/CRE/STO здесь не читаются [?].
Класс: DELIVERY (все предметы выдаются в D/BAF) / MIXED / NO-GIVER (ни один предмет не выдаётся в D/BAF)."""
import csv, os, re, argparse, collections
GIVE = re.compile(r"\b(GiveItemCreate|GiveItem|CreateItem|CreateItemNumGlobal|GiveItemCreate)\s*\(\s*\"?([A-Za-z0-9_#]+)\"?", re.I)
TAKE = re.compile(r"\bTakePartyItem(?:Num|All)?\s*\(\s*\"?([A-Za-z0-9_#]+)\"?", re.I)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="out_run"); ap.add_argument("--exp", required=True); a = ap.parse_args()
    src = collections.defaultdict(set)
    for fn in sorted(os.listdir(a.exp)):
        if os.path.splitext(fn)[1].upper() not in (".D", ".BAF"): continue
        with open(os.path.join(a.exp, fn), encoding="utf-8", errors="replace") as fh: t = fh.read()
        for m in GIVE.finditer(t): src[m.group(2).upper()].add(os.path.splitext(fn)[0].upper())
    V = collections.defaultdict(lambda: {"items": set(), "dlgs": set(), "edges": 0})
    with open(os.path.join(a.out, "q84", "quest_edge.csv"), encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            tk = r.get("take", "")
            if not tk.strip() or not (r.get("journal", "").strip() or r.get("rewards", "").strip()): continue
            x = V[r["var"]]; x["edges"] += 1; x["dlgs"].add(r["dlg"].upper())
            for m in TAKE.finditer(tk): x["items"].add(m.group(1).upper())
    rows = []
    for v, x in V.items():
        have = [i for i in sorted(x["items"]) if src.get(i)]
        cls = "DELIVERY" if x["items"] and len(have) == len(x["items"]) else ("MIXED" if have else "NO-GIVER")
        rows.append([v, x["edges"], ",".join(sorted(x["dlgs"])[:3]), ",".join(sorted(x["items"])), ";".join("%s<-%s" % (i, "/".join(sorted(src[i])[:3])) for i in have), cls])
    rows.sort(key=lambda r: ({"DELIVERY": 0, "MIXED": 1, "NO-GIVER": 2}[r[5]], -r[1]))
    with open(os.path.join(a.out, "item_source.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow("var;take_edges;dialogs;items;given_by;class".split(";")); w.writerows(rows)
    cnt = collections.Counter(r[5] for r in rows)
    L = ["# item_source: %d переменных со сдачей предмета; %s [H]" % (len(rows), ", ".join("%s=%d" % kv for kv in sorted(cnt.items()))), "", "переменная | рёбер | диалоги | предметы | выдаётся в | класс", ""]
    L += [" | ".join(str(c) for c in r) for r in rows]
    t = "\n".join(L); open(os.path.join(a.out, "item_source.md"), "w", encoding="utf-8").write(t[:6000]); print(t[:6000])
if __name__ == "__main__": main()
