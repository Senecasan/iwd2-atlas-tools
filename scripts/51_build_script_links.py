#!/usr/bin/env python3
# 51_build_script_links.py: разбор BAF (текст декомпиляции BCS) в таблицы связей + единая таблица использования переменных.
# Дописывает таблицы в atlas_links.db (созданный 50_build_links.py). atlas.db открывается только на чтение.
# Запуск:
#   py 51_build_script_links.py --export "C:\Games\IWD2_Atlas_Raw" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" --db "C:\Games\IWD2_Atlas_Tools\atlas.db" > scripts_report.txt
import argparse, collections, hashlib, os, re, sqlite3

ap = argparse.ArgumentParser()
ap.add_argument("--export", required=True)
ap.add_argument("--links", required=True)
ap.add_argument("--db", default="")
a = ap.parse_args()

dst = sqlite3.connect(a.links)
dst.executescript("""
drop table if exists link_script; drop table if exists link_script_var; drop table if exists link_script_effect;
drop table if exists link_script_ref; drop table if exists link_script_area; drop table if exists link_var_usage;
create table link_script(resref text, path text, copies int, n_blocks int);
create table link_script_var(script text, block int, kind text, fn text, var text, var_raw text, scope text, access text);
create table link_script_effect(script text, block int, kind text, fn text, arg1 text, arg2 text, arg3 text);
create table link_script_ref(script text, block int, kind text, fn text, arg1 text);
create table link_script_area(script text, area text);
create table link_var_usage(var text, src_type text, src text, access text, fn text, n int);
create index i_sv on link_script_var(var); create index i_se on link_script_effect(kind, arg1);
""")

# 1. файлы BAF: рекурсивно; копии одного resref сравниваются по хешу
files = collections.defaultdict(list)
for root, _, fs in os.walk(a.export):
    for f in fs:
        if f.lower().endswith(".baf"):
            files[os.path.splitext(f)[0].upper()].append(os.path.join(root, f))
conflicts = []
chosen = {}
for res, paths in files.items():
    hs = {}
    for p in paths:
        with open(p, "rb") as fh:
            hs.setdefault(hashlib.md5(fh.read()).hexdigest(), []).append(p)
    if len(hs) > 1:
        conflicts.append((res, [v[0] for v in hs.values()]))
    # при расхождении берётся путь с «override» (слой override перекрывает BIF), иначе первый
    pick = sorted(paths, key=lambda p: (0 if "override" in p.lower() else 1, len(p)))[0]
    chosen[res] = (pick, len(paths))
print("уникальных BAF:", len(chosen), "; resref с копиями разного содержимого:", len(conflicts))
for res, ps in conflicts[:15]:
    print("  расхождение", res, "|", " | ".join(os.path.relpath(p, a.export) for p in ps))

# 2. разбор
call_re = re.compile(r"\b([A-Za-z_]\w*)\(")

def split_args(s):
    out, depth, cur, q = [], 0, "", False
    for ch in s:
        if ch == '"':
            q = not q
        if not q:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                out.append(cur.strip()); cur = ""; continue
        cur += ch
    out.append(cur.strip())
    return out

def calls(text):
    for m in call_re.finditer(text):
        i, depth, q, j = m.end(), 1, False, m.end()
        while j < len(text) and depth:
            ch = text[j]
            if ch == '"':
                q = not q
            elif not q:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
            j += 1
        yield m.group(1), split_args(text[i:j - 1])

WRITE = {"setglobal", "incrementglobal", "setglobaltimer", "setglobaltimerrandom", "bitglobal", "setglobalrandom",
         "setglobaltimeronce", "startrandomtimer", "setcreaturearealflag"}
VARFN = re.compile(r"global|timer", re.I)
KIND = {
    "addxpvar": "xp_var", "addexperienceparty": "xp_party", "addexperiencepartycr": "xp_party",
    "giveitemcreate": "item_create", "giveitem": "item_give", "takepartyitem": "item_take", "takepartyitemnum": "item_take",
    "takepartygold": "gold_take", "givepartygold": "gold_give", "destroyitem": "item_destroy", "startstore": "store",
    "createcreature": "spawn", "createcreatureobject": "spawn", "createcreatureobjectoffscreen": "spawn",
    "startcutscene": "cutscene", "startcutscenewithid": "cutscene", "triggeractivation": "trigger_act",
    "startdialogue": "dialog_start", "startdialoguenoset": "dialog_start", "dialogue": "dialog_start",
    "setdialog": "dialog_set", "moveToarea".lower(): "area_move", "moveglobal": "area_move", "joinparty": "join",
    "leaveparty": "leave", "destroyself": "destroy_self", "enemy": "ea_change", "ally": "ea_change", "changeenemyally": "ea_change",
    "iex_lua": "lua", "ieex_lua": "lua", "changestat": "stat", "unlock": "door", "opendoor": "door", "closedoor": "door",
    "escapearea": "escape", "addjournalentry": "journal",
}
REF = {"dead": "dead_check", "exists": "exists_check"}

nblocks = {}
for res, (path, copies) in chosen.items():
    with open(path, "r", encoding="cp1251", errors="replace") as fh:
        lines = [l.rstrip("\n") for l in fh]
    block, part, buf_c, buf_a = 0, None, [], []

    def flush(block, cond_lines, act_lines):
        for kind, ls in (("cond", cond_lines), ("action", act_lines)):
            text = "\n".join(ls)
            for fn, args in calls(text):
                fl = fn.lower()
                if VARFN.search(fn) and len(args) >= 2 and args[0].startswith('"'):
                    raw = args[0].strip('"')
                    dst.execute("insert into link_script_var values(?,?,?,?,?,?,?,?)",
                                (res, block, kind, fn, raw.strip().upper(), raw, args[1].strip('"').upper(),
                                 "write" if (fl in WRITE) else "read"))
                if fl in REF and args and args[0].startswith('"'):
                    dst.execute("insert into link_script_ref values(?,?,?,?,?)", (res, block, kind, fn, args[0].strip('"')))
                k = KIND.get(fl)
                if k and kind == "action":
                    ar = (args + ["", "", ""])[:3]
                    dst.execute("insert into link_script_effect values(?,?,?,?,?,?,?)",
                                (res, block, k, fn, ar[0].strip('"'), ar[1].strip('"'), ar[2].strip('"')))
    for ln in lines:
        s = ln.strip()
        if s == "IF":
            part, buf_c, buf_a = "c", [], []
        elif s == "THEN" and part == "c":
            part = "a"
        elif s == "END" and part == "a":
            flush(block, buf_c, buf_a); block += 1; part = None
        elif part == "c":
            buf_c.append(s)
        elif part == "a" and not s.startswith("RESPONSE"):
            buf_a.append(s)
    nblocks[res] = block
    dst.execute("insert into link_script values(?,?,?,?)", (res, path, copies, block))

# 3. скрипты областей
if a.db:
    src = sqlite3.connect("file:%s?mode=ro" % a.db.replace("\\", "/"), uri=True)
    for ac, sc in src.execute("select area_code, area_script from locations where area_script is not null and area_script<>''"):
        dst.execute("insert into link_script_area values(?,?)", (str(sc).upper(), str(ac).upper()))
    src.close()

# 4. единая таблица использования переменных: диалоги + скрипты
dst.executescript("""
insert into link_var_usage select var, 'dlg', dlg, access, fn, count(*) from link_dlg_var group by var, dlg, access, fn;
insert into link_var_usage select var, 'script', script, access, fn, count(*) from link_script_var group by var, script, access, fn;
""")
dst.commit()

print("\nбаз BAF: блоков всего", sum(nblocks.values()), "; пустых файлов:", sum(1 for v in nblocks.values() if v == 0))
print("link_script_var:", dst.execute("select count(*) from link_script_var").fetchone()[0])
print("link_script_effect по видам:", dict(dst.execute("select kind,count(*) from link_script_effect group by 1 order by 2 desc").fetchall()))
print("скриптов областей:", dst.execute("select count(*) from link_script_area").fetchone()[0])

vs = dst.execute("""select var,
  sum(case when access='write' then n else 0 end), sum(case when access='read' then n else 0 end),
  count(distinct case when access='write' then src end), count(distinct case when access='read' then src end)
  from link_var_usage group by var""").fetchall()
print("\nпеременных всего (диалоги+скрипты):", len(vs))
no_w = [r for r in vs if r[1] == 0 and r[2] > 0]
no_r = [r for r in vs if r[2] == 0 and r[1] > 0]
print("читаются, но нигде не пишутся (скрипты и диалоги):", len(no_w))
print("  топ-40 по числу читателей:", ", ".join(r[0] for r in sorted(no_w, key=lambda r: -r[4])[:40]))
print("пишутся, но нигде не читаются:", len(no_r))
print("  топ-25:", ", ".join(r[0] for r in sorted(no_r, key=lambda r: -r[3])[:25]))
print("\nпеременные с пробелом/мусором в имени (в скриптах):",
      [r[0] for r in dst.execute("select distinct var_raw from link_script_var where var_raw<>trim(var_raw)").fetchall()][:20])

print("\nпроверочные переменные: писатели | читатели")
for v in ("DOCK_GOBLIN_QUEST", "1000_CLEAN_UP", "BROGAN_LEAVE", "BROGAN_QUEST", "BLACK_GEOFFREY_DEAD", "TARGOS_PHASE", "KB_NO_QUESTION", "VEIRA_QUEST"):
    w = [r[0] + ":" + r[1] for r in dst.execute("select distinct src_type, src from link_var_usage where var=? and access='write' limit 8", (v,))]
    rd = dst.execute("select count(distinct src) from link_var_usage where var=? and access='read'", (v,)).fetchone()[0]
    print(" ", v, "| писатели:", w, "| читателей:", rd)
dst.close()
