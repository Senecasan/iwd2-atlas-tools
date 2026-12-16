#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_iwd2_resources.py
Экспорт и разбор ресурсов IWD2 EE ReBuild.
"""

import os
import re
import csv
import json
import subprocess
from pathlib import Path

# --- НАСТРОЙКИ ---
GAME_DIR = Path(r"C:\Games\Icewind Dale 2 (ReBuild)")
NI_JAR = Path(r"C:\Users\Seneca\Desktop\NearInfinity.jar")
OUT_DIR = Path(r"C:\Games\exports")
JAVA = "java" 

# ВНИМАНИЕ: У стандартного NearInfinity НЕТ консольного режима (CLI) для экспорта.
# Поэтому мы ставим None. Скрипт напишет вам, какие файлы нужно экспортировать вручную.
NI_EXPORT_TEMPLATE = None

def run(cmd):
    print("RUN:", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)

def ni_export(res_type: str, resref: str, out_path: Path) -> bool:
    """res_type: SPL, ARE, CRE, BCS, DLG..."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if NI_EXPORT_TEMPLATE is None:
        print(f"[TODO] Экспортируйте вручную в NearInfinity: {res_type} {resref} -> {out_path}")
        return False
    
    cmd = [str(x).format(type=res_type, resref=resref, out=str(out_path))
           for x in NI_EXPORT_TEMPLATE]
    run(cmd)
    return True

def export_spl(resref="USREIGC") -> Path:
    out = OUT_DIR / f"{resref}.SPL.txt"
    ni_export("SPL", resref, out)
    return out

def export_are(resref: str) -> Path:
    out = OUT_DIR / f"{resref}.ARE.txt"
    ni_export("ARE", resref, out)
    return out

def export_cre(resref: str) -> Path:
    out = OUT_DIR / f"{resref}.CRE.txt"
    ni_export("CRE", resref, out)
    return out

def export_bcs(resref: str) -> Path:
    out = OUT_DIR / f"{resref}.BCS.txt"
    ni_export("BCS", resref, out)
    return out

def parse_are_actors(are_text_path: Path):
    """Разбор текстового экспорта ARE для поиска актёров."""
    text = are_text_path.read_text(encoding="utf-8", errors="replace")
    actors = []
    blocks = re.split(r"(?i)(?=\bActor\s+\d+\b|\bActor:\s*\d+)", text)
    for b in blocks:
        if not re.search(r"(?i)\bCRE\b", b):
            continue
        cre = re.search(r"(?i)\bCRE\s*[:=]\s*([A-Za-z0-9_]+)", b)
        x = re.search(r"(?i)\bX\s*[:=]\s*(-?\d+)", b)
        y = re.search(r"(?i)\bY\s*[:=]\s*(-?\d+)", b)
        scripts = re.findall(
            r"(?i)\b(Script|Override|Class|Race|General|Default|Specific|Combat|Movement|Special\d?)\s*[:=]\s*([A-Za-z0-9_]+)",
            b,
        )
        if cre:
            actors.append({
                "area": are_text_path.name.split(".")[0],
                "cre": cre.group(1),
                "x": int(x.group(1)) if x else None,
                "y": int(y.group(1)) if y else None,
                "scripts": scripts,
                "raw": b.strip()[:800],
            })
    return actors

def parse_cre_scripts(cre_text_path: Path):
    """Извлекает поля скриптов и Death Variable из текстового экспорта CRE."""
    text = cre_text_path.read_text(encoding="utf-8", errors="replace")
    fields = {}
    keys = [
        "Override script", "Class script", "Race script", "General script",
        "Default script", "Specific script", "Combat script", "Movement script",
        "Special1 script", "Special2 script", "Special3 script",
    ]
    for key in keys:
        m = re.search(rf"(?i){re.escape(key)}\s*[:=]\s*([A-Za-z0-9_]+)", text)
        if m:
            fields[key] = m.group(1)
    dv = re.search(r"(?i)Death\s*Variable\s*[:=]\s*([A-Za-z0-9_]+)", text)
    if dv:
        fields["Death Variable"] = dv.group(1)
    return fields

def grep_in_exports(pattern: str, folder: Path):
    """Ищет строку во всех .txt экспортах папки."""
    hits = []
    if not folder.exists():
        return hits
    for p in folder.glob("*.txt"):
        text = p.read_text(encoding="utf-8", errors="replace")
        for i, line in enumerate(text.splitlines(), 1):
            if pattern.lower() in line.lower():
                hits.append((p.name, i, line.strip()))
    return hits

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=== 1. Проверка USREIGC.SPL ===")
    export_spl("USREIGC")

    print("\n=== 2. Проверка ARE ===")
    are_paths = [export_are("AR1004"), export_are("AR1007")]

    print("\n=== 3. Проверка CRE ===")
    cre_path = export_cre("10BLACK")

    print("\n=== 4. Анализ актеров 10BLACK в ARE ===")
    all_actors = []
    for p in are_paths:
        if p.exists():
            all_actors.extend(parse_are_actors(p))

    geoffrey_actors = [a for a in all_actors if a["cre"].lower() == "10black"]
    print(f"Найдено актёров 10BLACK: {len(geoffrey_actors)}")
    for a in geoffrey_actors:
        print(f"  - Область: {a['area']}, Координаты: X={a['x']}, Y={a['y']}")

    print("\n=== 5. Анализ скриптов CRE 10BLACK ===")
    cre_scripts = {}
    if cre_path.exists():
        cre_scripts = parse_cre_scripts(cre_path)
        print("Скрипты, привязанные к 10BLACK.CRE:", cre_scripts)

    print("\n=== 6. Экспорт связанных скриптов ===")
    script_refs = set()
    for a in geoffrey_actors:
        for _, ref in a["scripts"]:
            if ref and ref.lower() not in ("none", "0"):
                script_refs.add(ref)
    for ref in cre_scripts.values():
        if ref and ref.lower() not in ("none", "0"):
            script_refs.add(ref)

    for ref in sorted(script_refs):
        export_bcs(ref)

    print("\n=== 7. Поиск 'Black_Geoffrey_Dead' в экспортах ===")
    hits = grep_in_exports("Black_Geoffrey_Dead", OUT_DIR)
    if hits:
        for h in hits:
            print(f"  {h[0]} (строка {h[1]}): {h[2]}")
    else:
        print("  Упоминаний не найдено (экспортируйте BCS/DLG вручную).")

    print("\n=== 8. Сохранение сводки ===")
    summary = {
        "actors_10BLACK": geoffrey_actors,
        "cre_10BLACK_scripts": cre_scripts,
        "exported_scripts": sorted(script_refs),
        "black_geoffrey_dead_hits": hits,
    }
    (OUT_DIR / "summary_10BLACK.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    with (OUT_DIR / "actors_10BLACK.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["area", "cre", "x", "y", "scripts"])
        for a in geoffrey_actors:
            w.writerow([
                a["area"], a["cre"], a["x"], a["y"],
                ";".join(f"{k}={v}" for k, v in a["scripts"]),
            ])

    print(f"\nГотово. Результаты сохранены в: {OUT_DIR}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        traceback.print_exc()
    print("\n=== Работа скрипта завершена. Нажмите Enter, чтобы закрыть окно. ===")
    input()