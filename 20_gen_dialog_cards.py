# -*- coding: utf-8 -*-
"""20_gen_dialog_cards.py — карточки диалогов из dlg_deep_report.json + dlg_deep_meta.json (после 19).
Условия/действия выводятся полностью (без обрезки). Запуск: py 20_gen_dialog_cards.py [REPORTS_DIR] [OUT_DIR]"""
import os, sys, json, re

REPORTS = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Tools\reports"
OUT = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Dialogs"
os.makedirs(OUT, exist_ok=True)


def load(name):
    p = os.path.join(REPORTS, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def one(s):
    return re.sub(r'\s+', ' ', s or '').strip()


def vis(s):
    """управляющие символы -> видимые значки U+2400.. (\x0b -> ␋)"""
    return "".join(chr(0x2400 + ord(c)) if ord(c) < 32 else c for c in s)


def code(s):
    """многострочное условие/действие -> блок кода с отступом в списке"""
    return "\n".join("      " + l for l in ["```"] + s.split("\n") + ["```"])


def main():
    deep, meta, cre = load('dlg_deep_report.json'), load('dlg_deep_meta.json'), load('cre_names_dialogs_report.json')
    if not deep:
        print("Ошибка: dlg_deep_report.json не найден — сначала 19_parse_dlg_deep.py"); sys.exit(1)
    npcs = {}
    for c, info in cre.items():
        d = (info.get('dialog') or '').upper()
        if d:
            npcs.setdefault(d, []).append(c)
    n = 0
    for dlg, states in deep.items():
        m = meta.get(dlg, {})
        who = npcs.get(dlg, [])
        title = (cre.get(who[0], {}).get('name') if who else None) or dlg
        md = [f"# 📜 Диалог: {title} (`{dlg}`)", ""]
        md.append(f"**Слой:** {m.get('layer', '?')} (`{m.get('source', '')}`) · состояний {m.get('states')}, переходов {m.get('transitions')}, "
                  f"реплик игрока {m.get('replies')}, записей журнала {m.get('journals')}")
        if who:
            md.append(f"**NPC (CRE с этим диалогом):** " + ", ".join(f"`{c}`" for c in who[:8]) + (" …" if len(who) > 8 else ""))
        md.append("")
        vars_ = m.get('vars', {})
        if vars_:
            md.append("## Переменные")
            md.append("| Переменная | Область | Читает | Пишет |\n|---|---|---|---|")
            for v, d in sorted(vars_.items()):
                md.append(f"| `{vis(v)}` | {d['scope']} | {', '.join(d['reads']) or '—'} | {', '.join(d['writes']) or '—'} |")
            md.append("")
        md.append("## Состояния")
        for st in states:
            sid = st['state']
            head = f"### Состояние {sid}"
            if st.get('weight') is not None:
                head += f" · WEIGHT {st['weight']}"
            md.append(head)
            if st.get('from'):
                md.append(f"*Входы (состояние.переход):* {st['from']}")
            if st.get('trigger'):
                md.append("**Условие показа состояния:**\n```\n" + st['trigger'] + "\n```")
            md.append(f"> **NPC** (#{st.get('npc_strref')}): *{one(st['npc_text']) or '(текста нет)'}*")
            md.append("")
            for i, t in enumerate(st['replies']):
                tg = t.get('target') or {}
                if tg.get('type') == 'goto':
                    to = f"→ состояние {tg['state']}"
                elif tg.get('type') == 'extern':
                    to = f"→ [{tg['dlg']}]({tg['dlg']}.md), состояние {tg['state']}"
                elif tg.get('type') == 'exit':
                    to = "→ конец диалога"
                else:
                    to = "→ ?"
                if t['reply_strref'] is not None:
                    line = f"{i}. **Реплика** (#{t['reply_strref']}): *«{one(t['player_text'])}»* {to}"
                else:
                    line = f"{i}. *(автопереход)* {to}"
                md.append(line)
                if t['condition']:
                    md.append("   - условие:\n" + code(t['condition']))
                if t['action']:
                    md.append("   - действия:\n" + code(t['action']))
                if t.get('journal'):
                    j = t['journal']
                    md.append(f"   - {j['kind']} (#{j['strref']}): *{one(j['text'])}*")
            md.append("")
        with open(os.path.join(OUT, f"{dlg}.md"), 'w', encoding='utf-8') as f:
            f.write("\n".join(md))
        n += 1
    print(f"Готово! Карточек диалогов: {n}")


if __name__ == "__main__":
    main()
