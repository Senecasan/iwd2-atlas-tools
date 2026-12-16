#!/usr/bin/env python3
# 62_data_model.py: генерирует IWD2EE_DATA_MODEL.md из реальной схемы atlas.db и atlas_links.db (только чтение).
# Для каждой таблицы: столбцы, число строк, пример строки, назначение (из словаря ниже, если известно), признаки происхождения (layer/source/hash).
#   py 62_data_model.py --db "C:\Games\IWD2_Atlas_Tools\atlas.db" --links "C:\Games\IWD2_Atlas_Tools\atlas_links.db" --out IWD2EE_DATA_MODEL.md
import argparse, re, sqlite3, datetime
ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--links", required=True); ap.add_argument("--out", default="IWD2EE_DATA_MODEL.md")
a = ap.parse_args()
PURPOSE = {
 "link_dlg_var": "диалог ↔ переменная: где диалог читает (условие) или пишет (действие) переменную; place = состояние/реплика",
 "link_dlg_effect": "эффекты реплик диалога по видам (xp_var, item_create, gold_take, join, leave, spawn, ea_change, ...)",
 "link_dlg_journal": "диалог → запись журнала (strref)",
 "link_dlg_goto": "переходы между состояниями и диалогами (внутренние и внешние)",
 "link_script": "скрипты BAF/BCS: число блоков и служебные поля",
 "link_script_var": "скрипт ↔ переменная (чтение/запись)",
 "link_script_effect": "действия скриптов по видам (аналог link_dlg_effect)",
 "link_script_ref": "ссылки скрипта на другие ресурсы",
 "link_script_area": "какой скрипт какой области принадлежит",
 "link_var_usage": "единая карта чтения и записи переменных: диалоги, скрипты и писатели движка (src_type cre/are_actor); ключ без области видимости",
 "link_var_registry": "реестр переменных: статус (ok, orphan_reader, typo_candidate, ...), число читателей и писателей",
 "link_cre": "CRE V2.2: диалог, скрипты, death1=имя скрипта (0x394), death2=death variable (0x2AA), death3=kill variables (0x2CA), f_dead (0x29D), f_kill (0x29E)",
 "link_cre_item": "предметы CRE по слотам",
 "link_cre_embedded": "CRE, встроенные в ARE (в текущей сборке 0)",
 "link_are_actor": "актёры ARE V9.1: имя актёра (перезаписывает имя скрипта), CRE, диалог и скрипты-перекрытия",
 "link_dlg_place": "эффективный диалог по месту: актёр ARE (приоритет) или CRE",
 "dlg_dialogs": "реестр диалогов (атлас)", "dlg_transitions": "реплики диалога, условия, действия, журнал (атлас)",
 "creatures_stats": "статистика существ из CRE (hp, ac, xp)", "are_actors": "актёры ARE (атлас)", "are_regions": "регионы и переходы ARE (атлас)",
 "locations": "области: код, скрипт, тип (атлас)",
}
PROV = re.compile(r"(layer|source|hash|sha|export|version|snapshot)", re.I)
def dump(path, label, out):
    c = sqlite3.connect("file:%s?mode=ro" % path.replace("\\", "/"), uri=True)
    tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")]
    out.append("\n## %s (`%s`), таблиц: %d\n" % (label, path.split("\\")[-1].split("/")[-1], len(tabs)))
    out.append("| Таблица | Строк | Столбцы | Происхождение | Назначение |\n|---|---|---|---|---|")
    det = []
    for t in tabs:
        cols = [(r[1], r[2]) for r in c.execute("pragma table_info('%s')" % t)]
        try: n = c.execute("select count(*) from '%s'" % t).fetchone()[0]
        except Exception: n = "?"
        prov = ", ".join(x for x, _ in cols if PROV.search(x)) or "нет"
        out.append("| `%s` | %s | %s | %s | %s |" % (t, n, ", ".join(x for x, _ in cols)[:140], prov, PURPOSE.get(t, "—")))
        try: smp = c.execute("select * from '%s' limit 1" % t).fetchone()
        except Exception: smp = None
        det.append((t, cols, smp))
    out.append("\n### Примеры строк (%s)\n" % label)
    for t, cols, smp in det:
        if smp:
            out.append("- `%s`: %s" % (t, "; ".join("%s=%s" % (cn, str(v)[:40].replace("|", "/")) for (cn, _), v in zip(cols, smp))[:300]))
    return c, tabs
out = ["# IWD2EE Data Model (сгенерировано %s)\n" % datetime.date.today(),
       "Метки: [F] берётся из реальной схемы баз. Колонка «Происхождение» показывает столбцы со словами layer/source/hash/version; «нет» = факт без слоя, хеша и версии экспорта.\n"]
c1, t1 = dump(a.db, "Atlas (источник)", out)
c2, t2 = dump(a.links, "Связи (производные)", out)
out.append("\n## Связи между таблицами (ключи по соглашению имён)\n")
out.append("- Диалог: `dlg_dialogs.dlg` = `link_dlg_*.dlg` = `link_dlg_place.dlg`; привязка к месту: `link_dlg_place` (актёр ARE перекрывает диалог CRE).")
out.append("- Переменная: `link_var_usage.var` (верхний регистр, без области) = `link_var_registry.var`; писатели движка: `link_cre` + `link_are_actor`.")
out.append("- CRE: `link_cre.resref` = `link_are_actor.cre` = `link_cre_item.cre`.")
if "link_var_registry" in t2:
    out.append("\n## Статусы реестра переменных\n")
    for st, n in c2.execute("select status,count(*) from link_var_registry group by 1 order by 2 desc"):
        out.append("- %s: %d" % (st, n))
out.append("\n## Известные пробелы модели [F по схеме / I]\n")
out.append("- Нет области видимости переменных (GLOBAL/LOCALS/MYAREA/код области) в ключе `link_var_usage`.")
out.append("- Нет слоя ресурса (BIF/override), хеша и версии экспорта в таблицах связей.")
out.append("- Нет слоя «квесты» (этапы, цели, исходы), модели времени и меток достоверности по отдельным связям.")
open(a.out, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("записано:", a.out, "| таблиц источника %d, связей %d" % (len(t1), len(t2)))
