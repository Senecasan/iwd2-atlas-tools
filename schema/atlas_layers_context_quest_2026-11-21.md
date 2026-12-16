# Atlas: слои происхождения, области видимости, контекста и квестов (2026-11-21)
 
Метки: [F] из БД/файла, [V] проверено в игре, [I] вывод, [H] гипотеза, [?] неизвестно.
 
## Новые скрипты (запуск на Windows, `py`, в `C:\Games\IWD2_Atlas_Tools\scripts`)
| Скрипт | Что делает | Результат |
|---|---|---|
| 62_data_model.py | IWD2EE_DATA_MODEL.md по реальной схеме | 23 таблицы atlas.db, 16 таблиц atlas_links.db |
| 63_provenance.py | SHA1 ресурсов экспорта, снимки, конфликты | 38240 файлов; один конфликт (12NOLAN.D) [F] |
| 64_scope_provenance.py | link_var_scoped, link_var_scope_check, res_current, card_stamp, fact_labels | 5 расхождений областей из 3531 переменной [F] |
| 65_scope_blocks.py | блоки BAF / строки D для переменной с областями | см. finding_scope_mismatch_2026-11-21 |
| 66_game_layer.py | игровой слой по `// source :` в .d | 577 bif, 262 override; у BAF/BCS шапки нет [F] |
| 67_script_layer.py | слой скриптов: .bcs есть в override экспорта = override, иначе bif | правило на диалогах 838/839 (99.9%) [F]; скрипты bif 5324, override 3589 [I] |
| 70_context.py | Context Package по --area/--dlg, оценки resources/links/verified | пилот AR1000: 100% / 99% / 0% [F] |
| 71_impact.py | Impact Analysis по --var/--dlg | пилоты 10SWIFTH_DEAD, US_MALISON_SYNC, 10REIG |
| 72_quest.py | черновик карточки квеста по переменной-ядру | пилот Reig_Quest |
 
## Модель слоёв ресурса
- `res_registry.layer` = папка экспорта (root, override, spec_export/...), НЕ игровой слой [F].
- Игровой слой: для .d из шапки `// source :` (Override или data\DLG.bif); для скриптов по правилу наличия .bcs в override экспорта [I]. Таблица `res_game_layer`.
- Известный пробел: выгрузка override могла пропустить файл (12NOLAN.DLG: шапка Override, но .dlg нет в папке override экспорта) [F]; масштаб для скриптов неизвестен [?].
 
## Находки
- Область видимости: US_MALISON_SYNC (53DESAT2: читают GLOBAL, пишут LOCALS; 7 актёров в AR5300/AR5302), MARKEDGROUPTIMER/COUNTER (63PHAENC), SH_GUARDS_SLEEP (63GUARDS читает MYAREA, пишут GLOBAL), VILLAGERS_DEAD (безвредно) [F/H, см. finding_scope_mismatch_2026-11-21].
- 10SWIFTH_DEAD: опечатка читается тремя скриптами 1000THMV/1100THMV/1200THMV (по одному актёру в AR1000/AR1100/AR1200); писателей нет [F].
- 12NOLAN.D: BIF-версия содержит переменную `12Heard_♂Heal` (вероятно байт 0x0B), override исправляет на `12Heard_Heal`; других читателей нет [F, fc].
- AR1000: 57 актёров (30 групп), 9 диалогов (8 из BIF, 10REIG из override), 103 переменные, из них 24 только из общих скриптов; блокирующий статус один (10SWIFTH_DEAD) [F].
- Reig_Quest: ставит только 10REIG; значение 1 в 4 репликах (ветки по SubRace ELF_DROW), значение 2 в 3 репликах при наличии PartyHasItem 00POTN04 или USHFPN04 (потион мода US_), журнал 1476 (11.0), 1477 (значение 2), 1478 (16.0/16.1), 1479 (19.2); читают 10CRANDA, 10ELDGUL, 10HEDRON, 10MAGDR (AR1001), 10SCREED и скрипты 10JON0/10REIG0 [F].
- Know_Arm, Know_Goblin_Reig, Told_Reig: пишет 10REIG, никто не читает [F].
 
## Нюансы данных
- В link_dlg_effect поля state/idx хранятся текстом, в dlg_transitions числами: сравнивать через str [F].
- link_var_usage без scope; scope только в link_var_scoped, link_dlg_var, link_script_var [F].
- LIKE с `_` в SQL — подстановочный символ (ложные срабатывания 30PUSMU0/41LUSKAN) [F].
 
## Открыто
- Слой квестов: нет автомата состояний по переходам диалога (goto), нет проверок навыков и времени в карточке [?].
- Проверка EE/IEex-компонентов на конфликт с ресурсом не автоматизирована [?].
- verified = 0%: проверок в игре по этим карточкам нет [?].
 