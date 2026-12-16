#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_all.py v0.1 — один запуск всего конвейера (веха M1 плана v2): предпроверка, домены, индекс/автоправила, валидатор, привязка, отчёт.
Запуск (cmd, из папки со скриптами):  py run_all.py            (пути в config.json рядом; при первом запуске создаётся)
Результат: <out>\\report.md (<= 3 КБ) — его и присылать. При системной ошибке — остановка с одной понятной строкой."""
import csv, glob, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, "config.json")
DEFAULT = {"dlg": r"C:\Games\IWD2_Atlas_Raw\spec_export\2_logic", "unbound": os.path.join(HERE, "unbound.txt"),
           "out": os.path.join(HERE, "out_run"), "manual_assume": os.path.join(HERE, "assumptions.json"), "workers": 4, "timeout": 60, "use_auto": True}

def die(msg):
    print("СТОП: " + msg); sys.exit(1)

def run(args, log):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=HERE)
    open(log, "w", encoding="utf-8").write(p.stdout + "\n" + p.stderr)
    return p

def main():
    if not os.path.exists(CFG):
        json.dump(DEFAULT, open(CFG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("создан config.json с путями по умолчанию; проверьте и запустите снова"); return
    c = json.load(open(CFG, encoding="utf-8")); out = c["out"]; os.makedirs(out, exist_ok=True)
    # --- предпроверка
    if not os.path.isdir(c["dlg"]): die("нет папки dlg: %s" % c["dlg"])
    nd = len(glob.glob(os.path.join(c["dlg"], "**", "*.D"), recursive=True)) + len(glob.glob(os.path.join(c["dlg"], "**", "*.d"), recursive=True))
    if os.name == "nt":
        nd = len({p.lower() for p in glob.glob(os.path.join(c["dlg"], "**", "*.d"), recursive=True)})
    if nd == 0: die("в %s нет *.D (путь неверен?)" % c["dlg"])
    for f in ("80_dlg_validate.py", "81_var_domains.py", "83_dlg_bound_filter.py", "84_quest_edges.py", "dlg_sim.py"):
        if not os.path.exists(os.path.join(HERE, f)): die("нет файла скрипта " + f)
    print("D-файлов: %d; out: %s" % (nd, out))
    rep = ["# report (%s)" % time.strftime("%Y-%m-%d %H:%M"), "D-файлов: %d" % nd]
    # --- 81 домены
    vd = os.path.join(out, "vd"); p = run(["81_var_domains.py", c["dlg"], "--out", vd], os.path.join(out, "log_81.txt"))
    dom = os.path.join(vd, "var_domains.json")
    if p.returncode or not os.path.isfile(dom) or os.path.getsize(dom) < 10: die("81_var_domains не создал %s (см. log_81.txt)" % dom)
    rep.append("81: " + (p.stdout.strip().splitlines() or [""])[0])
    # --- 84 индекс
    p = run(["84_quest_edges.py", c["dlg"], "--out", os.path.join(out, "q84")], os.path.join(out, "log_84.txt"))
    if p.returncode: die("84_quest_edges упал (см. log_84.txt)")
    rep += [x for x in p.stdout.strip().splitlines()[1:4]]
    # --- слияние правил: ручные важнее автоматических
    man = json.load(open(c["manual_assume"], encoding="utf-8")) if os.path.isfile(c["manual_assume"]) else {}
    auto = json.load(open(os.path.join(out, "q84", "assumptions_auto.json"), encoding="utf-8"))
    merged = {k: sorted(set(man.get(k, []) + auto.get(k, []))) for k in set(man) | set(auto)}
    if not c.get("use_auto", True): merged = man
    mp = os.path.join(out, "assumptions_merged.json"); json.dump(merged, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rep.append("правила: ручных %d диалогов, авто %d (use_auto=%s), в прогоне %d" % (len(man), len(auto), c.get("use_auto", True), len(merged)))
    # --- 80 валидатор: база (только ручные правила) и авто; авто принимается по диалогам, где не ухудшило результат
    def val(tag, assume_path):
        o = os.path.join(out, tag)
        run(["80_dlg_validate.py", c["dlg"], "--out", o, "--workers", str(c["workers"]), "--timeout", str(c["timeout"]),
             "--domains", dom, "--assume-file", assume_path], os.path.join(out, "log_80_%s.txt" % tag))
        if not os.path.isfile(os.path.join(o, "val_dlg_findings.csv")): die("80_dlg_validate (%s) не создал результат (см. log_80_%s.txt)" % (tag, tag))
        rows = list(csv.DictReader(open(os.path.join(o, "val_dlg_findings.csv"), encoding="utf-8-sig"), delimiter=";"))
        runs = {r["dlg"]: r for r in csv.DictReader(open(os.path.join(o, "val_dlg_runs.csv"), encoding="utf-8-sig"), delimiter=";")}
        return rows, runs
    mpb = os.path.join(out, "assumptions_manual.json"); json.dump(man, open(mpb, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    brow, bruns = val("val_base", mpb)
    errs = [d for d, r in bruns.items() if r["status"] == "error"]
    if len(errs) >= 0.5 * nd: die("валидатор: ошибка в %d диалогах, пример: %s %s" % (len(errs), errs[0], bruns[errs[0]]["detail"][:100]))
    vo = os.path.join(out, "val"); os.makedirs(vo, exist_ok=True)
    if c.get("use_auto", True):
        arow, aruns = val("val_auto", mp)
        bybase, byauto = {}, {}
        for r in brow: bybase.setdefault(r["dlg"], []).append(r)
        for r in arow: byauto.setdefault(r["dlg"], []).append(r)
        unsafe = []
        for dl, br in bruns.items():
            ar = aruns.get(dl); bk = {(x["kind"], x["state"], x["idx"]) for x in bybase.get(dl, []) if x["kind"] != "dead_end"}
            ak = {(x["kind"], x["state"], x["idx"]) for x in byauto.get(dl, []) if x["kind"] != "dead_end"}
            degraded = ar is None or (ar["status"] in ("error", "timeout") and br["status"] not in ("error", "timeout"))
            if degraded or (ak - bk):
                unsafe.append(dl)
        pick = {dl: (bybase if dl in unsafe else byauto) for dl in bruns}
        rows = [x for dl, src in pick.items() for x in src.get(dl, [])]
        runs = {dl: (bruns[dl] if dl in unsafe else aruns.get(dl, bruns[dl])) for dl in bruns}
        safe_rules = {k: (man.get(k, []) if k in unsafe else v) for k, v in merged.items()}
        json.dump(safe_rules, open(os.path.join(out, "assumptions_safe.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        with open(os.path.join(out, "blind_candidates.csv"), "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";"); w.writerow(["dlg", "auto_rule", "note"])
            for dl in sorted(unsafe):
                for rl in auto.get(dl, []): w.writerow([dl, rl, "авто-правило даёт новые never_shown/unreachable или сбой: вероятен слепой писатель (CRE/ARE/движок/Lua/BIF-скрипт) [H]"])
        rep.append("авто-правила приняты в %d диалогах, отклонены в %d (в blind_candidates.csv): %s" % (len(bruns) - len(unsafe), len(unsafe), ", ".join(sorted(unsafe)[:15])))
    else:
        rows, runs = brow, bruns
    cols = ["dlg", "kind", "state", "idx", "reply", "say", "detail"]
    fnd = os.path.join(vo, "val_dlg_findings.csv")
    with open(fnd, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";"); w.writerow(cols); [w.writerow([x.get(k, "") for k in cols]) for x in rows]
    from collections import Counter
    rep.append("80: статусы " + str(dict(Counter(r["status"] for r in runs.values()))))
    rep.append("находки: " + str(dict(Counter(x["kind"] for x in rows))))
    # --- 83 привязка
    bound_lines = []
    if os.path.isfile(c["unbound"]):
        p = run(["83_dlg_bound_filter.py", fnd, c["unbound"], "--out", os.path.join(vo, "val_dlg_findings_bound.csv")], os.path.join(out, "log_83.txt"))
        bound_lines = [x for x in p.stdout.splitlines() if x.startswith("dead_end")]
    else:
        rep.append("83 пропущен: нет %s" % c["unbound"])
    rep += bound_lines
    # --- сравнение с прошлым прогоном
    keyf = lambda r: "%s|%s|%s|%s" % (r["dlg"], r["kind"], r["state"], r["idx"])
    rows = list(csv.DictReader(open(fnd, encoding="utf-8-sig"), delimiter=";"))
    cur = {keyf(r) for r in rows}
    prevp = os.path.join(out, "prev_findings.txt")
    if os.path.isfile(prevp):
        prev = set(open(prevp, encoding="utf-8").read().split("\n")) - {""}
        gone = sorted(x for x in prev - cur if "|dead_end|" in x); new = sorted(x for x in cur - prev if "|dead_end|" in x)
        rep.append("dead_end: закрыто %d (%s)%s; новых %d (%s)" % (len(gone), ", ".join(g.split("|")[0] + " s" + g.split("|")[2] for g in gone[:12]), "" if len(gone) <= 12 else "...", len(new), ", ".join(g.split("|")[0] + " s" + g.split("|")[2] for g in new[:12])))
        rep.append("всего находок: было %d, стало %d" % (len(prev), len(cur)))
    open(prevp, "w", encoding="utf-8").write("\n".join(sorted(cur)))
    dd = {}
    for r in rows:
        if r["kind"] == "dead_end": dd.setdefault(r["dlg"], []).append(r["state"])
    rep.append("dead_end по диалогам: " + "; ".join("%s s%s" % (k, ",".join(v)) for k, v in sorted(dd.items())))
    text = "\n".join(rep)[:3000]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write(text + "\n")
    try:
        import importlib.util as _u
        _sp = _u.spec_from_file_location("need85", os.path.join(os.path.dirname(os.path.abspath(__file__)), "85_need_export.py"))
        _m = _u.module_from_spec(_sp); _sp.loader.exec_module(_m)
        import sys as _s; _a = _s.argv; _s.argv = ["85", "--out", out]
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): _m.main()
        _s.argv = _a
    except Exception as e:
        print("85_need_export: пропущен (%s)" % e)
    try:
        _sp = _u.spec_from_file_location("rank90", os.path.join(os.path.dirname(os.path.abspath(__file__)), "90_quest_rank.py"))
        _m = _u.module_from_spec(_sp); _sp.loader.exec_module(_m)
        _a = _s.argv; _s.argv = ["90", "--out", out]
        with contextlib.redirect_stdout(io.StringIO()): _m.main()
        _s.argv = _a
    except Exception as e:
        print("90_quest_rank: пропущен (%s)" % e)
    print(text); print("\nПришлите: %s, %s и %s" % (os.path.join(out, "report.md"), os.path.join(out, "need_export.txt"), os.path.join(out, "quest_rank.md")))

if __name__ == "__main__":
    main()
