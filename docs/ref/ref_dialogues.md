# Справочник диалогов по `.D` (421 файл, `2_logic`)
 
Метки: [F] факт из файла, [I] вывод, [H] гипотеза, [?] неизвестно. Таблицы строились скриптом разбора `.D`; контроль: числа ниже совпадают с подсчётом по grep (состояния 6 914, переходы 18 862, реплики 16 494, записи журнала 1 959, установки переменных 6 100) [F].
 
## Итоги
- [F] Диалогов: 421 — из BIF 291, из override 130 (слой берётся из заголовка `// source:`).
- [F] Состояний: 6914, переходов: 18862, реплик игрока: 16494. Все файлы — формат `BEGIN` (без APPEND/CHAIN/EXTEND) [F].
- [F] Записей журнала: 1959; вызовов установки переменных (`SetGlobal`, `IncrementGlobal(Once)`, `SetGlobalTimer(Once)`, `BitGlobal`): 6100; начислений XP: 728.
- [F] Проверки `CheckSkill*` в диалогах: 597. По навыкам: DIPLOMACY 162, ALCHEMY 131, INTIMIDATE 130, BLUFF 107, WILDERNESS_LORE 27, SPELLCRAFT 20, KNOWLEDGE_ARCANA 13, SEARCH 6, KNOWLEDGE 1. [I] Alchemy (131) — магазин алхимика `USALCP*`, это не убеждение.
- [F] Переменных в D: 1313 (только set: 274, set+read: 843, только read: 196).
- [I] Из «только set» 83 имён не встречаются ни в одном BAF; из «только read» 62 не встречаются в BAF. Они могут читаться/ставиться из DLG-условий других ресурсов, CRE, ARE, SPL или Lua, которые не экспортированы. Это кандидаты на проверку, не ошибки [H].
- [?] Не охвачено: условия и действия в бинарных DLG, не попавших в `.D`; BAF учитывается только как поиск имени в кавычках (без проверки, что это именно переменная).
 
## Соответствие «More Persuasion Options» (`Components-IWD2EE.txt`)
[F] В описании компонента перечислены места убеждения. [H] Строки сопоставлены с файлами по именам и по найденным навыкам, текст диалогов не сверялся; столбец «Слой» — [F]. [H] Что именно добавил компонент, а что было в оригинале, по одному файлу не видно: override-файл целиком заменяет BIF-версию, а ванильных D для сравнения нет.
 
| Пункт «More Persuasion Options» | Диалог в корпусе | Слой | Навыки в .D |
|---|---|---|---|
| Torak: запугивание миньонов | 20TORAK | override | Intimidate |
| Xuki: сдаётся на мосту | 21XUKI | override | Intimidate/Diplomacy/Bluff |
| Guthma: сделка, Bluff+Diplomacy | — | — | файл не найден по имени [?]; кандидаты: 31BUGGUT (Diplomacy, Bluff) |
| Thvara: блеф | 50THVARA | override | Bluff |
| Suoma: запугать/убедить | 50SUOMA | override | Intimidate/Diplomacy |
| Limha: взятка за детей | 50LIMHA | override | Diplomacy |
| Fell Wood: Search/Wilderness Lore | 50HGHOST (Search) | override | Search; Wilderness_Lore найден в других файлах |
| Harshom: иллюзия | 51HARSHO | override | Spellcraft/Bluff |
| Elder Brain: запугивание | 53ELDER | override | Intimidate |
| Ojaiha: перемирие | 60OJAIHA | override | Diplomacy |
| Severed Hand: новый персонаж, Bluff | 60HIEPHE (Bluff 25) | override | Bluff/Diplomacy/Intimidate |
| Финальный босс: 5 путей | 61ISAIR, 60MADAE | override | Bluff/Intimidate/Diplomacy |
 
[I] В override-диалогах квестовых персонажей Chapter 1–6 уже есть Bluff/Diplomacy/Intimidate. Новые пути на этих узлах будут пересекаться с ними, поэтому перед правкой каждого диалога нужен diff с ванильным D [H].
 
## Все проверки навыков (`CheckSkill*`, без Alchemy)
Читать: `state.trans` — номер состояния и индекс перехода (с 0), как в комментариях `// from:` самих D [F].
 
| Диалог | Слой | Где (state.trans) | Условие | Реплика (strref) |
|---|---|---|---|---:|
| `10BLACK` | override | s17.1 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 1541 |
| `10BLACK` | override | s17.2 | `CheckSkillGT(Protagonist,0,Intimidate)` | 28152 |
| `10BLANC` | BIF | s8.1 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 11517 |
| `10BLANC` | BIF | s8.2 | `CheckSkillGT(Protagonist,0,Intimidate)` | 28159 |
| `10BROGAN` | BIF | s7.0 | `CheckSkillGT(Protagonist,0,Intimidate)` | 27727 |
| `10GOHAR` | BIF | s25.0 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 1843 |
| `10GOHAR` | BIF | s25.1 | `CheckSkillGT(Protagonist,1,Intimidate)` | 1844 |
| `10JON` | BIF | s1.0 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 1442 |
| `10JON` | BIF | s1.1 | `CheckSkillLT(Protagonist,1,Diplomacy)` | 1442 |
| `10JON` | BIF | s1.2 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 1442 |
| `10JON` | BIF | s1.3 | `CheckSkillLT(Protagonist,1,Diplomacy)` | 1442 |
| `10KICKSH` | override | s14.1 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 11539 |
| `10KICKSH` | override | s14.2 | `CheckSkillGT(Protagonist,0,Intimidate)` | 28156 |
| `10KICKSH` | override | s15.3 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 11550 |
| `10KICKSH` | override | s15.4 | `CheckSkillGT(Protagonist,0,Intimidate)` | 28155 |
| `10REIG` | override | s6.0 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 20753 |
| `10REIG` | override | s6.1 | `CheckSkillLT(Protagonist,1,Diplomacy)` | 20753 |
| `10REIG` | override | s22.0 | `CheckSkillGT(Protagonist,2,Intimidate)` | 20956 |
| `10REIG` | override | s22.1 | `CheckSkillLT(Protagonist,3,Intimidate)` | 20956 |
| `10REIG` | override | s22.2 | `CheckSkillGT(Protagonist,2,Diplomacy)` | 21168 |
| `10REIG` | override | s22.3 | `CheckSkillLT(Protagonist,3,Diplomacy)` | 21192 |
| `11CAHLHY` | BIF | s35.0 | `CheckSkillLT(Protagonist,1,Bluff)` | 10906 |
| `11CAHLHY` | BIF | s35.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 10906 |
| `11CAHLHY` | BIF | s35.1 | `CheckSkillLT(Protagonist,5,Bluff)` | 10906 |
| `11CAHLHY` | BIF | s35.2 | `CheckSkillGT(Protagonist,4,Bluff)` | 10906 |
| `11CAHLHY` | BIF | s35.3 | `CheckSkillLT(Protagonist,1,Intimidate)` | 12742 |
| `11CAHLHY` | BIF | s35.4 | `CheckSkillGT(Protagonist,0,Intimidate)` | 12742 |
| `11CAHLHY` | BIF | s35.4 | `CheckSkillLT(Protagonist,5,Intimidate)` | 12742 |
| `11CAHLHY` | BIF | s35.5 | `CheckSkillGT(Protagonist,4,Intimidate)` | 12742 |
| `11DEIRD` | override | s14.0 | `CheckSkillGT(Protagonist,0,Intimidate)` | 27642 |
| `11DEIRD` | override | s14.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 27643 |
| `11DEIRD` | override | s15.1 | `CheckSkillGT(Protagonist,0,Intimidate)` | 27647 |
| `11DEIRD` | override | s15.2 | `CheckSkillGT(Protagonist,0,Bluff)` | 27648 |
| `11DEIRD` | override | s16.0 | `CheckSkillGT(Protagonist,0,Bluff)` | 27650 |
| `11DEIRD` | override | s16.1 | `CheckSkillGT(Protagonist,0,Intimidate)` | 27647 |
| `11DEIRD` | override | s17.0 | `CheckSkillGT(Protagonist,0,Bluff)` | 27652 |
| `11DEIRD` | override | s17.1 | `CheckSkillGT(Protagonist,0,Intimidate)` | 27647 |
| `11DEIRD` | override | s20.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 27648 |
| `11DEIRD` | override | s27.0 | `CheckSkillGT(Protagonist,0,Intimidate)` | 27642 |
| `11DEIRD` | override | s27.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 27643 |
| `11ELYTHA` | BIF | s27.1 | `CheckSkillGT(Protagonist,2,Diplomacy)` | 25107 |
| `11ELYTHA` | BIF | s27.2 | `CheckSkillLT(Protagonist,3,Diplomacy)` | 25107 |
| `11ELYTHA` | BIF | s43.2 | `CheckSkillLT(Protagonist,2,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s43.3 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s43.3 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s43.4 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s43.5 | `CheckSkillLT(Protagonist,2,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s43.6 | `CheckSkillGT(Protagonist,1,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s43.6 | `CheckSkillLT(Protagonist,4,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s43.7 | `CheckSkillGT(Protagonist,3,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s55.2 | `CheckSkillLT(Protagonist,2,Diplomacy)` | 31367 |
| `11ELYTHA` | BIF | s55.3 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 31367 |
| `11ELYTHA` | BIF | s55.3 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 31367 |
| `11ELYTHA` | BIF | s55.4 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 31367 |
| `11ELYTHA` | BIF | s55.5 | `CheckSkillLT(Protagonist,2,Intimidate)` | 31368 |
| `11ELYTHA` | BIF | s55.6 | `CheckSkillGT(Protagonist,1,Intimidate)` | 31368 |
| `11ELYTHA` | BIF | s55.6 | `CheckSkillLT(Protagonist,4,Intimidate)` | 31368 |
| `11ELYTHA` | BIF | s55.7 | `CheckSkillGT(Protagonist,3,Intimidate)` | 31368 |
| `11ELYTHA` | BIF | s58.2 | `CheckSkillLT(Protagonist,2,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s58.3 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s58.3 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s58.4 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 27388 |
| `11ELYTHA` | BIF | s58.5 | `CheckSkillLT(Protagonist,2,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s58.6 | `CheckSkillGT(Protagonist,1,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s58.6 | `CheckSkillLT(Protagonist,4,Intimidate)` | 27390 |
| `11ELYTHA` | BIF | s58.7 | `CheckSkillGT(Protagonist,3,Intimidate)` | 27390 |
| `11KOLUHM` | override | s55.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 24514 |
| `11PHAEN` | BIF | s10.0 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 9674 |
| `11PHAEN` | BIF | s11.0 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 9674 |
| `11VALIN` | override | s15.0 | `CheckSkillLT(Protagonist,1,Diplomacy)` | 24475 |
| `11VALIN` | override | s15.1 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 24475 |
| `11VALIN` | override | s15.1 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 24475 |
| `11VALIN` | override | s15.2 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 24475 |
| `12CAULDE` | BIF | s9.3 | `CheckSkillLT(Protagonist,2,Diplomacy)` | 14999 |
| `12CAULDE` | BIF | s9.4 | `CheckSkillLT(Protagonist,2,Diplomacy)` | 15002 |
| `12CAULDE` | BIF | s9.5 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 15003 |
| `12ISHER` | override | s13.0 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 28105 |
| `12ISHER` | override | s13.1 | `CheckSkillGT(Protagonist,0,Intimidate)` | 28106 |
| `12NILES` | override | s9.3 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 11886 |
| `12NILES` | override | s9.4 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 11888 |
| `12SWIFT` | BIF | s1.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 10104 |
| `12SWIFT` | BIF | s2.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 10110 |
| `12SWIFT` | BIF | s5.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 10104 |
| `12TABARD` | BIF | s2.0 | `CheckSkillGT(Protagonist,1,Bluff)` | 15187 |
| `12TABARD` | BIF | s2.1 | `CheckSkillLT(Protagonist,2,Bluff)` | 15187 |
| `12TABARD` | BIF | s2.2 | `CheckSkillLT(Protagonist,2,Bluff)` | 15187 |
| `20NEWVRK` | override | s10.1 | `CheckSkillGT(Protagonist,4,Intimidate)` | 46090 |
| `20NEWVRK` | override | s11.2 | `CheckSkillGT(Protagonist,4,Intimidate)` | 46094 |
| `20NEWVRK` | override | s13.0 | `CheckSkillLT(Protagonist,6,Diplomacy)` | 46100 |
| `20NEWVRK` | override | s13.1 | `CheckSkillGT(Protagonist,5,Diplomacy)` | 46100 |
| `20NEWVRK` | override | s14.0 | `CheckSkillLT(Protagonist,8,Diplomacy)` | 46100 |
| `20NEWVRK` | override | s14.1 | `CheckSkillGT(Protagonist,7,Diplomacy)` | 46100 |
| `20NEWVRK` | override | s16.1 | `CheckSkillGT(Protagonist,5,Diplomacy)` | 46105 |
| `20NEWVRK` | override | s19.0 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 46111 |
| `20NEWVRK` | override | s19.1 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 46112 |
| `20NEWVRK` | override | s20.0 | `CheckSkillLT(Protagonist,6,Diplomacy)` | 46111 |
| `20NEWVRK` | override | s20.1 | `CheckSkillGT(Protagonist,5,Diplomacy)` | 46112 |
| `20TORAK` | override | s26.1 | `CheckSkillGT(Protagonist,7,Intimidate)` | 45953 |
| `20TORAK` | override | s28.1 | `CheckSkillGT(Protagonist,7,Intimidate)` | 45953 |
| `20TORAK` | override | s29.1 | `CheckSkillGT(Protagonist,7,Intimidate)` | 45953 |
| `21XUKI` | override | s0.2 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 36501 |
| `21XUKI` | override | s0.3 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 36502 |
| `21XUKI` | override | s0.3 | `CheckSkillGT(Protagonist,3,Bluff)` | 36502 |
| `21XUKI` | override | s1.2 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 36501 |
| `21XUKI` | override | s1.3 | `CheckSkillGT(Protagonist,6,Intimidate)` | 45685 |
| `21XUKI` | override | s1.4 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 36507 |
| `21XUKI` | override | s1.4 | `CheckSkillGT(Protagonist,3,Bluff)` | 36507 |
| `21XUKI` | override | s2.1 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 36501 |
| `21XUKI` | override | s2.2 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 36510 |
| `21XUKI` | override | s2.2 | `CheckSkillGT(Protagonist,3,Bluff)` | 36510 |
| `21XUKI` | override | s3.7 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 36501 |
| `21XUKI` | override | s3.8 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 36510 |
| `21XUKI` | override | s3.8 | `CheckSkillGT(Protagonist,3,Bluff)` | 36510 |
| `21XUKI` | override | s4.6 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 36501 |
| `21XUKI` | override | s4.7 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 36510 |
| `21XUKI` | override | s4.7 | `CheckSkillGT(Protagonist,3,Bluff)` | 36510 |
| `21XUKI` | override | s14.1 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 36501 |
| `21XUKI` | override | s14.2 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 36502 |
| `21XUKI` | override | s14.2 | `CheckSkillGT(Protagonist,3,Bluff)` | 36502 |
| `30GOBKRU` | override | s18.0 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 32275 |
| `30GOBKRU` | override | s18.2 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 32275 |
| `30GOBVUN` | override | s0.1 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 13932 |
| `30GOBVUN` | override | s0.2 | `CheckSkillLT(Protagonist,6,Intimidate)` | 13933 |
| `30GOBVUN` | override | s0.3 | `CheckSkillGT(Protagonist,7,Intimidate)` | 46118 |
| `30GOBVUN` | override | s4.1 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 13948 |
| `30GOBVUN` | override | s11.0 | `CheckSkillGT(Protagonist,4,Intimidate)` | 46126 |
| `30GOBVUN` | override | s11.1 | `CheckSkillGT(Protagonist,4,Intimidate)` | 46127 |
| `31BUGGUT` | override | s6.3 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 45905 |
| `31BUGGUT` | override | s13.0 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 45911 |
| `31BUGGUT` | override | s13.1 | `CheckSkillLT(Protagonist,10,Diplomacy)` |  |
| `31BUGGUT` | override | s14.0 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 45913 |
| `31BUGGUT` | override | s14.1 | `CheckSkillLT(Protagonist,11,Diplomacy)` |  |
| `31BUGGUT` | override | s15.0 | `CheckSkillGT(Protagonist,8,Bluff)` | 45915 |
| `31BUGGUT` | override | s15.1 | `CheckSkillLT(Protagonist,9,Bluff)` | 45916 |
| `40BDAWN` | override | s0.4 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 7744 |
| `40BDAWN` | override | s0.6 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17949 |
| `40BDAWN` | override | s1.2 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 7744 |
| `40BDAWN` | override | s1.4 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17949 |
| `40BDAWN` | override | s2.1 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17963 |
| `40BDAWN` | override | s2.3 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17967 |
| `40BDAWN` | override | s3.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 17995 |
| `40BDAWN` | override | s9.3 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 7744 |
| `40BDAWN` | override | s9.5 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17949 |
| `40BDAWN` | override | s10.2 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 7744 |
| `40BDAWN` | override | s10.4 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17949 |
| `40BDAWN` | override | s11.2 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 7744 |
| `40BDAWN` | override | s11.4 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17949 |
| `40BDAWN` | override | s12.0 | `CheckSkillGT(Protagonist,5,Intimidate)` | 18061 |
| `40BDAWN` | override | s12.0 | `CheckSkillGT(Protagonist,1,Bluff)` | 18061 |
| `40BDAWN` | override | s15.1 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17963 |
| `40BDAWN` | override | s15.3 | `CheckSkillGT(Protagonist,5,Wilderness_Lore)` | 17967 |
| `40GBLKA` | BIF | s2.1 | `CheckSkillGT(Protagonist,7,Intimidate)` | 18488 |
| `40GBLKA` | BIF | s2.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 18488 |
| `40GBLKA` | BIF | s3.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 18497 |
| `40GBLKA` | BIF | s3.3 | `CheckSkillGT(Protagonist,7,Intimidate)` | 18497 |
| `40GBLKA` | BIF | s3.4 | `CheckSkillGT(Protagonist,7,Intimidate)` | 18498 |
| `40GBLKA` | BIF | s3.5 | `CheckSkillGT(Protagonist,7,Intimidate)` | 18498 |
| `40ILIUM` | BIF | s2.1 | `CheckSkillGT(Protagonist,6,Intimidate)` | 33245 |
| `40ILIUM` | BIF | s2.2 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33249 |
| `40ILIUM` | BIF | s2.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33250 |
| `40ILIUM` | BIF | s2.4 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33251 |
| `40ILIUM` | BIF | s2.5 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33254 |
| `40ILIUM` | BIF | s4.0 | `CheckSkillGT(Protagonist,6,Intimidate)` | 33245 |
| `40ILIUM` | BIF | s4.1 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33249 |
| `40ILIUM` | BIF | s4.2 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33250 |
| `40ILIUM` | BIF | s4.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33251 |
| `40ILIUM` | BIF | s4.4 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33254 |
| `40ILIUM` | BIF | s5.0 | `CheckSkillGT(Protagonist,6,Intimidate)` | 33245 |
| `40ILIUM` | BIF | s5.1 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33249 |
| `40ILIUM` | BIF | s5.2 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33250 |
| `40ILIUM` | BIF | s5.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33251 |
| `40ILIUM` | BIF | s5.4 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33254 |
| `40ILIUM` | BIF | s8.0 | `CheckSkillGT(Protagonist,6,Intimidate)` | 33245 |
| `40ILIUM` | BIF | s8.1 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33249 |
| `40ILIUM` | BIF | s8.2 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33250 |
| `40ILIUM` | BIF | s8.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 33251 |
| `40ILIUM` | BIF | s8.4 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 33254 |
| `40ODEA` | BIF | s2.0 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 18616 |
| `40ODEA` | BIF | s2.1 | `CheckSkillGT(Protagonist,6,Intimidate)` | 18624 |
| `40ODEA` | BIF | s5.0 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 21934 |
| `40ODEA` | BIF | s5.4 | `CheckSkillGT(Protagonist,1,Intimidate)` | 32846 |
| `40ODEA` | BIF | s5.5 | `CheckSkillGT(Protagonist,1,Intimidate)` | 32847 |
| `40ODEA` | BIF | s5.6 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 40029 |
| `40ODEA` | BIF | s8.0 | `CheckSkillGT(Protagonist,6,Diplomacy)` | 40036 |
| `40ODEA` | BIF | s8.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 32846 |
| `40ODEA` | BIF | s8.4 | `CheckSkillGT(Protagonist,1,Intimidate)` | 32847 |
| `40ODEA` | BIF | s8.5 | `CheckSkillGT(Protagonist,1,Diplomacy)` | 40029 |
| `40ODEA` | BIF | s14.1 | `CheckSkillGT(Protagonist,3,Intimidate)` | 40052 |
| `40ODEA` | BIF | s14.2 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 40053 |
| `41ALTAR` | override | s1.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 21790 |
| `41ALTAR` | override | s1.3 | `CheckSkillGT(Protagonist,7,Intimidate)` | 21790 |
| `41ALTAR` | override | s3.1 | `CheckSkillGT(Protagonist,7,Intimidate)` | 21818 |
| `41ALTAR` | override | s3.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 21818 |
| `41ALTAR` | override | s5.1 | `CheckSkillGT(Protagonist,8,Intimidate)` | 32133 |
| `41ALTAR` | override | s5.2 | `CheckSkillGT(Protagonist,8,Intimidate)` | 32133 |
| `41ALTAR` | override | s7.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 21790 |
| `41ALTAR` | override | s7.3 | `CheckSkillGT(Protagonist,7,Intimidate)` | 21790 |
| `41AURILW` | BIF | s0.0 | `CheckSkillGT(Protagonist,5,Bluff)` | 21872 |
| `41AURILW` | BIF | s0.1 | `CheckSkillGT(Protagonist,5,Bluff)` | 21872 |
| `41AURILW` | BIF | s0.3 | `CheckSkillGT(Protagonist,5,Bluff)` | 21874 |
| `41AURILW` | BIF | s0.4 | `CheckSkillGT(Protagonist,5,Bluff)` | 21874 |
| `41AURILW` | BIF | s1.0 | `CheckSkillGT(Protagonist,5,Bluff)` | 21872 |
| `41AURILW` | BIF | s1.1 | `CheckSkillGT(Protagonist,5,Bluff)` | 21872 |
| `41AURILW` | BIF | s1.3 | `CheckSkillGT(Protagonist,5,Bluff)` | 21876 |
| `41AURILW` | BIF | s1.4 | `CheckSkillGT(Protagonist,5,Bluff)` | 21876 |
| `41AURILW` | BIF | s22.0 | `CheckSkillGT(Protagonist,5,Bluff)` | 21872 |
| `41AURILW` | BIF | s22.1 | `CheckSkillGT(Protagonist,5,Bluff)` | 21872 |
| `41AURILW` | BIF | s22.3 | `CheckSkillGT(Protagonist,5,Bluff)` | 21876 |
| `41AURILW` | BIF | s22.4 | `CheckSkillGT(Protagonist,5,Bluff)` | 21876 |
| `41LYSAR` | BIF | s0.1 | `CheckSkillGT(Protagonist,0,Bluff)` | 7038 |
| `41ORIA` | BIF | s4.0 | `CheckSkillGT(Protagonist,9,Knowledge)` | 31906 |
| `41XHAAN` | override | s10.3 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 46166 |
| `41XHAAN` | override | s11.3 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 46166 |
| `41XHAAN` | override | s20.3 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 46166 |
| `41XHAAN` | override | s21.2 | `CheckSkillGT(Protagonist,4,Diplomacy)` | 39560 |
| `41XHAAN` | override | s21.3 | `CheckSkillGT(Protagonist,4,Diplomacy)` | 39560 |
| `41XHAAN` | override | s23.3 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 46166 |
| `41ZACK` | override | s9.3 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 32798 |
| `41ZACK` | override | s9.4 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 32798 |
| `41ZACK` | override | s9.5 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 32799 |
| `41ZACK` | override | s9.6 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 32799 |
| `41ZACK` | override | s9.6 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 32799 |
| `41ZACK` | override | s9.7 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 32799 |
| `41ZACK` | override | s9.8 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 32800 |
| `41ZACK` | override | s9.9 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 32800 |
| `41ZACK` | override | s9.9 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 32800 |
| `41ZACK` | override | s9.10 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 32800 |
| `50CARYNA` | BIF | s4.1 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 37864 |
| `50CHILD` | BIF | s0.0 | `CheckSkillGT(Protagonist,2,Intimidate)` | 319 |
| `50CHILD` | BIF | s0.1 | `CheckSkillLT(Protagonist,3,Intimidate)` | 319 |
| `50CHILD` | BIF | s1.0 | `CheckSkillGT(Protagonist,2,Intimidate)` | 319 |
| `50CHILD` | BIF | s1.1 | `CheckSkillLT(Protagonist,3,Intimidate)` | 319 |
| `50CHILD` | BIF | s2.0 | `CheckSkillGT(Protagonist,2,Intimidate)` | 319 |
| `50CHILD` | BIF | s2.1 | `CheckSkillLT(Protagonist,3,Intimidate)` | 319 |
| `50CHILD` | BIF | s3.0 | `CheckSkillGT(Protagonist,2,Intimidate)` | 319 |
| `50CHILD` | BIF | s3.1 | `CheckSkillLT(Protagonist,3,Intimidate)` | 319 |
| `50CHILD` | BIF | s4.0 | `CheckSkillGT(Protagonist,2,Intimidate)` | 319 |
| `50CHILD` | BIF | s4.1 | `CheckSkillLT(Protagonist,3,Intimidate)` | 319 |
| `50HGHOST` | override | s7.2 | `CheckSkillGT(Player1,21,Wilderness_Lore)` | 45995 |
| `50HGHOST` | override | s7.2 | `CheckSkillGT(Player2,21,Wilderness_Lore)` | 45995 |
| `50HGHOST` | override | s7.2 | `CheckSkillGT(Player3,21,Wilderness_Lore)` | 45995 |
| `50HGHOST` | override | s7.2 | `CheckSkillGT(Player4,21,Wilderness_Lore)` | 45995 |
| `50HGHOST` | override | s7.2 | `CheckSkillGT(Player5,21,Wilderness_Lore)` | 45995 |
| `50HGHOST` | override | s7.2 | `CheckSkillGT(Player6,21,Wilderness_Lore)` | 45995 |
| `50HGHOST` | override | s7.3 | `CheckSkillGT(Player1,21,Search)` | 45996 |
| `50HGHOST` | override | s7.3 | `CheckSkillGT(Player2,21,Search)` | 45996 |
| `50HGHOST` | override | s7.3 | `CheckSkillGT(Player3,21,Search)` | 45996 |
| `50HGHOST` | override | s7.3 | `CheckSkillGT(Player4,21,Search)` | 45996 |
| `50HGHOST` | override | s7.3 | `CheckSkillGT(Player5,21,Search)` | 45996 |
| `50HGHOST` | override | s7.3 | `CheckSkillGT(Player6,21,Search)` | 45996 |
| `50LIMHA` | override | s24.5 | `CheckSkillGT(Protagonist,10,Intimidate)` | 45867 |
| `50LIMHA` | override | s34.0 | `CheckSkillLT(Protagonist,5,Diplomacy)` | 45891 |
| `50LIMHA` | override | s34.1 | `CheckSkillLT(Protagonist,10,Diplomacy)` | 45892 |
| `50LIMHA` | override | s34.1 | `CheckSkillGT(Protagonist,4,Diplomacy)` | 45892 |
| `50LIMHA` | override | s34.2 | `CheckSkillLT(Protagonist,20,Diplomacy)` | 45893 |
| `50LIMHA` | override | s34.2 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 45893 |
| `50LIMHA` | override | s34.3 | `CheckSkillGT(Protagonist,19,Diplomacy)` | 45894 |
| `50SUOMA` | override | s29.3 | `CheckSkillGT(Protagonist,13,Intimidate)` | 46006 |
| `50SUOMA` | override | s29.4 | `CheckSkillGT(Protagonist,13,Intimidate)` | 46007 |
| `50SUOMA` | override | s32.1 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 46015 |
| `50SUOMA` | override | s33.0 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 46018 |
| `50SUOMA` | override | s33.1 | `CheckSkillGT(Protagonist,8,Diplomacy)` | 46019 |
| `50TAHVO` | BIF | s4.0 | `CheckSkillGT(Protagonist,11,Bluff)` | 38301 |
| `50TAHVO` | BIF | s4.1 | `CheckSkillGT(Protagonist,11,Diplomacy)` | 38302 |
| `50TAHVO` | BIF | s4.2 | `CheckSkillGT(Protagonist,11,Intimidate)` | 38303 |
| `50THVARA` | override | s2.1 | `CheckSkillGT(Protagonist,7,Bluff)` | 45960 |
| `50THVARA` | override | s5.0 | `CheckSkillLT(Protagonist,8,Intimidate)` |  |
| `50THVARA` | override | s5.1 | `CheckSkillGT(Protagonist,7,Intimidate)` | 37851 |
| `50THVARA` | override | s5.2 | `CheckSkillGT(Protagonist,7,Intimidate)` | 37852 |
| `50VENLA` | override | s8.6 | `CheckSkillGT(Protagonist,11,Bluff)` | 38349 |
| `50VENLA` | override | s8.7 | `CheckSkillGT(Protagonist,11,Diplomacy)` | 38350 |
| `50VENLA` | override | s8.8 | `CheckSkillGT(Protagonist,11,Intimidate)` | 38351 |
| `50VENLA` | override | s25.0 | `CheckSkillGT(Protagonist,11,Intimidate)` | 38360 |
| `50WITBA` | BIF | s3.0 | `CheckSkillGT(Protagonist,5,Diplomacy)` | 38398 |
| `50WITBA` | BIF | s6.1 | `CheckSkillGT(Protagonist,5,Diplomacy)` | 38399 |
| `50WITBA` | BIF | s8.1 | `CheckSkillGT(Protagonist,5,Diplomacy)` | 38399 |
| `51DRAGU` | BIF | s10.0 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 31097 |
| `51HARSHO` | override | s1.4 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s1.5 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s2.4 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s2.5 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s3.3 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s3.4 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s5.1 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s5.2 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s6.4 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s6.5 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s8.5 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s8.6 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s9.4 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s9.5 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s10.2 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s10.3 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s11.2 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s11.3 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s12.4 | `CheckSkillGT(Protagonist,20,Spellcraft)` | 45945 |
| `51HARSHO` | override | s12.5 | `CheckSkillGT(Protagonist,10,Spellcraft)` | 45945 |
| `51HARSHO` | override | s13.0 | `CheckSkillGT(Protagonist,5,Bluff)` | 45947 |
| `51HARSHO` | override | s13.1 | `CheckSkillLT(Protagonist,6,Bluff)` | 45948 |
| `51HARSHO` | override | s15.1 | `CheckSkillGT(Protagonist,9,Bluff)` | 45952 |
| `51SPE` | BIF | s5.0 | `CheckSkillGT(Protagonist,5,Bluff)` | 31521 |
| `51ZAMA` | override | s2.0 | `CheckSkillGT(Protagonist,8,Bluff)` | 8608 |
| `51ZAMA` | override | s2.1 | `CheckSkillLT(Protagonist,9,Bluff)` | 8608 |
| `52ARUMA` | override | s22.0 | `CheckSkillGT(Protagonist,10,Bluff)` | 30794 |
| `52ARUMA` | override | s22.0 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 30794 |
| `52ARUMA` | override | s22.1 | `CheckSkillLT(Protagonist,11,Bluff)` | 30794 |
| `52ARUMA` | override | s22.1 | `CheckSkillLT(Protagonist,11,Diplomacy)` | 30794 |
| `52SERSA` | override | s9.2 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 46197 |
| `52SVALTI` | BIF | s4.0 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 10004 |
| `53ABDOSH` | override | s2.0 | `CheckSkillGT(Protagonist,17,Intimidate)` | 422 |
| `53ELDER` | override | s4.0 | `CheckSkillLT(Protagonist,12,Intimidate)` |  |
| `53ELDER` | override | s4.1 | `CheckSkillGT(Protagonist,11,Intimidate)` | 422 |
| `53ELDER` | override | s4.2 | `CheckSkillGT(Protagonist,11,Intimidate)` | 38552 |
| `53IMPHRA` | BIF | s0.4 | `CheckSkillGT(Protagonist,10,Bluff)` | 22427 |
| `53IMPHRA` | BIF | s0.5 | `CheckSkillGT(Protagonist,4,Diplomacy)` | 22428 |
| `53IMPHRA` | BIF | s9.1 | `CheckSkillGT(Protagonist,4,Diplomacy)` | 22453 |
| `53IMPHRA` | BIF | s24.0 | `CheckSkillGT(Protagonist,4,Bluff)` | 38547 |
| `53MORHIZ` | BIF | s0.1 | `CheckSkillGT(Protagonist,9,Intimidate)` | 38559 |
| `53SORN` | BIF | s6.0 | `CheckSkillGT(Protagonist,8,Bluff)` | 22868 |
| `53SORN` | BIF | s23.0 | `CheckSkillLT(Protagonist,10,Intimidate)` |  |
| `53SORN` | BIF | s23.1 | `CheckSkillGT(Protagonist,9,Intimidate)` | 420 |
| `53SORN` | BIF | s23.2 | `CheckSkillGT(Protagonist,9,Intimidate)` | 38545 |
| `60CHEAP` | BIF | s0.2 | `CheckSkillGT(Protagonist,8,KNOWLEDGE_ARCANA)` | 38577 |
| `60HIEPHE` | override | s5.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 30652 |
| `60HIEPHE` | override | s5.4 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s6.7 | `CheckSkillGT(Protagonist,1,Intimidate)` | 34436 |
| `60HIEPHE` | override | s6.8 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s10.1 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s11.1 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s15.7 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s16.2 | `CheckSkillGT(Protagonist,3,Bluff)` | 38014 |
| `60HIEPHE` | override | s16.3 | `CheckSkillGT(Protagonist,-6,Bluff)` | 38014 |
| `60HIEPHE` | override | s16.3 | `CheckSkillLT(Protagonist,4,Bluff)` | 38014 |
| `60HIEPHE` | override | s16.4 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s16.5 | `CheckSkillGT(Protagonist,-6,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s16.5 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s16.6 | `CheckSkillGT(Protagonist,1,Intimidate)` | 38016 |
| `60HIEPHE` | override | s17.4 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s22.6 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s27.3 | `CheckSkillGT(Protagonist,3,Bluff)` | 38014 |
| `60HIEPHE` | override | s27.4 | `CheckSkillGT(Protagonist,-6,Bluff)` | 38014 |
| `60HIEPHE` | override | s27.4 | `CheckSkillLT(Protagonist,4,Bluff)` | 38014 |
| `60HIEPHE` | override | s27.5 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s27.6 | `CheckSkillGT(Protagonist,-6,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s27.6 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s27.7 | `CheckSkillGT(Protagonist,1,Intimidate)` | 38016 |
| `60HIEPHE` | override | s27.11 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s28.1 | `CheckSkillGT(Protagonist,1,Intimidate)` | 38054 |
| `60HIEPHE` | override | s28.2 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s30.1 | `CheckSkillGT(Protagonist,3,Bluff)` | 38014 |
| `60HIEPHE` | override | s30.2 | `CheckSkillGT(Protagonist,-6,Bluff)` | 38014 |
| `60HIEPHE` | override | s30.2 | `CheckSkillLT(Protagonist,4,Bluff)` | 38014 |
| `60HIEPHE` | override | s30.3 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s30.4 | `CheckSkillGT(Protagonist,-6,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s30.4 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s30.5 | `CheckSkillGT(Protagonist,1,Intimidate)` | 38058 |
| `60HIEPHE` | override | s30.8 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s31.0 | `CheckSkillGT(Protagonist,3,Bluff)` | 38014 |
| `60HIEPHE` | override | s31.1 | `CheckSkillGT(Protagonist,-6,Bluff)` | 38014 |
| `60HIEPHE` | override | s31.1 | `CheckSkillLT(Protagonist,4,Bluff)` | 38014 |
| `60HIEPHE` | override | s31.2 | `CheckSkillGT(Protagonist,3,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s31.3 | `CheckSkillGT(Protagonist,-6,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s31.3 | `CheckSkillLT(Protagonist,4,Diplomacy)` | 38015 |
| `60HIEPHE` | override | s31.4 | `CheckSkillGT(Protagonist,1,Intimidate)` | 38058 |
| `60HIEPHE` | override | s31.8 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s33.7 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60HIEPHE` | override | s37.3 | `CheckSkillGT(Protagonist,1,Intimidate)` | 30652 |
| `60HIEPHE` | override | s37.4 | `CheckSkillGT(Protagonist,6,Bluff)` | 33362 |
| `60MADAE` | override | s40.0 | `CheckSkillGT(Protagonist,21,Diplomacy)` | 45814 |
| `60MADAE` | override | s44.1 | `CheckSkillGT(Protagonist,9,Bluff)` | 45822 |
| `60MADAE` | override | s44.2 | `CheckSkillGT(Protagonist,8,Bluff)` | 45823 |
| `60MADAE` | override | s44.3 | `CheckSkillGT(Protagonist,6,Bluff)` | 45824 |
| `60MADAE` | override | s46.0 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 45827 |
| `60OJAIHA` | override | s14.1 | `CheckSkillGT(Protagonist,12,Diplomacy)` | 45974 |
| `60OJAIHA` | override | s15.1 | `CheckSkillGT(Protagonist,15,Diplomacy)` | 45975 |
| `60OJAIHA` | override | s42.0 | `CheckSkillGT(Protagonist,24,Diplomacy)` | 45977 |
| `60OJAIHA` | override | s42.1 | `CheckSkillLT(Protagonist,25,Diplomacy)` | 45978 |
| `60OJAIHA` | override | s42.1 | `CheckSkillGT(Protagonist,14,Diplomacy)` | 45978 |
| `60OJAIHA` | override | s42.2 | `CheckSkillLT(Protagonist,15,Diplomacy)` | 45979 |
| `61ALCHEM` | BIF | s0.2 | `CheckSkillGT(Protagonist,9,Intimidate)` | 32161 |
| `61ALCHEM` | BIF | s2.0 | `CheckSkillGT(Protagonist,9,Intimidate)` | 32183 |
| `61ISAIR` | override | s29.0 | `CheckSkillGT(Protagonist,23,Knowledge_Arcana)` | 45694 |
| `61ISAIR` | override | s30.0 | `CheckSkillGT(Protagonist,12,Bluff)` | 45697 |
| `61ISAIR` | override | s31.0 | `CheckSkillGT(Protagonist,11,Intimidate)` | 45700 |
| `61ISAIR` | override | s34.0 | `CheckSkillGT(Protagonist,15,Bluff)` | 45708 |
| `61ISAIR` | override | s36.0 | `CheckSkillGT(Protagonist,17,Intimidate)` | 45713 |
| `61ISAIR` | override | s37.0 | `CheckSkillGT(Protagonist,21,Intimidate)` | 45716 |
| `61ISAIR` | override | s39.0 | `CheckSkillGT(Protagonist,11,Diplomacy)` | 45721 |
| `61ISAIR` | override | s44.1 | `CheckSkillGT(Protagonist,25,Diplomacy)` | 45733 |
| `61ISAIR` | override | s47.0 | `CheckSkillGT(Protagonist,9,Bluff)` | 45738 |
| `61ISAIR` | override | s47.1 | `CheckSkillLT(Protagonist,10,Bluff)` | 45739 |
| `61NHEERO` | BIF | s9.1 | `CheckSkillGT(Protagonist,7,Diplomacy)` | 35141 |
| `61NHEERO` | BIF | s30.2 | `CheckSkillGT(Protagonist,4,Intimidate)` | 35204 |
| `61NHEERO` | BIF | s30.2 | `CheckSkillLT(Protagonist,9,Intimidate)` | 35204 |
| `61NHEERO` | BIF | s30.3 | `CheckSkillGT(Protagonist,8,Intimidate)` | 35204 |
| `61NHEERO` | BIF | s30.3 | `CheckSkillLT(Protagonist,17,Intimidate)` | 35204 |
| `61NHEERO` | BIF | s30.4 | `CheckSkillGT(Protagonist,16,Intimidate)` | 35204 |
| `61PYROS` | override | s0.4 | `CheckSkillGT(Protagonist,0,Diplomacy)` | 36083 |
| `61PYROS` | override | s13.0 | `CheckSkillLT(Protagonist,9,Diplomacy)` | 38307 |
| `61PYROS` | override | s13.1 | `CheckSkillLT(Protagonist,9,Diplomacy)` | 38308 |
| `61PYROS` | override | s13.1 | `CheckSkillGT(Protagonist,16,Diplomacy)` | 38308 |
| `61PYROS` | override | s13.2 | `CheckSkillGT(Protagonist,16,Diplomacy)` | 38313 |
| `62KRATU` | BIF | s0.1 | `CheckSkillGT(Protagonist,13,Bluff)` | 16672 |
| `62KRATU` | BIF | s0.2 | `CheckSkillLT(Protagonist,14,Bluff)` | 37762 |
| `62KRATU` | BIF | s1.0 | `CheckSkillGT(Protagonist,14,Bluff)` | 16677 |
| `62KRATU` | BIF | s1.1 | `CheckSkillGT(Protagonist,14,Bluff)` | 16678 |
| `62KRATU` | BIF | s1.2 | `CheckSkillLT(Protagonist,15,Bluff)` | 35424 |
| `62KRATU` | BIF | s1.3 | `CheckSkillLT(Protagonist,15,Bluff)` | 35425 |
| `62PUUK` | BIF | s0.0 | `CheckSkillGT(Protagonist,10,Bluff)` | 24594 |
| `62PUUK` | BIF | s0.1 | `CheckSkillLT(Protagonist,11,Bluff)` | 37763 |
| `62SAABL1` | BIF | s3.0 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 9117 |
| `62SAABL1` | BIF | s3.1 | `CheckSkillLT(Protagonist,10,Diplomacy)` | 37969 |
| `63GRDCOM` | BIF | s0.0 | `CheckSkillGT(Protagonist,14,Bluff)` | 36188 |
| `63GRDCOM` | BIF | s0.1 | `CheckSkillLT(Protagonist,15,Diplomacy)` | 36189 |
| `63GRDCOM` | BIF | s0.2 | `CheckSkillGT(Protagonist,14,Diplomacy)` | 36190 |
| `63GRDCOM` | BIF | s0.3 | `CheckSkillLT(Protagonist,15,Bluff)` | 36188 |
| `63VESE` | BIF | s41.0 | `CheckSkillGT(Protagonist,9,Intimidate)` | 38165 |
| `63VESE` | BIF | s41.1 | `CheckSkillGT(Protagonist,9,Diplomacy)` | 38166 |
| `63VESE` | BIF | s41.2 | `CheckSkillGT(Protagonist,9,Bluff)` | 38167 |
| `63YXBU` | override | s5.0 | `CheckSkillGT(Protagonist,14,Diplomacy)` | 36759 |
| `63YXBU` | override | s5.1 | `CheckSkillLT(Protagonist,15,Diplomacy)` | 36760 |
| `63YXBU` | override | s10.0 | `CheckSkillGT(Protagonist,10,Diplomacy)` | 36759 |
| `63YXBU` | override | s10.1 | `CheckSkillLT(Protagonist,11,Diplomacy)` | 36760 |
| `63YXBU` | override | s11.0 | `CheckSkillGT(Protagonist,17,Diplomacy)` | 36759 |
| `63YXBU` | override | s11.1 | `CheckSkillLT(Protagonist,18,Diplomacy)` | 36760 |
| `65YQUOG` | BIF | s2.3 | `CheckSkillGT(Protagonist,13,Intimidate)` | 33663 |
| `65YQUOG` | BIF | s2.4 | `CheckSkillLT(Protagonist,14,Intimidate)` | 33663 |
| `65YQUOG` | BIF | s7.3 | `CheckSkillGT(Protagonist,13,Intimidate)` | 33663 |
| `65YQUOG` | BIF | s7.4 | `CheckSkillLT(Protagonist,14,Intimidate)` | 33698 |
| `65YQUOG` | BIF | s8.3 | `CheckSkillGT(Protagonist,13,Intimidate)` | 33707 |
| `65YQUOG` | BIF | s8.4 | `CheckSkillLT(Protagonist,14,Intimidate)` | 33698 |
| `65YQUOG` | BIF | s11.3 | `CheckSkillGT(Protagonist,13,Intimidate)` | 33714 |
| `65YQUOG` | BIF | s11.4 | `CheckSkillLT(Protagonist,14,Intimidate)` | 33698 |
| `66MORVYN` | BIF | s6.0 | `CheckSkillGT(Protagonist,12,Bluff)` | 35727 |
| `66PUDU` | BIF | s4.0 | `CheckSkillGT(Protagonist,14,Bluff)` | 24579 |
| `66PUDU` | BIF | s4.1 | `CheckSkillLT(Protagonist,15,Bluff)` | 24579 |
| `66PUDU` | BIF | s5.0 | `CheckSkillGT(Protagonist,14,Intimidate)` | 24583 |
| `66PUDU` | BIF | s5.1 | `CheckSkillLT(Protagonist,15,Intimidate)` | 24583 |
| `66PUDU` | BIF | s9.0 | `CheckSkillGT(Protagonist,14,Diplomacy)` | 27267 |
| `66PUDU` | BIF | s9.1 | `CheckSkillLT(Protagonist,15,Diplomacy)` | 27267 |
| `67TORAL` | BIF | s47.2 | `CheckSkillGT(Protagonist,17,Bluff)` | 38375 |
| `67TORAL` | BIF | s47.3 | `CheckSkillGT(Protagonist,17,Bluff)` | 38376 |
| `USEMMAJ` | override | s49.2 | `CheckSkillGT(Protagonist,9,Wilderness_Lore)` | 46430 |
| `USGEOFJ` | override | s77.2 | `CheckSkillGT(Protagonist,9,Wilderness_Lore)` | 46430 |
| `USREIGJ` | override | s42.4 | `CheckSkillGT(Protagonist,10,Knowledge_Arcana)` | 46547 |
| `USREIGJ` | override | s48.0 | `CheckSkillGT(Protagonist,11,Knowledge_Arcana)` | 46563 |
| `USREIGJ` | override | s48.2 | `CheckSkillGT(Protagonist,11,Wilderness_Lore)` | 46565 |
| `USREIGJ` | override | s98.1 | `CheckSkillGT(Protagonist,9,Wilderness_Lore)` | 46430 |
| `USSTSH01` | override | s0.0 | `CheckSkillGT(Protagonist,44,Bluff)` | 46031 |
| `USSTSH01` | override | s0.1 | `CheckSkillGT(Protagonist,14,Bluff)` | 46032 |
| `USSTSH01` | override | s0.1 | `CheckSkillLT(Protagonist,45,Bluff)` | 46032 |
| `USSTSH01` | override | s0.2 | `CheckSkillLT(Protagonist,15,Bluff)` | 46033 |
| `USVEIRJ` | override | s43.3 | `CheckSkillGT(Protagonist,14,Knowledge_Arcana)` | 46829 |
| `USVEIRJ` | override | s43.3 | `CheckSkillGT(Protagonist,11,Bluff)` | 46829 |
| `USVEIRJ` | override | s47.3 | `CheckSkillGT(Protagonist,14,Knowledge_Arcana)` | 46829 |
| `USVEIRJ` | override | s47.3 | `CheckSkillGT(Protagonist,11,Bluff)` | 46829 |
| `USVREKJ` | override | s10.2 | `CheckSkillGT(Protagonist,9,Wilderness_Lore)` | 46430 |
| `USVREKJ` | override | s18.0 | `CheckSkillLT(Protagonist,10,Knowledge_Arcana)` | 47057 |
| `USVREKJ` | override | s18.1 | `CheckSkillGT(Protagonist,9,Knowledge_Arcana)` | 47058 |
| `USVREKJ` | override | s32.2 | `CheckSkillGT(Protagonist,7,Wilderness_Lore)` | 47085 |
| `USVREKJ` | override | s32.3 | `CheckSkillGT(Protagonist,11,Wilderness_Lore)` | 47086 |
| `USVREKJ` | override | s32.3 | `CheckSkillGT(Protagonist,13,Knowledge_Arcana)` | 47086 |
| `USZACKJ` | override | s52.1 | `CheckSkillGT(Protagonist,14,Knowledge_Arcana)` | 47405 |
| `USZACKJ` | override | s52.2 | `CheckSkillGT(Protagonist,14,Knowledge_Arcana)` | 47406 |
| `USZACKJ` | override | s64.3 | `CheckSkillGT(Protagonist,7,Knowledge_Arcana)` | 47422 |
| `USZACKJ` | override | s65.1 | `CheckSkillGT(Protagonist,14,Knowledge_Arcana)` | 47425 |
 
## Индекс диалогов
*Проверки — число `CheckSkill*`/`CheckStat*` по навыкам и характеристикам без Alchemy.
 
| Диалог | Слой | Сост. | Перех. | Реплик | Журнал | Перем. (set/read) | Проверки* | XP | Предметы | EXTERN в |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| `00BAHSH` | override | 13 | 34 | 28 | 0 | 21/12 | 0 | 0 | 7 |  |
| `00SABISW` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `10BLACK` | override | 27 | 59 | 45 | 4 | 8/41 | 2 | 3 | 0 | `10BLANC`, `10KICKSH` |
| `10BLANC` | BIF | 14 | 20 | 9 | 2 | 1/9 | 2 | 2 | 0 | `10BLACK`, `10KICKSH` |
| `10BROGAN` | BIF | 24 | 61 | 56 | 11 | 19/63 | 1 | 7 | 0 |  |
| `10CAT` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `10CRANDA` | BIF | 12 | 30 | 27 | 0 | 5/15 | 0 | 0 | 0 |  |
| `10ELDGUL` | BIF | 6 | 8 | 7 | 0 | 0/2 | 0 | 0 | 0 |  |
| `10FIRTHA` | BIF | 60 | 192 | 185 | 16 | 45/68 | 2 | 6 | 0 |  |
| `10GOHAR` | BIF | 27 | 116 | 116 | 2 | 16/93 | 2 | 0 | 6 |  |
| `10GUTHE` | BIF | 35 | 160 | 158 | 3 | 49/143 | 10 | 1 | 13 |  |
| `10HEDRON` | BIF | 41 | 113 | 107 | 10 | 26/76 | 8 | 4 | 10 |  |
| `10JON` | BIF | 11 | 20 | 17 | 0 | 4/10 | 6 | 0 | 2 | `10REIG` |
| `10JORUN` | BIF | 42 | 82 | 78 | 3 | 30/42 | 0 | 0 | 1 |  |
| `10KEG` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `10KICKSH` | override | 20 | 28 | 10 | 4 | 0/6 | 8 | 4 | 0 | `10BLACK`, `10BLANC` |
| `10MAGDR` | BIF | 20 | 54 | 51 | 2 | 31/78 | 0 | 0 | 0 |  |
| `10REIG` | override | 31 | 82 | 76 | 7 | 16/15 | 9 | 5 | 27 | `10JON` |
| `10SALTY` | BIF | 13 | 13 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `10SCREED` | BIF | 5 | 6 | 5 | 0 | 0/2 | 0 | 0 | 0 |  |
| `11CAHLHY` | BIF | 44 | 177 | 175 | 35 | 67/175 | 9 | 8 | 42 |  |
| `11DEADG` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 | `11KOLUHM` |
| `11DEADS` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 | `11KOLUHM` |
| `11DEAGLE` | BIF | 6 | 11 | 11 | 0 | 7/7 | 0 | 0 | 0 |  |
| `11DEIRD` | override | 37 | 119 | 117 | 4 | 35/104 | 13 | 4 | 4 |  |
| `11DENHAM` | override | 42 | 127 | 103 | 10 | 45/78 | 0 | 10 | 14 | `11RAGNIB` |
| `11DOG` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `11ELYTHA` | BIF | 60 | 272 | 266 | 31 | 37/273 | 26 | 25 | 54 |  |
| `11GARRAD` | override | 16 | 28 | 26 | 2 | 3/3 | 0 | 1 | 2 |  |
| `11GHILLE` | BIF | 15 | 28 | 28 | 0 | 9/24 | 0 | 0 | 0 |  |
| `11JEMEL` | BIF | 10 | 19 | 16 | 0 | 0/8 | 0 | 0 | 0 |  |
| `11KOLUHM` | override | 67 | 191 | 179 | 12 | 17/97 | 7 | 5 | 0 | `11DEADG`, `11DEADS`, `USVEIRJ` |
| `11LOMAN` | BIF | 2 | 4 | 4 | 0 | 0/2 | 0 | 0 | 0 |  |
| `11LUMBAR` | override | 13 | 36 | 36 | 4 | 6/22 | 0 | 0 | 0 |  |
| `11MAXIEL` | BIF | 12 | 17 | 13 | 0 | 5/4 | 0 | 0 | 0 | `11URBEKS` |
| `11OSWALD` | override | 84 | 637 | 622 | 14 | 201/652 | 0 | 7 | 287 | `60MARALI` |
| `11PHAEN` | BIF | 20 | 47 | 47 | 9 | 10/12 | 2 | 7 | 0 |  |
| `11RAGNIB` | override | 37 | 176 | 160 | 0 | 135/194 | 0 | 0 | 50 | `11DENHAM` |
| `11ULBREC` | override | 73 | 179 | 152 | 19 | 13/49 | 0 | 4 | 0 |  |
| `11URBEKS` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 | `11MAXIEL` |
| `11VALIN` | override | 20 | 56 | 55 | 17 | 15/23 | 4 | 4 | 19 |  |
| `11VEIRA` | override | 31 | 79 | 77 | 11 | 52/21 | 2 | 10 | 19 |  |
| `12ANSON` | BIF | 25 | 46 | 36 | 0 | 8/21 | 0 | 0 | 0 | `12ILLIGM`, `12TARRAN` |
| `12ARCHER` | BIF | 12 | 12 | 1 | 0 | 0/3 | 0 | 0 | 0 |  |
| `12BLACK` | BIF | 6 | 13 | 13 | 2 | 5/10 | 0 | 0 | 0 |  |
| `12BLANC` | BIF | 2 | 2 | 0 | 0 | 0/3 | 0 | 0 | 0 |  |
| `12CAULDE` | BIF | 20 | 91 | 91 | 9 | 20/27 | 5 | 7 | 0 |  |
| `12DRILL` | BIF | 13 | 51 | 51 | 11 | 11/25 | 10 | 11 | 0 |  |
| `12GABLE` | BIF | 24 | 46 | 41 | 12 | 15/13 | 0 | 0 | 3 | `12KADENC` |
| `12HARLES` | BIF | 9 | 28 | 28 | 0 | 0/6 | 0 | 0 | 0 |  |
| `12ILLIGM` | BIF | 10 | 13 | 7 | 0 | 1/1 | 0 | 0 | 0 | `12ANSON`, `12TARRAN` |
| `12ISHER` | override | 15 | 28 | 28 | 5 | 5/13 | 6 | 2 | 6 |  |
| `12KADENC` | BIF | 12 | 17 | 9 | 0 | 3/14 | 0 | 0 | 2 | `12GABLE` |
| `12KEGARC` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 | `12GABLE` |
| `12MENON` | BIF | 10 | 21 | 19 | 0 | 5/5 | 0 | 0 | 0 |  |
| `12MERC` | BIF | 11 | 11 | 1 | 0 | 0/3 | 0 | 0 | 0 |  |
| `12NILES` | override | 22 | 79 | 79 | 31 | 18/21 | 2 | 15 | 24 |  |
| `12NOLAN` | BIF | 28 | 123 | 115 | 0 | 25/59 | 0 | 0 | 0 |  |
| `12OLAP` | BIF | 29 | 54 | 53 | 14 | 9/37 | 0 | 0 | 0 |  |
| `12RECRUI` | BIF | 12 | 12 | 1 | 0 | 0/3 | 0 | 0 | 0 |  |
| `12SHAWFO` | override | 50 | 116 | 99 | 18 | 75/150 | 0 | 12 | 24 |  |
| `12SWIFT` | BIF | 13 | 68 | 68 | 0 | 44/41 | 3 | 0 | 0 |  |
| `12TABARD` | BIF | 7 | 13 | 13 | 1 | 1/2 | 3 | 1 | 0 |  |
| `12TARRAN` | override | 10 | 11 | 1 | 0 | 0/2 | 0 | 0 | 0 | `12ANSON`, `12ILLIGM`, `USREIGJ` |
| `12TARSOL` | BIF | 9 | 9 | 1 | 0 | 0/3 | 0 | 0 | 0 |  |
| `12TRAINE` | BIF | 11 | 11 | 1 | 0 | 0/3 | 0 | 0 | 0 |  |
| `12WEAPON` | BIF | 13 | 31 | 31 | 1 | 25/14 | 0 | 1 | 0 |  |
| `20ARTE` | BIF | 7 | 11 | 11 | 0 | 1/1 | 0 | 0 | 0 |  |
| `20DERETH` | BIF | 35 | 46 | 46 | 8 | 16/12 | 0 | 8 | 0 |  |
| `20EMMA` | override | 34 | 62 | 62 | 8 | 16/13 | 0 | 4 | 11 |  |
| `20GENBO` | BIF | 6 | 6 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `20GENVIL` | BIF | 12 | 12 | 0 | 0 | 0/12 | 0 | 0 | 0 |  |
| `20KAITLN` | BIF | 37 | 52 | 52 | 14 | 19/22 | 0 | 4 | 1 |  |
| `20MYSON` | BIF | 4 | 5 | 5 | 0 | 0/0 | 0 | 0 | 0 |  |
| `20NEWDER` | override | 21 | 44 | 43 | 10 | 15/10 | 0 | 9 | 2 |  |
| `20NEWEMM` | override | 39 | 79 | 74 | 17 | 35/53 | 0 | 4 | 12 |  |
| `20NEWKAT` | BIF | 26 | 56 | 56 | 17 | 21/22 | 2 | 7 | 0 |  |
| `20NEWMYS` | BIF | 16 | 20 | 19 | 4 | 2/1 | 0 | 2 | 0 |  |
| `20NEWSAB` | BIF | 20 | 41 | 40 | 6 | 8/12 | 0 | 7 | 0 |  |
| `20NEWVRK` | override | 24 | 57 | 55 | 2 | 2/12 | 11 | 2 | 0 | `USEMMAJ` |
| `20ORCGRD` | BIF | 6 | 9 | 9 | 0 | 2/1 | 0 | 0 | 0 |  |
| `20ORCWAR` | BIF | 2 | 2 | 2 | 0 | 0/0 | 0 | 0 | 0 |  |
| `20RIKI` | override | 52 | 129 | 129 | 12 | 21/95 | 0 | 6 | 0 |  |
| `20SABRIN` | BIF | 16 | 25 | 25 | 7 | 12/8 | 0 | 5 | 0 |  |
| `20TORAK` | override | 32 | 63 | 62 | 6 | 14/13 | 3 | 0 | 0 |  |
| `20VREK` | BIF | 16 | 30 | 30 | 5 | 2/7 | 0 | 3 | 0 |  |
| `21GAERNT` | BIF | 5 | 9 | 9 | 3 | 0/0 | 0 | 0 | 0 |  |
| `21XUKI` | override | 20 | 57 | 57 | 22 | 2/0 | 21 | 23 | 6 |  |
| `30DEKGOB` | BIF | 2 | 4 | 4 | 0 | 0/0 | 0 | 0 | 0 |  |
| `30ENNELI` | override | 43 | 92 | 78 | 17 | 23/48 | 0 | 9 | 11 | `USVEIRJ` |
| `30GOBKRU` | override | 39 | 81 | 75 | 12 | 16/31 | 2 | 9 | 11 |  |
| `30GOBPON` | override | 17 | 79 | 74 | 18 | 16/24 | 0 | 7 | 14 | `USVREKJ` |
| `30GOBVUN` | override | 20 | 43 | 40 | 2 | 3/0 | 6 | 2 | 0 |  |
| `30GOBWLP` | BIF | 2 | 4 | 4 | 0 | 0/0 | 0 | 0 | 0 |  |
| `30HOBDGU` | BIF | 4 | 16 | 14 | 1 | 9/3 | 0 | 1 | 0 |  |
| `30ILQUOG` | BIF | 7 | 17 | 13 | 0 | 7/4 | 0 | 0 | 0 |  |
| `30OGRGAR` | BIF | 7 | 16 | 14 | 6 | 11/3 | 2 | 0 | 0 |  |
| `30REST` | BIF | 1 | 3 | 3 | 0 | 0/0 | 0 | 0 | 0 |  |
| `30TEQUOG` | BIF | 7 | 17 | 13 | 0 | 7/4 | 0 | 0 | 0 |  |
| `30VNGOBC` | BIF | 2 | 4 | 4 | 0 | 0/0 | 0 | 0 | 0 |  |
| `30VUNGOB` | BIF | 2 | 4 | 4 | 0 | 0/0 | 0 | 0 | 0 |  |
| `30YQUOG` | override | 43 | 83 | 75 | 4 | 6/19 | 0 | 2 | 5 |  |
| `31BRASTO` | BIF | 34 | 113 | 103 | 12 | 18/69 | 0 | 1 | 0 | `30ENNELI` |
| `31BUGGUT` | override | 24 | 36 | 25 | 0 | 4/1 | 7 | 2 | 1 | `31SHERIN` |
| `31SHERIN` | BIF | 8 | 8 | 0 | 0 | 0/2 | 0 | 0 | 0 | `31BUGGUT` |
| `40BDAWN` | override | 16 | 70 | 65 | 3 | 8/44 | 21 | 2 | 0 |  |
| `40BDCULT` | BIF | 11 | 41 | 38 | 0 | 0/4 | 0 | 0 | 0 |  |
| `40DOGWLD` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `40GBLKA` | BIF | 21 | 101 | 98 | 37 | 100/146 | 6 | 28 | 7 |  |
| `40GENAND` | BIF | 5 | 6 | 0 | 0 | 2/4 | 0 | 0 | 0 |  |
| `40GIAFOM` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `40ILIUM` | BIF | 34 | 116 | 99 | 9 | 53/46 | 20 | 3 | 0 |  |
| `40ODEA` | BIF | 21 | 81 | 77 | 3 | 17/22 | 12 | 0 | 0 |  |
| `40WOLFWI` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `40YURST` | override | 26 | 90 | 84 | 17 | 50/103 | 0 | 17 | 24 |  |
| `41ALTAR` | override | 14 | 51 | 43 | 9 | 13/22 | 28 | 9 | 0 |  |
| `41AOCHA` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41AURILW` | BIF | 24 | 69 | 56 | 0 | 2/14 | 12 | 0 | 0 |  |
| `41BEARPO` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41CATHIN` | BIF | 10 | 19 | 14 | 1 | 2/13 | 0 | 0 | 0 |  |
| `41CMOLAP` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41CMOLB1` | BIF | 13 | 19 | 0 | 0 | 0/12 | 0 | 0 | 0 | `41CMOLB2` |
| `41CMOLB2` | BIF | 8 | 14 | 0 | 0 | 0/0 | 0 | 0 | 0 | `41CMOLB1` |
| `41CMOLML` | BIF | 4 | 4 | 2 | 0 | 0/0 | 0 | 0 | 0 | `41CMOLB1` |
| `41DEER` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41DOOMGD` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41GENNEC` | BIF | 7 | 14 | 10 | 0 | 0/1 | 0 | 0 | 0 |  |
| `41GENPRI` | BIF | 13 | 43 | 25 | 12 | 1/4 | 0 | 0 | 0 |  |
| `41GOLEIC` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41INGRAT` | BIF | 28 | 54 | 47 | 10 | 10/12 | 0 | 3 | 6 | `41RAHM`, `50NWSOLD` |
| `41LUSOLD` | BIF | 4 | 4 | 0 | 0 | 0/2 | 0 | 0 | 0 |  |
| `41LYSAR` | BIF | 32 | 125 | 114 | 9 | 89/127 | 3 | 12 | 0 |  |
| `41NATE` | BIF | 33 | 182 | 168 | 68 | 150/369 | 0 | 34 | 35 |  |
| `41NICK` | override | 46 | 104 | 87 | 12 | 35/38 | 0 | 1 | 37 | `41ORIA` |
| `41ONDAB` | BIF | 17 | 51 | 48 | 2 | 8/22 | 0 | 0 | 0 |  |
| `41ORIA` | BIF | 11 | 22 | 14 | 9 | 13/6 | 1 | 0 | 0 |  |
| `41PAINT` | BIF | 2 | 29 | 29 | 0 | 19/23 | 0 | 0 | 0 |  |
| `41RAHM` | BIF | 11 | 19 | 15 | 4 | 2/3 | 0 | 0 | 0 | `41INGRAT` |
| `41RENGR` | BIF | 4 | 11 | 11 | 0 | 0/1 | 0 | 0 | 0 |  |
| `41RMRHZ` | BIF | 10 | 174 | 174 | 0 | 538/239 | 7 | 8 | 0 |  |
| `41SHERI` | BIF | 21 | 199 | 195 | 23 | 127/246 | 0 | 0 | 0 |  |
| `41TALISM` | BIF | 10 | 10 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41TEMLEV` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `41XHAAN` | override | 24 | 99 | 98 | 17 | 29/99 | 15 | 8 | 0 |  |
| `41ZACK` | override | 49 | 217 | 207 | 20 | 143/147 | 10 | 15 | 8 |  |
| `50AGOG` | BIF | 10 | 20 | 15 | 0 | 1/1 | 1 | 0 | 1 | `50HANNU`, `50LIMHA` |
| `50BARLD` | BIF | 5 | 9 | 7 | 0 | 3/3 | 0 | 0 | 0 |  |
| `50CARITA` | override | 7 | 19 | 18 | 3 | 0/9 | 0 | 0 | 0 |  |
| `50CARYNA` | BIF | 12 | 56 | 53 | 20 | 20/77 | 1 | 0 | 0 |  |
| `50CHILD` | BIF | 8 | 18 | 15 | 0 | 0/0 | 10 | 0 | 10 |  |
| `50GHO` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `50GNTFO` | override | 6 | 6 | 0 | 0 | 0/0 | 0 | 1 | 0 | `50THVARA` |
| `50HADBRU` | override | 6 | 13 | 9 | 4 | 1/5 | 2 | 0 | 0 | `USXHAAJ` |
| `50HANNU` | override | 9 | 9 | 4 | 0 | 1/1 | 0 | 0 | 0 | `50AGOG`, `50LIMHA` |
| `50HGHOST` | override | 19 | 31 | 26 | 8 | 8/18 | 14 | 2 | 1 |  |
| `50HUNTER` | BIF | 9 | 20 | 19 | 2 | 2/8 | 0 | 0 | 0 |  |
| `50ISAIR` | BIF | 15 | 18 | 4 | 2 | 4/3 | 0 | 0 | 0 | `50MADAE` |
| `50JARI` | BIF | 16 | 65 | 64 | 4 | 12/45 | 0 | 3 | 6 |  |
| `50KURTTU` | override | 14 | 61 | 60 | 20 | 10/37 | 0 | 1 | 0 |  |
| `50KYOSTI` | BIF | 10 | 12 | 12 | 1 | 1/1 | 0 | 0 | 1 |  |
| `50LEEVI` | override | 10 | 35 | 33 | 0 | 9/21 | 0 | 0 | 0 |  |
| `50LIMHA` | override | 42 | 118 | 107 | 4 | 19/37 | 7 | 8 | 5 | `50AGOG`, `50HANNU`, `USPAIRJ` |
| `50MADAE` | BIF | 6 | 6 | 1 | 0 | 0/0 | 0 | 0 | 0 | `50ISAIR` |
| `50NWSOLD` | BIF | 2 | 2 | 1 | 0 | 0/0 | 0 | 0 | 0 | `41INGRAT` |
| `50NYM` | override | 17 | 36 | 32 | 6 | 6/10 | 0 | 0 | 0 |  |
| `50PAIRI` | override | 25 | 115 | 114 | 3 | 59/92 | 13 | 1 | 0 |  |
| `50SUOMA` | override | 38 | 140 | 139 | 23 | 39/55 | 5 | 10 | 16 |  |
| `50TAHVO` | BIF | 18 | 79 | 78 | 9 | 8/21 | 5 | 3 | 3 |  |
| `50THVARA` | override | 11 | 28 | 23 | 6 | 1/3 | 4 | 1 | 0 | `50GNTFO` |
| `50VENLA` | override | 27 | 118 | 117 | 29 | 28/67 | 4 | 14 | 19 |  |
| `50WILX` | BIF | 2 | 2 | 0 | 1 | 0/0 | 1 | 0 | 0 |  |
| `50WITBA` | BIF | 13 | 35 | 34 | 5 | 10/8 | 7 | 4 | 3 |  |
| `51BARUD` | override | 33 | 109 | 103 | 25 | 22/42 | 0 | 8 | 18 | `51HARHOR` |
| `51DARGAB` | override | 22 | 60 | 51 | 14 | 7/14 | 0 | 0 | 0 | `51NARGO`, `USEMMAJ` |
| `51DCLERI` | BIF | 4 | 9 | 8 | 0 | 0/0 | 0 | 0 | 0 |  |
| `51DRAGU` | BIF | 18 | 64 | 62 | 18 | 16/32 | 15 | 4 | 5 |  |
| `51DSOLDI` | BIF | 4 | 8 | 7 | 0 | 0/0 | 0 | 0 | 0 |  |
| `51HARHOR` | BIF | 7 | 13 | 10 | 0 | 3/0 | 0 | 0 | 0 | `51BARUD` |
| `51HARSHO` | override | 16 | 71 | 67 | 7 | 2/6 | 23 | 0 | 0 |  |
| `51NARGO` | BIF | 4 | 4 | 1 | 0 | 0/0 | 0 | 0 | 0 | `51DARGAB` |
| `51ORC` | BIF | 4 | 4 | 3 | 0 | 0/0 | 0 | 0 | 0 |  |
| `51SPE` | BIF | 9 | 17 | 15 | 3 | 2/2 | 1 | 1 | 0 |  |
| `51ZAMA` | override | 12 | 43 | 40 | 1 | 6/4 | 2 | 0 | 3 |  |
| `52ARUMA` | override | 30 | 93 | 83 | 20 | 42/90 | 4 | 4 | 0 | `52DOLON`, `USSERSJ` |
| `52BERED` | BIF | 22 | 78 | 77 | 2 | 8/27 | 0 | 0 | 0 |  |
| `52DLEAD` | BIF | 3 | 6 | 4 | 4 | 2/4 | 0 | 0 | 0 |  |
| `52DOLON` | BIF | 14 | 34 | 29 | 0 | 10/21 | 0 | 0 | 2 | `52ARUMA` |
| `52GOLIR` | BIF | 3 | 5 | 4 | 0 | 0/0 | 0 | 0 | 0 |  |
| `52LMONK` | BIF | 10 | 34 | 31 | 0 | 0/25 | 0 | 0 | 0 |  |
| `52MONK` | BIF | 7 | 29 | 29 | 0 | 0/15 | 0 | 0 | 0 |  |
| `52MOROHE` | override | 31 | 172 | 164 | 3 | 5/52 | 0 | 0 | 0 |  |
| `52NONIN` | override | 16 | 65 | 65 | 12 | 31/51 | 0 | 2 | 15 |  |
| `52SALISA` | override | 41 | 86 | 79 | 16 | 13/45 | 0 | 7 | 0 | `USSERSJ` |
| `52SERSA` | override | 21 | 73 | 73 | 4 | 7/16 | 24 | 3 | 0 |  |
| `52SVALTI` | BIF | 10 | 21 | 21 | 1 | 1/11 | 2 | 0 | 0 |  |
| `52TMONK` | BIF | 3 | 5 | 5 | 0 | 0/1 | 0 | 0 | 0 |  |
| `52VEN` | BIF | 9 | 16 | 15 | 7 | 8/3 | 2 | 0 | 2 |  |
| `52WYRWH` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53ABDOSH` | override | 4 | 5 | 2 | 0 | 1/0 | 1 | 0 | 0 | `53ELDER` |
| `53BEELTH` | BIF | 7 | 14 | 10 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53CELEDR` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53CRADDR` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53DESPGU` | BIF | 13 | 13 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53DROPR` | override | 10 | 19 | 11 | 2 | 1/3 | 0 | 0 | 0 | `53DROSS`, `USXHAAJ` |
| `53DROSS` | BIF | 1 | 3 | 0 | 0 | 0/5 | 0 | 0 | 0 | `53DROPR` |
| `53ECKTAR` | BIF | 3 | 5 | 3 | 0 | 0/0 | 0 | 0 | 0 | `53GALOOM`, `53ZEPH`, `53_OOLAY` |
| `53ELDER` | override | 11 | 20 | 11 | 9 | 2/1 | 3 | 0 | 0 | `53ABDOSH`, `53ZEPH` |
| `53FORGE` | BIF | 4 | 9 | 6 | 0 | 5/1 | 0 | 0 | 5 |  |
| `53GALOOM` | BIF | 4 | 8 | 6 | 0 | 0/0 | 0 | 0 | 0 | `53ELDER`, `53ZEPH`, `53_OOLAY` |
| `53GINAFA` | override | 24 | 53 | 46 | 7 | 4/24 | 0 | 0 | 2 | `53MALAVO` |
| `53GOBFOD` | BIF | 7 | 7 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53GOLIM` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53GOLIMX` | BIF | 4 | 5 | 2 | 2 | 2/3 | 0 | 0 | 2 |  |
| `53HEGGR` | override | 16 | 37 | 31 | 0 | 4/2 | 7 | 0 | 0 | `53MYRVEK`, `53VALAS`, `53WODE` |
| `53IMPHRA` | BIF | 26 | 93 | 85 | 22 | 61/69 | 4 | 0 | 0 | `53LAB` |
| `53KADRES` | BIF | 18 | 57 | 54 | 0 | 10/2 | 0 | 0 | 0 | `53MALAVO` |
| `53LAB` | override | 10 | 25 | 19 | 12 | 2/10 | 0 | 0 | 47 | `53IMPHRA` |
| `53LABX` | override | 10 | 60 | 60 | 47 | 7/31 | 0 | 0 | 177 | `53IMPHRA` |
| `53MALAVO` | override | 57 | 135 | 118 | 13 | 20/73 | 1 | 4 | 0 | `53GINAFA`, `53KADRES`, `53VIIZRA` |
| `53MGOLEM` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53MORHIZ` | BIF | 4 | 7 | 4 | 0 | 0/4 | 1 | 1 | 0 |  |
| `53MYRVEK` | BIF | 15 | 36 | 29 | 0 | 0/0 | 0 | 0 | 0 | `53HEGGR`, `53WODE` |
| `53NADAL` | BIF | 6 | 6 | 0 | 0 | 0/0 | 0 | 0 | 0 | `53SORN` |
| `53OINCHA` | override | 18 | 46 | 41 | 11 | 11/2 | 0 | 4 | 12 |  |
| `53POD` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53SORAPP` | BIF | 7 | 7 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53SORN` | BIF | 26 | 58 | 44 | 0 | 0/24 | 5 | 0 | 0 | `53NADAL` |
| `53SPIGI` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53SPITDR` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `53THRALL` | BIF | 1 | 1 | 0 | 1 | 0/0 | 0 | 0 | 0 |  |
| `53VALAS` | BIF | 7 | 12 | 9 | 0 | 0/0 | 0 | 0 | 0 | `53HEGGR` |
| `53VICISC` | BIF | 1 | 2 | 2 | 0 | 0/0 | 0 | 1 | 2 |  |
| `53VIIZRA` | BIF | 13 | 33 | 27 | 7 | 8/6 | 0 | 0 | 0 | `53MALAVO` |
| `53WODE` | BIF | 11 | 23 | 17 | 0 | 0/0 | 0 | 0 | 0 | `53HEGGR`, `53MYRVEK` |
| `53ZEPH` | BIF | 3 | 4 | 2 | 0 | 0/0 | 0 | 0 | 0 | `53ECKTAR`, `53GALOOM`, `53_OOLAY` |
| `53_OOLAY` | BIF | 4 | 6 | 3 | 0 | 0/0 | 0 | 0 | 0 | `53ECKTAR`, `53GALOOM`, `53ZEPH` |
| `60ASHRA` | override | 24 | 49 | 37 | 1 | 18/10 | 4 | 3 | 0 | `60INHATR` |
| `60CCABAL` | override | 11 | 18 | 17 | 1 | 7/4 | 2 | 1 | 0 |  |
| `60CCABAT` | override | 6 | 10 | 9 | 0 | 6/2 | 0 | 0 | 0 |  |
| `60CHEAP` | BIF | 11 | 31 | 31 | 4 | 12/12 | 1 | 1 | 0 |  |
| `60CONLA2` | override | 34 | 177 | 172 | 38 | 18/160 | 0 | 24 | 4 |  |
| `60DIMINI` | BIF | 5 | 5 | 0 | 0 | 0/0 | 0 | 0 | 0 | `60IMPINI`, `60SASHKT` |
| `60GERBA2` | override | 27 | 122 | 120 | 48 | 43/93 | 0 | 20 | 61 |  |
| `60HIEPHE` | override | 38 | 178 | 164 | 66 | 67/19 | 45 | 2 | 0 | `USVUNAJ` |
| `60IMPINI` | BIF | 6 | 6 | 0 | 0 | 0/0 | 0 | 0 | 0 | `60DIMINI`, `60SASHKT` |
| `60INHATR` | override | 22 | 41 | 32 | 4 | 14/7 | 2 | 3 | 0 | `60ASHRA` |
| `60ISELOR` | override | 55 | 221 | 197 | 3 | 39/122 | 0 | 5 | 0 | `60MADAE` |
| `60JERMS2` | override | 55 | 163 | 144 | 28 | 41/61 | 0 | 18 | 22 | `60NATHA2` |
| `60JESZRA` | override | 13 | 32 | 27 | 2 | 2/1 | 1 | 0 | 0 |  |
| `60KASHRA` | override | 4 | 4 | 0 | 0 | 0/3 | 0 | 0 | 0 | `60ASHRA` |
| `60KATCHM` | BIF | 16 | 45 | 42 | 1 | 5/1 | 0 | 0 | 0 |  |
| `60MADAE` | override | 64 | 114 | 77 | 0 | 5/2 | 5 | 0 | 0 | `60ISELOR`, `61ISAIR`, `64ORRICK` |
| `60MARALI` | BIF | 11 | 50 | 48 | 0 | 0/0 | 0 | 0 | 0 | `11OSWALD` |
| `60MEZROW` | BIF | 8 | 8 | 0 | 0 | 0/8 | 0 | 0 | 0 |  |
| `60MOTHER` | BIF | 51 | 131 | 101 | 36 | 28/52 | 5 | 5 | 0 |  |
| `60NATHA2` | BIF | 42 | 178 | 158 | 38 | 32/99 | 0 | 18 | 24 | `60JERMS2` |
| `60NEOORN` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `60OJAIHA` | override | 52 | 253 | 244 | 4 | 116/175 | 11 | 1 | 3 |  |
| `60PRIES2` | override | 22 | 149 | 149 | 17 | 70/76 | 8 | 0 | 0 |  |
| `60PRIEST` | override | 22 | 153 | 153 | 17 | 70/78 | 8 | 0 | 0 |  |
| `60SASHKT` | BIF | 6 | 6 | 0 | 1 | 1/0 | 0 | 0 | 0 | `60DIMINI`, `60IMPINI` |
| `60SHEEM2` | BIF | 23 | 102 | 99 | 15 | 26/72 | 6 | 0 | 0 |  |
| `60TEINIT` | override | 12 | 51 | 50 | 0 | 12/15 | 5 | 0 | 0 |  |
| `60TREASU` | override | 24 | 143 | 142 | 15 | 63/60 | 8 | 0 | 0 | `NONE` |
| `60VIFANG` | override | 12 | 22 | 21 | 2 | 7/8 | 4 | 1 | 0 |  |
| `60VIFANT` | override | 6 | 10 | 9 | 0 | 6/3 | 0 | 0 | 0 |  |
| `60WRAITN` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `60YTARCH` | override | 11 | 34 | 29 | 0 | 0/6 | 1 | 0 | 0 |  |
| `60YTCHEF` | override | 11 | 41 | 39 | 1 | 1/8 | 0 | 0 | 0 |  |
| `60YTELIT` | override | 16 | 77 | 74 | 0 | 11/14 | 0 | 0 | 0 |  |
| `60YTELST` | override | 15 | 76 | 74 | 0 | 11/13 | 0 | 0 | 0 |  |
| `60YTGRD1` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 | `60YTGRD2` |
| `60YTGRD2` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 | `60YTGRD1` |
| `60YTREGS` | override | 13 | 73 | 71 | 0 | 0/12 | 0 | 0 | 0 |  |
| `60YTREST` | override | 12 | 72 | 71 | 0 | 0/11 | 0 | 0 | 0 |  |
| `61ALCHEM` | BIF | 7 | 11 | 10 | 0 | 6/10 | 2 | 0 | 0 |  |
| `61AMPHIT` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61ARCHON` | BIF | 7 | 44 | 43 | 2 | 22/28 | 6 | 0 | 6 |  |
| `61BRIDGE` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61CITADE` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61EMBASS` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61GENFLA` | BIF | 9 | 20 | 18 | 6 | 2/15 | 0 | 0 | 0 |  |
| `61GENPRI` | BIF | 21 | 92 | 91 | 0 | 20/50 | 0 | 0 | 0 |  |
| `61GRISHU` | BIF | 5 | 17 | 17 | 3 | 0/0 | 0 | 0 | 0 |  |
| `61HELHOU` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61ISAIR` | override | 92 | 152 | 111 | 0 | 74/9 | 10 | 0 | 0 | `60MADAE`, `64ORRICK` |
| `61IZBEL2` | BIF | 6 | 10 | 9 | 0 | 0/3 | 0 | 0 | 0 |  |
| `61IZBELA` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61JASPER` | BIF | 28 | 89 | 87 | 39 | 16/56 | 0 | 0 | 0 | `61VENOMI` |
| `61LOTHAR` | BIF | 17 | 26 | 17 | 4 | 0/15 | 0 | 0 | 0 | `61PYROS`, `61VENOMI` |
| `61MANDAL` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61NHEERO` | BIF | 62 | 232 | 226 | 62 | 79/231 | 6 | 0 | 21 |  |
| `61PALACE` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61PYROS` | override | 31 | 66 | 50 | 7 | 6/12 | 5 | 0 | 39 | `61LOTHAR`, `61VENOMI` |
| `61RAKSHA` | override | 17 | 55 | 47 | 4 | 12/15 | 5 | 0 | 0 | `USVREKJ` |
| `61THORAS` | BIF | 20 | 51 | 48 | 10 | 16/10 | 4 | 0 | 0 |  |
| `61THRONE` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61TROLL` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `61VENOMI` | BIF | 24 | 32 | 14 | 3 | 3/13 | 0 | 0 | 0 | `61JASPER`, `61LOTHAR`, `61PYROS` |
| `61ZILTYO` | BIF | 10 | 22 | 21 | 6 | 1/0 | 0 | 0 | 0 |  |
| `62ELVES` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `62GORG` | BIF | 4 | 9 | 8 | 0 | 2/7 | 0 | 1 | 0 |  |
| `62GUARD` | BIF | 1 | 1 | 0 | 0 | 1/1 | 0 | 0 | 0 |  |
| `62KRATU` | BIF | 33 | 98 | 94 | 2 | 10/3 | 6 | 3 | 1 |  |
| `62MDARF` | BIF | 6 | 10 | 6 | 0 | 1/2 | 0 | 0 | 0 | `62SARALO` |
| `62PUUK` | BIF | 5 | 7 | 3 | 0 | 4/2 | 2 | 0 | 0 |  |
| `62SAABL1` | BIF | 20 | 38 | 34 | 5 | 0/4 | 2 | 0 | 0 |  |
| `62SAABL2` | BIF | 2 | 2 | 1 | 1 | 0/0 | 0 | 0 | 0 |  |
| `62SARALO` | BIF | 1 | 1 | 0 | 1 | 2/0 | 0 | 1 | 0 | `62MDARF` |
| `62SCOUT` | BIF | 2 | 2 | 0 | 0 | 0/2 | 0 | 0 | 0 |  |
| `62TSOL` | BIF | 9 | 17 | 15 | 0 | 10/11 | 0 | 3 | 0 |  |
| `62WTRFAL` | BIF | 5 | 7 | 7 | 3 | 2/3 | 0 | 2 | 4 |  |
| `63CEDRIN` | BIF | 33 | 49 | 49 | 6 | 7/9 | 0 | 1 | 0 |  |
| `63COOK` | BIF | 15 | 25 | 25 | 1 | 7/12 | 0 | 0 | 0 |  |
| `63DRACE` | BIF | 19 | 44 | 44 | 0 | 5/7 | 2 | 0 | 0 |  |
| `63DROTH` | BIF | 15 | 29 | 29 | 5 | 0/3 | 0 | 3 | 0 |  |
| `63ERADRU` | BIF | 14 | 45 | 45 | 3 | 3/10 | 0 | 1 | 1 |  |
| `63FFMNK` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `63FYNNE` | BIF | 8 | 8 | 8 | 1 | 0/3 | 0 | 1 | 0 | `63TASHA` |
| `63GARUK` | BIF | 12 | 30 | 30 | 1 | 1/1 | 0 | 0 | 0 |  |
| `63GBEESC` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `63GENBO` | BIF | 6 | 6 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `63GLABS1` | override | 19 | 50 | 49 | 11 | 5/22 | 0 | 2 | 0 | `USXHAAJ` |
| `63GRDCOM` | BIF | 9 | 16 | 12 | 7 | 9/1 | 4 | 7 | 0 |  |
| `63GUARD2` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `63GUARDS` | BIF | 3 | 6 | 4 | 0 | 2/0 | 1 | 0 | 0 |  |
| `63JAE` | BIF | 22 | 33 | 33 | 6 | 3/8 | 0 | 1 | 0 |  |
| `63JERRE` | override | 26 | 49 | 48 | 7 | 19/21 | 0 | 7 | 3 | `USXHAAJ` |
| `63KAV` | BIF | 33 | 46 | 46 | 8 | 3/7 | 0 | 1 | 6 |  |
| `63LVLGRD` | BIF | 7 | 13 | 13 | 0 | 2/1 | 0 | 0 | 0 |  |
| `63NEWCED` | BIF | 60 | 121 | 121 | 20 | 17/22 | 5 | 2 | 0 |  |
| `63NEWJAE` | BIF | 22 | 36 | 36 | 9 | 4/10 | 0 | 1 | 0 |  |
| `63NEWKAV` | BIF | 41 | 68 | 68 | 7 | 4/20 | 0 | 1 | 6 |  |
| `63NEWXAV` | BIF | 41 | 81 | 81 | 8 | 12/29 | 0 | 5 | 2 |  |
| `63NEWZAM` | BIF | 41 | 78 | 78 | 6 | 17/30 | 4 | 5 | 2 |  |
| `63PFIN` | BIF | 4 | 4 | 0 | 0 | 0/0 | 0 | 0 | 0 | `63TUTU`, `63YXBU` |
| `63ROGA` | BIF | 40 | 127 | 127 | 16 | 15/31 | 0 | 1 | 0 |  |
| `63TASHA` | BIF | 7 | 7 | 6 | 0 | 0/0 | 0 | 0 | 0 | `63FYNNE` |
| `63TUTU` | override | 5 | 5 | 0 | 0 | 0/0 | 0 | 0 | 0 | `63PFIN`, `63YXBU` |
| `63VASHTI` | BIF | 28 | 60 | 60 | 13 | 13/19 | 0 | 2 | 0 |  |
| `63VESE` | BIF | 58 | 136 | 136 | 12 | 30/35 | 3 | 3 | 3 |  |
| `63VYLU` | BIF | 12 | 24 | 24 | 7 | 4/7 | 0 | 1 | 2 |  |
| `63WRKF` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `63WRKM` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `63XAVIER` | BIF | 41 | 80 | 80 | 6 | 12/21 | 0 | 5 | 2 |  |
| `63YSHA` | BIF | 21 | 39 | 39 | 5 | 8/4 | 0 | 1 | 2 |  |
| `63YXBU` | override | 19 | 29 | 14 | 0 | 3/2 | 6 | 1 | 0 | `63PFIN`, `USXHAAJ` |
| `63ZAEM` | BIF | 26 | 42 | 42 | 6 | 6/6 | 0 | 2 | 4 |  |
| `64GNLAP1` | BIF | 10 | 20 | 20 | 1 | 0/1 | 0 | 0 | 0 |  |
| `64GNLLIB` | BIF | 7 | 19 | 19 | 1 | 0/1 | 0 | 0 | 0 |  |
| `64GOBAP1` | BIF | 14 | 33 | 33 | 1 | 0/1 | 0 | 0 | 0 |  |
| `64GOBAP2` | BIF | 11 | 32 | 32 | 1 | 0/1 | 0 | 0 | 0 |  |
| `64ORRICK` | override | 79 | 141 | 134 | 7 | 29/73 | 0 | 15 | 0 | `60MADAE`, `61ISAIR` |
| `64WEENA` | BIF | 10 | 28 | 28 | 1 | 0/1 | 0 | 0 | 0 |  |
| `65BRUTAI` | override | 1 | 1 | 0 | 1 | 1/0 | 0 | 1 | 0 |  |
| `65COREL` | BIF | 2 | 2 | 0 | 0 | 0/2 | 0 | 0 | 0 |  |
| `65ILLMAT` | BIF | 20 | 22 | 9 | 2 | 3/15 | 0 | 2 | 7 | `65IYTXM` |
| `65IYTXM` | override | 36 | 67 | 50 | 6 | 16/19 | 0 | 5 | 0 | `USEMMAJ`, `USSERSJ`, `USVUNAJ` |
| `65RUCOL` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `65SILVA` | BIF | 2 | 2 | 0 | 0 | 0/2 | 0 | 0 | 0 |  |
| `65SUNE` | BIF | 2 | 2 | 0 | 0 | 0/2 | 0 | 0 | 0 |  |
| `65WORSH` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 2 |  |
| `65WORSH2` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `65WORSH3` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `65WORSH4` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `65XWORSH` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `65YQUOG` | BIF | 25 | 65 | 58 | 0 | 0/3 | 8 | 9 | 0 |  |
| `66BISBE` | BIF | 10 | 19 | 17 | 0 | 0/1 | 0 | 0 | 0 |  |
| `66CHUQ` | BIF | 17 | 29 | 28 | 1 | 1/1 | 2 | 4 | 1 |  |
| `66ELTOB` | BIF | 1 | 1 | 0 | 0 | 1/0 | 0 | 0 | 0 | `NONE` |
| `66MNKST` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `66MORVYN` | BIF | 10 | 18 | 15 | 0 | 1/1 | 1 | 0 | 0 |  |
| `66OROC` | BIF | 3 | 7 | 6 | 0 | 0/0 | 0 | 0 | 0 |  |
| `66PUDU` | BIF | 12 | 21 | 15 | 4 | 1/1 | 6 | 1 | 1 | `66VYXEIN` |
| `66STUB` | BIF | 10 | 22 | 20 | 1 | 4/2 | 0 | 0 | 0 |  |
| `66STUDNT` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `66VYXEIN` | BIF | 3 | 3 | 0 | 0 | 0/0 | 0 | 0 | 0 | `66PUDU` |
| `67BGOLEM` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67BLOOK` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67BRMONK` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67BUVAI` | BIF | 4 | 5 | 3 | 2 | 0/0 | 0 | 2 | 0 |  |
| `67CARL` | BIF | 5 | 5 | 2 | 0 | 3/3 | 0 | 0 | 0 |  |
| `67CHIMER` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67EHAGOB` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67GFEYR` | BIF | 1 | 1 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67HARC` | BIF | 7 | 13 | 11 | 0 | 0/3 | 0 | 0 | 0 |  |
| `67LEMURE` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 |  |
| `67NALAK` | BIF | 2 | 2 | 0 | 1 | 0/0 | 0 | 0 | 0 | `67TRMAL` |
| `67OBBAK` | BIF | 5 | 10 | 9 | 0 | 0/2 | 0 | 0 | 0 |  |
| `67ORMIS` | override | 17 | 29 | 22 | 6 | 6/9 | 0 | 2 | 2 | `USREIGJ`, `USSERSJ`, `USXHAAJ` |
| `67PUDDY` | BIF | 20 | 32 | 31 | 2 | 3/12 | 0 | 2 | 0 |  |
| `67PUSJU` | BIF | 4 | 4 | 0 | 0 | 3/3 | 0 | 0 | 0 |  |
| `67TORAL` | BIF | 52 | 75 | 68 | 3 | 24/16 | 2 | 2 | 0 |  |
| `67TRMAL` | BIF | 2 | 2 | 0 | 0 | 0/0 | 0 | 0 | 0 | `67NALAK` |
| `TEST` | BIF | 2 | 2 | 1 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USALCP01` | override | 14 | 27 | 27 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USEMMAJ` | override | 97 | 205 | 107 | 4 | 150/25 | 3 | 4 | 9 | `20NEWVRK`, `65IYTXM`, `USGEOFJ`, `USPAIRJ`… |
| `USEMMAP` | override | 1 | 2 | 2 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USGEOFJ` | override | 95 | 187 | 99 | 0 | 149/24 | 6 | 0 | 0 | `USEMMAJ`, `USPAIRJ`, `USREIGJ`, `USSERSJ`… |
| `USGEOFP` | override | 2 | 5 | 5 | 0 | 1/2 | 0 | 0 | 0 |  |
| `USLICHAD` | override | 1 | 3 | 3 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USMULTIG` | override | 1 | 2 | 2 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USPAIRJ` | override | 47 | 117 | 54 | 0 | 106/14 | 0 | 0 | 0 | `50LIMHA`, `USEMMAJ`, `USGEOFJ`, `USREIGJ`… |
| `USPAIRP` | override | 1 | 3 | 3 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USREIGJ` | override | 161 | 302 | 149 | 0 | 203/28 | 12 | 0 | 0 | `12TARRAN`, `67ORMIS`, `USEMMAJ`, `USGEOFJ`… |
| `USREIGP` | override | 1 | 3 | 3 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USSERSJ` | override | 39 | 81 | 33 | 7 | 80/37 | 1 | 0 | 0 | `52ARUMA`, `52SALISA`, `65IYTXM`, `67ORMIS`… |
| `USSERSP` | override | 3 | 8 | 8 | 0 | 0/3 | 0 | 0 | 0 |  |
| `USSOULBI` | override | 9 | 97 | 96 | 0 | 36/36 | 0 | 0 | 0 |  |
| `USSTSH01` | override | 7 | 10 | 8 | 0 | 0/0 | 4 | 0 | 0 |  |
| `USVEIRJ` | override | 56 | 115 | 60 | 0 | 96/11 | 4 | 0 | 0 | `11KOLUHM`, `30ENNELI`, `USEMMAJ`, `USGEOFJ`… |
| `USVEIRP` | override | 1 | 3 | 3 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USVREKJ` | override | 52 | 102 | 58 | 0 | 99/11 | 6 | 3 | 4 | `61RAKSHA`, `USEMMAJ`, `USGEOFJ`, `USPAIRJ`… |
| `USVREKP` | override | 1 | 2 | 2 | 0 | 0/0 | 0 | 0 | 0 |  |
| `USVUNAJ` | override | 102 | 166 | 75 | 0 | 84/15 | 0 | 0 | 0 | `60HIEPHE`, `65IYTXM`, `USEMMAJ`, `USGEOFJ`… |
| `USVUNAP` | override | 2 | 6 | 6 | 0 | 0/2 | 0 | 0 | 0 |  |
| `USWISH` | override | 46 | 379 | 368 | 0 | 168/175 | 0 | 0 | 11 |  |
| `USXHAAJ` | override | 49 | 78 | 32 | 2 | 35/12 | 20 | 0 | 0 | `50HADBRU`, `53DROPR`, `63GLABS1`, `63JERRE`… |
| `USXHAAP` | override | 1 | 4 | 4 | 0 | 2/0 | 0 | 0 | 0 |  |
| `USZACKJ` | override | 78 | 128 | 60 | 0 | 82/20 | 4 | 0 | 0 | `USEMMAJ`, `USGEOFJ`, `USPAIRJ`, `USREIGJ`… |
| `USZACKP` | override | 1 | 2 | 2 | 0 | 0/0 | 0 | 0 | 0 |  |
 