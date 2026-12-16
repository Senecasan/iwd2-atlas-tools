# Установленные компоненты: что известно и что нет (2026-12-08, ред. 3)
 
Метки: [F] файл, [V] проверено в игре, [I] вывод, [H] гипотеза, [?] неизвестно.
 
## 1. Журналы [F]
- `WeiDU.log`: только 33 компонента `US_*`. В корне только 19 `setup-us_*.tp2` и `SETUP-US_*.DEBUG` (наши моды), `IEex.log`, 4 лога крашей IEex от 14.11. Логов установки EE нет. Вывод: сборка пришла готовой [I].
- `Components-IWD2EE.txt` — только описание возможных компонентов.
 
## 2. Список `override\US*.*` (3919 файлов, `us_override_list.txt`) [F]
Типы: ITM ≈ 442+ в хвосте, SPL ≈ 742+, BAM 481+, CRE 113+, BCS 98+, DLG 19+ (по хвосту после строки 2000; общее распределение по префиксам ниже).
Префикс `US` — ресурсы EE и наши (наши моды обычно кладут `US_*`/в `override` другие имена; различать по имени) [I].
 
| Признак | Что в `override` | Вывод |
|---|---|---|
| NPC Core | `USREIG`, `USVEIR`, `USVREK`, `USVUNA`, `USXHAA`, `USZACK`, `USPAIR`, `USSERS`, `USEMMA`, `USGEOF` — каждый с `.cre`, `D.BCS`, `J.dlg` (join), `P.dlg` (part), `_L/_S.bmp` | [F] присутствуют все 10 НПС; NPC Core установлен [I] |
| Class/Spell Revisions | ≈181 файлов `USMS*/USMM*/USIW*/USIP*/USMNK*/USFM*` (SPL), `USWISH.dlg/.cre`, `USSOULBI.dlg` | [F] наличие; компонент — [I] высокая вероятность |
| Item Revisions | ≈390 файлов `USHF*`, `USMFI*`, `USCW*`, `USCI*` (ITM) | [F] наличие; компонент — [I] |
| Creature Revisions | множество `USW??L??.CRE`, `USS*.CRE`, `US*.BCS` | [F]; компонент — [I] |
| NPCs gain experience upon joining | `USNPCXP.SPL` | [F] ресурс; компонент — [I] |
| Add more traps | `USCTRAP.BCS`; ранее `USCUSTOMTRAP1..3` в AR5300 | [F]; компонент — [H] |
| More Persuasion Options | `USTORAKT.bcs`, `USSTXUKI.bcs` (имена намекают на Torak/Xuki) | [H], нужна сверка с репликами Bluff/Diplomacy/Intimidate в `20TORAK`, `21XUKI` |
| Battle Square / scrolls | `USALCP*.STO` (магазины алхимика), прочее не определено | [?] |
| Наш диагностический | `us_eyes_patch_diag.py` (US_EYES) | [F] |
 
## 3. Следствия
- NPC Core, Spell/Item/Class/Creature Revisions — установлены с высокой вероятностью [I]. Диалоги `10REIG`, `41ZACK`, `41XHAAN`, `50PAIRI`, `52SERSA`, `11VEIRA`, `20NEWVRK`, `30GOBVUN` считать изменёнными EE: правки только после сверки с `override` [I].
- MPO считать возможно установленным [H] до проверки текста.
- Файл списка обрезан лишь при чтении (до строки 2000); выводы по хвосту получены анализом всех 3919 строк.
 
## 4. Открытые вопросы
1. Реплики Bluff/Diplomacy/Intimidate в `20TORAK`, `21XUKI`, `50THVARA` (подтвердить MPO).
2. Battle Square (`41NICK`, `41ALTAR`): есть ли пометки Revised Battle Square.
3. `USCUSTOMTRAP*` — точное происхождение (EE или ReBuild).
4. Краши IEex 14.11: связь с нашими модами [?].
 