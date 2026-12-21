#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rebuild_all.py - пересборка баз Atlas одной командой + манифест. Игру не меняет.
Собирает: atlas_bif (KEY + флаги ITM) -> atlas_ext (ITM/STO/ARE/CRE-имена) -> atlas_cre -> atlas_spl -> atlas_manifest.
Каждая база строится во временный файл; старая копируется в --backups, затем подменяется. Сбой шага = старая база остаётся.
НЕ пересобираются (legacy, берутся как есть): atlas.db (диалоги/граф) и atlas_links.db (связи); их возраст виден в манифесте.
Запуск (cmd):
  py repo\\scripts\\rebuild_all.py --game "C:\\Games\\Icewind Dale 2 (ReBuild)" --dir C:\\Games\\IWD2_Atlas_Tools --export C:\\Games\\IWD2_Atlas_Raw --spl-src <папка SPL> [--cre-src <папка CRE>] [--only bif,ext,cre,spl,bcs,dlg,manifest]
--cre-src по умолчанию берётся из meta.src действующей atlas_cre.db."""
import argparse, datetime, os, shutil, sqlite3, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--game", required=True); ap.add_argument("--dir", required=True); ap.add_argument("--export", required=True)
ap.add_argument("--cre-src", default=""); ap.add_argument("--spl-src", default="")
ap.add_argument("--backups", default=r"C:\Games\IWD2_Atlas_Backups"); ap.add_argument("--only", default="bif,ext,cre,spl,bcs,dlg,are,2da,ids,lua,manifest")
ap.add_argument("--report-dir", default=""); a = ap.parse_args()
only = set(a.only.split(",")); rep = a.report_dir or a.export
stamp = time.strftime("%Y%m%d_%H%M%S")
def db(n): return os.path.join(a.dir, n)
def run(title, args):
    print(f"[{title}] ...", flush=True); t = time.time()
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = (p.stdout.strip().splitlines() or [""])[-1]
    if p.returncode: sys.exit(f"СТОП [{title}]: код {p.returncode}\n{p.stderr[-800:]}")
    print(f"[{title}] ok за {time.time()-t:.0f} с: {tail}"); return p
def swap(name):
    new, old = db(name) + ".new", db(name)
    if not os.path.isfile(new): sys.exit(f"СТОП: {new} не создан")
    if os.path.isfile(old):
        os.makedirs(a.backups, exist_ok=True); shutil.copy2(old, os.path.join(a.backups, f"{name}.{stamp}.bak"))
    os.replace(new, old)
def cre_src():
    if a.cre_src: return a.cre_src
    c = None
    try:
        c = sqlite3.connect(db("atlas_cre.db"))
        try: return c.execute("select v from meta where k='src'").fetchone()[0]
        except Exception: return c.execute("select * from meta").fetchone()[-1]
    except Exception: sys.exit("СТОП: --cre-src не задан и не найден в meta atlas_cre.db")
    finally:
        if c: c.close()  # Windows: открытый дескриптор мешает os.replace
def fresh(name):
    f = db(name) + ".new"
    if os.path.isfile(f): os.remove(f)
    return f
if "bif" in only:
    run("key_index", [os.path.join(H, "us_key_index.py"), "--game", a.game, "--out", db("atlas_bif.db")])
    run("itm_flags", [os.path.join(H, "us_itm_flags.py"), "--game", a.game, "--db", db("atlas_bif.db")])
if "ext" in only:
    o = fresh("atlas_ext.db")
    run("ext", [os.path.join(H, "us_atlas_ext.py"), "--export", a.export, "--game", a.game, "--atlas", db("atlas.db"), "--db", o, "--report", os.path.join(rep, "us_atlas_ext.txt")]); swap("atlas_ext.db")
if "cre" in only:
    o = fresh("atlas_cre.db"); src = a.cre_src
    if not src:  # действующий слой BIF+override (override перекрывает BIF)
        src = os.path.join(a.export, "merged", "CRE")
        run("merge_cre", [os.path.join(H, "us_bif_extract.py"), "--game", a.game, "--type", "CRE", "--out", src])
    run("cre", [os.path.join(H, "atlas_build.py"), "build", "--src", src, "--out", o, "--ctx", os.path.join(a.game, "override")]); swap("atlas_cre.db")
if "spl" in only:
    spl_src = a.spl_src
    if not spl_src:  # действующий слой BIF+override в рабочую папку
        spl_src = os.path.join(a.export, "merged", "SPL")
        run("merge_spl", [os.path.join(H, "us_bif_extract.py"), "--game", a.game, "--type", "SPL", "--out", spl_src])
    o = fresh("atlas_spl.db")
    run("spl", [os.path.join(H, "atlas_spl.py"), "--src", spl_src, "--tlk", os.path.join(a.game, "dialog.tlk"), "--out", o]); swap("atlas_spl.db")
if "bcs" in only:
    o = fresh("atlas_bcs.db")
    run("bcs", [os.path.join(H, "us_bcs_parse.py"), "--game", a.game, "--out", o]); swap("atlas_bcs.db")
if "are" in only:
    o = fresh("atlas_are.db")
    run("are", [os.path.join(H, "us_are_parse.py"), "--game", a.game, "--out", o]); swap("atlas_are.db")
if "2da" in only:
    o = fresh("atlas_2da.db")
    run("2da", [os.path.join(H, "us_2da_parse.py"), "--game", a.game, "--out", o]); swap("atlas_2da.db")
if "ids" in only:
    o = fresh("atlas_ids.db")
    run("ids", [os.path.join(H, "us_ids_parse.py"), "--game", a.game, "--out", o]); swap("atlas_ids.db")
if "lua" in only:
    o = fresh("atlas_lua.db")
    run("lua", [os.path.join(H, "us_lua_index.py"), "--game", a.game, "--out", o]); swap("atlas_lua.db")
if "dlg" in only:
    o = fresh("atlas_dlg.db")
    run("dlg", [os.path.join(H, "us_dlg_parse.py"), "--game", a.game, "--out", o]); swap("atlas_dlg.db")
if "manifest" in only:
    run("manifest", [os.path.join(H, "us_manifest.py"), "--game", a.game, "--dir", a.dir])
print("\nГотово. Проверка: py repo\\scripts\\ctx.py --dir %s manifest" % a.dir)
