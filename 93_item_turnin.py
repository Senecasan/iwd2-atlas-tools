# -*- coding: utf-8 -*-
"""93: детектор «сдача предмета» по ВСЕМ переменным с журналом/наградой (не только с Quest в имени). Только чтение out_run, ничего не меняет.
py 93_item_turnin.py --out out_run
Вход (нужен quest_edge.csv из 84_quest_edges v0.2 с колонками items/skill_g/take; guard_other предметы и навыки НЕ содержит): out_run\\q84\\quest_edge.csv, out_run\\q84\\var_index.csv. Выход: out_run\\item_turnin.csv, out_run\\item_turnin.md.
Идея [H]: настоящий FedEx = рёбра диалога с журналом/наградой, где охрана требует предмет (PartyHasItem/HasItem/NumItemsParty) и нет проверок навыков;
отчёты о событиях мира (Hiepherus, Sheemish, Veira) предмета не требуют. Класс:
  v0.4: TURNIN-VARIED = TakePartyItem, навыков нет, но в одном состоянии >=3 разных набора предметов (уже вариативно по предметам; не кандидат). routes = макс. число таких наборов.
  v0.3: TURNIN-OPEN: в DO ребра с журналом/наградой есть TakePartyItem, навыков в охранах нет (кандидат на мод); TURNIN-SKILL: то же, но навык уже есть (уже вариативно/доработано модом);
  ITEMCHK: предмет только проверяется (PartyHasItem без Take: ключи, двери); WORLD: писатели только BAF; NOITEM: прочее.
wkind: типы ресурсов-писателей по var_index (DLG/BAF/другое)."""
import csv, os, re, argparse, collections
IT = re.compile(r"PartyHasItem|HasItem|NumItemsParty|PartyGoldGT|ItemIsIdentified", re.I)
SK = re.compile(r"BLUFF|DIPLOMACY|INTIMIDATE|SEARCH|SPELLCRAFT|WILDERNESS|OPENLOCK|DISABLEDEVICE|PICKPOCKET|HIDE|MOVESIL|USEMAGIC|ALCHEMY|HEAL|CHECKSKILL", re.I)
def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as fh: return list(csv.DictReader(fh, delimiter=";"))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="out_run"); ap.add_argument("--top", type=int, default=40); a = ap.parse_args()
    V = collections.defaultdict(lambda: {"edges": 0, "item": 0, "take": 0, "skill": 0, "jr": 0, "rw": 0, "dlgs": set(), "wk": collections.Counter(), "rt": collections.defaultdict(set)})
    for r in rd(os.path.join(a.out, "q84", "quest_edge.csv")):
        if not (r.get("journal", "").strip() or r.get("rewards", "").strip()): continue
        x = V[r["var"]]; x["edges"] += 1; x["dlgs"].add(r["dlg"].upper())
        if r.get("journal", "").strip(): x["jr"] += 1
        if r.get("rewards", "").strip(): x["rw"] += 1
        g = r.get("guard_other", "") + " " + r.get("rewards", "")
        if r.get("items", "").strip() or r.get("take", "").strip(): x["item"] += 1      # v0.2: колонки items/take из 84 v0.2
        if r.get("take", "").strip():
            x["take"] += 1                                                              # v0.3: TakePartyItem в DO = настоящая сдача
            x["rt"][(r["dlg"].upper(), r["state"])].add(" ".join(sorted(r["take"].upper().split())))   # v0.4: разные наборы предметов в одном состоянии = разные маршруты
        if r.get("skill_g", "").strip() or SK.search(r.get("guard_other", "")): x["skill"] += 1
    for r in rd(os.path.join(a.out, "q84", "var_index.csv")):
        if r["role"] == "W" and r["var"] in V: V[r["var"]]["wk"][os.path.splitext(r["res"])[1].lstrip(".").upper() or "DLG"] += 1   # v0.3: ресурс без расширения = диалог
    rows = []
    for v, x in V.items():
        wk = ",".join("%s%d" % kv for kv in sorted(x["wk"].items()))
        routes = max((len(t) for t in x["rt"].values()), default=0)
        cls = ("TURNIN-SKILL" if x["skill"] else ("TURNIN-VARIED" if routes >= 3 else "TURNIN-OPEN")) if x["take"] else ("ITEMCHK" if x["item"] else ("WORLD" if "BAF" in x["wk"] and "DLG" not in x["wk"] else "NOITEM"))
        rows.append([v, "quest" in v.lower(), x["edges"], x["item"], x["take"], x["skill"], x["jr"], x["rw"], x["dlgs"].__len__(), wk, cls, ",".join(sorted(x["dlgs"])[:5]), routes])
    rows.sort(key=lambda r: (r[10] != "TURNIN-OPEN", -r[4], -r[2]))
    with open(os.path.join(a.out, "item_turnin.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow("var;quest_in_name;edges;item_edges;take_edges;skill_edges;journal;rewards;dlgs;writers;class;dialogs;routes".split(";")); w.writerows(rows)
    cnt = collections.Counter(r[10] for r in rows); noq = sum(1 for r in rows if r[10] == "TURNIN-OPEN" and not r[1])
    L = ["# item_turnin: %d переменных с журналом/наградой; %s; TURNIN-OPEN без 'Quest' в имени: %d [H]" % (len(rows), ", ".join("%s=%d" % kv for kv in sorted(cnt.items())), noq), "",
         "переменная | Quest в имени | рёбер | item | take | навык | жур | нагр | диал | писатели | класс | диалоги | маршрутов", ""]
    for r in [r for r in rows if r[10] == "TURNIN-OPEN"][:a.top] + [r for r in rows if r[10] == "TURNIN-VARIED"][:a.top] + [r for r in rows if r[10] == "TURNIN-SKILL"][:a.top]: L.append(" | ".join(str(c) for c in r))
    t = "\n".join(L); open(os.path.join(a.out, "item_turnin.md"), "w", encoding="utf-8").write(t[:5000]); print(t[:5000])
if __name__ == "__main__": main()
