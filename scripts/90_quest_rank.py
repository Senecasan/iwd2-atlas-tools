# -*- coding: utf-8 -*-
"""90: рейтинг квестовых переменных по потенциалу вариативности (M6). Только чтение out_run, ничего не меняет.
Вход: out_run\\q84\\var_index.csv, out_run\\q84\\quest_edge.csv. Выход: out_run\\quest_rank.csv, out_run\\quest_rank.md (<= 3 КБ).
Квест = переменная, в имени которой есть "Quest" [H: нужна сверка с журналом]. Метрики [H, веса ниже, можно менять]:
  edges - рёбра диалогов, читающих переменную; dlgs - ресурсы-участники (читают или пишут, D и BAF) плюс диалоги из рёбер; vals - различные записанные значения (SetGlobal);
  skills - рёбра с проверкой навыка в прочих охранах (BLUFF/DIPLOMACY/INTIMIDATE/...); jr - рёбра с журналом; rw - рёбра с наградой.
  Класс: VARIED (skills>=2), ALT (v0.14: до одного значения ведут записи журнала с разными id = уже есть разные способы; 41NateFreeQuest: ключ/взлом двери), FEDEX? (skills=0, участников<=3, vals<=4), LINEAR (остальное).
  Потенциал = 2*rw + jr + 0.5*min(edges,20) - 3*skills ; чем выше, тем выгоднее добавить способ решения.
  v0.17: skd - число проверок навыков CheckSkill/GT/LT в самих D-диалогах-участниках (--logic), не только на рёбрах, читающих переменную
  (40GoublikaQuest: проверки Intimidate стоят выше по диалогу, поэтому skills=0 ложно). skd>=2 -> класс SKILL-DLG (уже вариативный по диалогу).
  v0.18: skd считается по состояниям: берутся состояния, из которых идут рёбра переменной (quest_edge.state), плюс их предки по GOTO до --depth (по умолчанию 2);
  проверки навыков ищутся в этих блоках. Диалоги, где переменная только пишется (рёбер нет), считаются целиком, как в v0.17. skd_all = по всему файлу (для сравнения).
  Причина: 60JERMS2 общий для 60Key и 60Hiepherus, диалог-целиком приписывал Bluff мода US_60Key чужому квесту.
py 90_quest_rank.py --out out_run [--depth 2] [--logic C:\\Games\\IWD2_Atlas_Raw\\spec_export\\2_logic] [--top 25]"""
import csv, os, re, argparse, collections
CS = re.compile(r"CheckSkill(?:GT|LT)?\(\s*\w+\s*,\s*(-?\d+)\s*,\s*(\w+)\s*\)", re.I)
SK = re.compile(r"BLUFF|DIPLOMACY|INTIMIDATE|SEARCH|SPELLCRAFT|WILDERNESS|OPENLOCK|DISABLEDEVICE|PICKPOCKET|HIDE|MOVESIL|USEMAGIC|ALCHEMY|HEAL|CHECKSTAT", re.I)
def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as fh: return list(csv.DictReader(fh, delimiter=";"))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="out_run"); ap.add_argument("--top", type=int, default=25); ap.add_argument("--depth", type=int, default=2); ap.add_argument("--logic", default=r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic"); a = ap.parse_args()
    q = {}
    def g(v): return q.setdefault(v, {"dlgs": set(), "edges": 0, "skills": 0, "jr": 0, "rw": 0, "alt": collections.defaultdict(set), "vals": set(), "wres": set(), "res": set(), "est": collections.defaultdict(set)})
    for r in rd(os.path.join(a.out, "q84", "var_index.csv")):
        v = r["var"]
        if "quest" not in v.lower(): continue
        x = g(v); x["res"].add(os.path.splitext(r["res"])[0].upper())
        if r["role"] == "W":
            x["wres"].add(r["res"].upper())
            if r["op"] == "set" and r["value"].lstrip("-").isdigit(): x["vals"].add(int(r["value"]))
    for r in rd(os.path.join(a.out, "q84", "quest_edge.csv")):
        v = r["var"]
        if "quest" not in v.lower(): continue
        x = g(v); x["dlgs"].add(r["dlg"].upper()); x["edges"] += 1; x["est"][r["dlg"].upper()].add(str(r["state"]).strip())
        if SK.search(r.get("guard_other", "")) or r.get("skill_g", "").strip(): x["skills"] += 1   # v0.19: skill_g из 84 v0.2; в v0.18 guard_other навыков не содержал, поэтому skills всегда 0
        if r.get("journal", "").strip(): x["jr"] += 1; x["alt"][r.get("to", "")].add(r["journal"].strip())
        if r.get("rewards", "").strip(): x["rw"] += 1
    cache = {}
    def parse(d):
        if d in cache: return cache[d]
        p = os.path.join(a.logic, d + ".D")
        if not os.path.isfile(p): p = os.path.join(a.logic, d + ".d")
        B = None
        if os.path.isfile(p):
            B = collections.OrderedDict(); cur = None; nm = None
            for ln in open(p, encoding="utf-8", errors="replace"):
                if re.match(r"IF\b", ln): cur = []; nm = None
                if cur is None: continue
                m = re.search(r"THEN BEGIN\s+(\S+)", ln)
                if m and nm is None: nm = m.group(1); B[nm] = cur
                cur.append(ln)
        cache[d] = B; return B
    def blk_skills(d, B, names):
        n = set()
        for nm in names:
            for ln in B.get(nm, []):
                for m in CS.finditer(ln): n.add((d, m.group(2).upper(), int(m.group(1))))
        return n
    def skd(x):
        n = set(); na = set()
        for d in x["dlgs"] | {os.path.splitext(r)[0] for r in x["res"]}:
            B = parse(d.upper())
            if B is None: continue
            allk = blk_skills(d.upper(), B, list(B))
            na |= allk
            if d.upper() in x["est"]:
                pred = collections.defaultdict(set)
                for nm, ls in B.items():
                    for ln in ls:
                        for m in re.finditer(r"GOTO\s+(\S+)", ln): pred[m.group(1)].add(nm)
                seen = set(x["est"][d.upper()]); fr = set(seen)
                for _ in range(a.depth):
                    fr = {p for t in fr for p in pred.get(t, ())} - seen; seen |= fr
                n |= blk_skills(d.upper(), B, seen)
            else: n |= allk
        return len(n), len(na)
    rows = []
    for v, x in q.items():
        alt = sum(1 for js in x["alt"].values() if len(js) >= 2)   # значения, до которых ведут записи журнала с РАЗНЫМИ id (разные способы решения) [H]
        sd, sda = skd(x)
        cls = "VARIED" if x["skills"] >= 2 else ("ALT" if alt >= 1 else ("SKILL-DLG" if sd >= 2 else "FEDEX?" if x["skills"] == 0 and len(x["res"] | x["dlgs"]) <= 3 and len(x["vals"]) <= 4 else "LINEAR"))
        pot = 2 * x["rw"] + x["jr"] + 0.5 * min(x["edges"], 20) - 3 * x["skills"]
        ch = (sorted(x["dlgs"]) or ["?"])[0][:2]
        rows.append([v, ch, len(x["res"] | x["dlgs"]), x["edges"], len(x["vals"]), x["skills"], x["jr"], x["rw"], len(x["wres"]), cls, round(pot, 1), ",".join(sorted(x["dlgs"])[:6]), sd, sda])
    rows.sort(key=lambda r: (r[9] in ("VARIED", "SKILL-DLG"), -r[10]))
    hdr = "quest;ch;dlgs;edges;vals;skills;journal;rewards;writers;class;potential;dialogs;skd;skd_all".split(";")
    with open(os.path.join(a.out, "quest_rank.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(hdr); w.writerows(rows)
    cnt = collections.Counter(r[9] for r in rows)
    L = ["# quest_rank: %d квестовых переменных; %s [H]" % (len(rows), ", ".join("%s=%d" % kv for kv in sorted(cnt.items()))),
         "", "Топ потенциала (не VARIED): квест | гл | диал | рёбер | знач | нав | жур | нагр | класс | pot", ""]
    for r in [r for r in rows if r[9] != "VARIED"][:a.top]:
        L.append("%s | %s | %d | %d | %d | %d | %d | %d | %s | %s" % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[9], r[10]) + (" | skd=%d/%d" % (r[12], r[13])))
    t = "\n".join(L); open(os.path.join(a.out, "quest_rank.md"), "w", encoding="utf-8").write(t[:3000]); print(t[:3000])
if __name__ == "__main__": main()
