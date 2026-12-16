# -*- coding: utf-8 -*-
"""14_gen_quests_index.py — индекс переменных диалогов (после 19). Вместо «квестов» — честное название:
переменная, область, кто пишет (SetGlobal и т.п.), кто читает (Global и т.п.), ссылки на карточки диалогов.
Файл остаётся Quests/Quests.md. Запуск: py 14_gen_quests_index.py [REPORTS_DIR] [OUT_DIR]"""
import os, sys, json

REP = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\reports"
OUT = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Quests"
os.makedirs(OUT, exist_ok=True)
meta = json.load(open(os.path.join(REP, 'dlg_deep_meta.json'), encoding='utf-8'))

idx = {}
for dlg, m in meta.items():
    for v, d in m.get('vars', {}).items():
        e = idx.setdefault(v, {'scope': set(), 'w': {}, 'r': {}})
        e['scope'].add(d['scope'])
        if d['writes']: e['w'][dlg] = len(d['writes'])
        if d['reads']: e['r'][dlg] = len(d['reads'])

def links(dd):
    return ", ".join(f"[`{k}`](../Dialogs/{k}.md)" + (f"×{n}" if n > 1 else "") for k, n in sorted(dd.items())) or "—"

md = ["# 🔣 Индекс переменных диалогов",
      "",
      "Переменные из условий и действий `.D` (после 19). Это **все** переменные, а не только квестовые: отличить квестовую "
      "от служебной по имени нельзя [I]. «Пишет» = SetGlobal/Increment*/SetGlobalTimer*/BitGlobal, «читает» = Global*/BitCheck* [H: список функций].",
      "",
      f"Всего: {len(idx)}. Только пишутся: {sum(1 for e in idx.values() if e['w'] and not e['r'])}; только читаются: {sum(1 for e in idx.values() if e['r'] and not e['w'])} "
      "(читаются, но не пишутся в диалогах — значит ставятся скриптами/CRE/ARE, это кандидаты на проверку [H]).",
      "⚠ — имя содержит управляющий символ (␋ = \\x0b), пробел или кавычку/апостроф. Для `12Heard_␋Nature` это подтверждено по `12NOLAN.D` (cmd показал ♂ = байт 0x0B) [F]: опечатка в данных игры, а не артефакт парсера. Проверить по самому `.D` (`findstr`).",
      "",
      "| Переменная | Область | Пишет | Читает |", "|---|---|---|---|"]
def shown(v):
    bad = v != v.strip() or any(ord(ch) < 32 or ch in "'\"" for ch in v) or " " in v
    vis = "".join(chr(0x2400 + ord(c)) if ord(c) < 32 else c for c in v)
    return vis + (" ⚠" if bad else ""), bad

nbad = 0
for v in sorted(idx, key=str.lower):
    e = idx[v]
    name, bad = shown(v)
    nbad += bad
    md.append(f"| `{name}` | {', '.join(sorted(e['scope']))} | {links(e['w'])} | {links(e['r'])} |")
import re
twins = {}
for v in idx:
    twins.setdefault(re.sub(r'[\x00-\x1f]', '', v), []).append(v)
twins = {k: vs for k, vs in twins.items() if len(vs) > 1}
if twins:
    md += ["", "## ⚠ Имена-двойники (отличаются только управляющими символами)", "",
           "Для движка это **разные** переменные. Если одну ставят, а читают другую — условие не сработает [H: нужно проверить по месту].", "",
           "| Базовое имя | Варианты (␋ = \\x0b) |", "|---|---|"]
    for k, vs in sorted(twins.items()):
        md.append(f"| `{k}` | " + ", ".join("`" + shown(v)[0].replace(" ⚠", "") + "`" for v in sorted(vs)) + " |")
open(os.path.join(OUT, 'Quests.md'), 'w', encoding='utf-8').write("\n".join(md))
print(f"Готово! Переменных: {len(idx)} -> {os.path.join(OUT, 'Quests.md')}")
