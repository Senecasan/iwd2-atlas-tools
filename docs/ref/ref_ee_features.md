# Возможности IWD2EE / IEex сверх обычной документации Infinity Engine
 
Метки: [F] факт из файла, [I] вывод, [H] гипотеза, [?] неизвестно.
Источники: `Components-IWD2EE.txt`, 47 `.lua` (`1_tables`), `TRIGGER.IDS`, `ACTION.IDS`, `SPLSTATE.IDS`, `STATS.IDS`, `STATE.IDS`, `USONHITI.IDS`, 2 680 BAF и 421 D (`2_logic`). Ванильных IWD2 IDS для сравнения нет, поэтому «чего нет в обычной документации» определяется по названию и по тексту компонентов, а не по diff [?].
 
## 1. Что можно использовать в квестовых скриптах и диалогах
 
| Возможность | Подтверждение | Как применяется в игре | Что нужно для мода |
|---|---|---|---|
| Триггер `IEex_LuaTrigger(S:Chunk*)` (0x40F9) | [F] `TRIGGER.IDS` | `IEex_LuaTrigger("return IEex_HasMeleeWeaponEquipped(Myself)")` — 171 BAF и 30 D используют Lua-вызовы | Писать условия на Lua; функции лежат в `override/IEex_IWD2_State.lua` [F] |
| Действие `IEex_Lua(S:Chunk*)` (326) | [F] `ACTION.IDS` | `DO ~IEex_Lua("IEex_HaveSummonerCast(6155)")~` в `USWISH.D` | То же; в `D` вызывается в блоке `DO` [F] |
| Условия в диалогах через Lua | [F] 30 D содержат `IEex_Lua*`; больше всего `USWISH` (270), `USSOULBI` (94), `52MOROHE` (59) | `IEex_HasDroppableItems(LastTalkedToBy)` в `52MOROHE` | Новые условия реплик с проверкой предметов/партии без новых триггеров |
| Опкод #500 `InvokeLua` | [F] `IEex_Opcode_Patch.lua`: копирует поле RESREF эффекта в строку и вызывает `lua_getglobal` | Эффект может вызвать Lua-функцию | [H] Имя функции берётся из RESREF эффекта; сверить с исходниками IEex |
| Опкоды #501 `ModifyData`, #502 `ScreenEffects` | [F] блоки в `IEex_Opcode_Patch.lua` | `ScreenEffects` регистрирует обработчики (`IEex_AddScreenEffectsGlobal("MEREPLIT", …)`) | [?] точные параметры не выяснены |
| Новые состояния `SPLSTATE` (`ME_*` 181–246, `EX_CALL_ACTION_HOOK_FUNCTION` 250, `EX_CALL_MUTATOR_FUNCTION` 251) | [F] `SPLSTATE.IDS` | Читаются триггером `CheckSpellState` | [?] Какие из них хранят данные, какие — только флаги |
| Статы выше 107 доступны только из Lua | [F] `STATS.IDS`: запись 107 `STATSABOVETHISNUMBERCANONLYBEACCESSEDINLUA` | `CheckStat` по ним из BAF/D неприменим | Читать через Lua-триггер [H] |
| `EX_NO_DIALOGUE` в `STATE.IDS` (0x80103FFF) | [F] | Маска состояний, запрещающих диалог | [?] Где используется |
| `USONHITI.IDS` | [F] ALL, SPIRITCALLER, SPIRITCALLER_HOF, FIST | Список для эффекта «при ударе» | [?] |
| `AddXPVar` + `EXPTABLE.2DA` | [F] см. `claude/ref_2da.md` | Квестовый XP по ключу сложности | [I] Для новых путей выбирать ключ из таблицы |
| `FloatMessage`, `DisplayMessage`, `SetCriticalPathObject`, `OverrideAreaDifficulty` и другие действия из хвоста `ACTION.IDS` | [F] имена | Использование в BAF см. `claude/ref_triggers_actions.md` | [H] Часть может быть ванильной, нужна сверка с IESDP |
 
### Lua-функции, которые игра уже вызывает из BAF/D (28)
[F] Определены в `IEex_IWD2_State.lua`. Смысл — по имени [H].
 
`IEex_IfValidForPartyDialogue` (607), `IEex_HaveSummonerCast` (270), `IEex_IsPartyAIOn` (171), `IEex_HasMeleeWeaponEquipped` (86), `IEex_AllPartyMembersCanBanter` (74), `IEex_HasDroppableItems` (56), `IEex_HasChargeItemInSlot` (45), `IEex_RechargeItemInSlot` (45), `IEex_WasJustDisarmed` (32), `IEex_MatchAOE` (29), `IEex_CheckIsPartyMember` (18), `IEex_WasJustUnlocked` (10), `IEex_IsPartyMemberInitialized`, `IEex_InitializePartyMember`, `IEex_ReplaceItemInSlot`, `IEex_CheckHeightBelow`, `IEex_RemoveMemorizedSpellRES`, `IEex_SetBanter`, `IEex_CheckInventoryItems`, `IEex_RemoveTrapOutline`, `IEex_ReleaseSoulFromInventory`, `IEex_IsCustomTrapDurationExpired`, `IEex_CastStoredTrapSpell`, `IEex_IsDisarmed`, `IEex_SetKillCountToken`, `IEex_StealthTimerExpired`, `IEex_KnowsSpell`, `IEex_TransferInventoryAR5202`.
 
[I] Для вариативности квестов подходят: `IEex_HasDroppableItems`, `IEex_CheckInventoryItems`, `IEex_ReplaceItemInSlot`, `IEex_WasJustUnlocked`, `IEex_WasJustDisarmed`, `IEex_KnowsSpell`, `IEex_CheckIsPartyMember`. Сигнатуры нужно читать в `IEex_IWD2_State.lua` перед использованием [?].
 
## 2. Конфигурация через Lua (подтверждено кодом)
- [F] `EX_XPCAP.lua`: `level_cap = 50`, `xp_cap = -1`; патчит байты в памяти (компонент «Increase the level cap»).
- [F] `EX_FAVCL.LUA`: отключает favored classes; `EX_LVADJ.LUA`: отключает level adjustment; `EX_SKLPT.LUA`: позволяет накапливать больше одного очка навыка. Все три помечены как «Taken from Custom DLL Fixes & Changes v1.5.0 by MindChild».
- [F] `IEex_WEIDU.LUA` и `IEex_TRA.LUA` — генерируемые WeiDU таблицы: `ex_custom_visual_effects` (визуальные эффекты `US…`), `ex_token_male/female`, `ex_tra_NNN` (strref для строк). [I] Новые текстовые строки EE подключаются через эти таблицы; для мода это значит, что `US*`-эффекты и tra-номера заняты.
- [F] В `IEex_IWD2_State.lua` ~11,7 тыс. упоминаний `ex_`: таблицы балансных параметров (`ex_attopp_*` — атаки возможности, `ex_difficulty_attack_bonus`, `ex_item_type_proficiency` и др.). [H] Они задают поведение компонентов EE.
 
## 3. Компоненты EE и их влияние на квесты/диалоги
[F] Из `Components-IWD2EE.txt`. Колонка «Задевает» — ресурсы, которые мод может пересечь.
 
| Компонент | Что делает | Задевает квесты/диалоги |
|---|---|---|
| More Persuasion Options | Добавляет пути Bluff/Diplomacy/Intimidate в диалоги: Torak, Xuki, Guthma, Thvara, Suoma, Limha, Fell Wood (Search/Wilderness Lore), Harshom, Elder Brain, Ojaiha, Severed Hand, финальный бой (5 путей) | Да. Соответствующие D в override: `20TORAK`, `21XUKI`, `50THVARA`, `50SUOMA`, `50LIMHA`, `51HARSHO`, `53ELDER`, `60OJAIHA`, `61ISAIR` (см. `claude/ref_dialogues.md`) |
| NPC Core | Делает вербуемыми Reig, Black Geoffrey, Veira, Emma, Vrek, Vunarg, Zack, Xhaan, Pairi, Sersa; есть баньтеры и интерджекшены | Да. Диалоги в override: `10REIG`, `10BLACK`, `11VEIRA`, `20EMMA`/`20NEWEMM`, `20NEWVRK`, `30GOBVUN`, `41ZACK`, `41XHAAN`, `50PAIRI`, `52SERSA`, плюс `US*J`/`US*P` (присоединение/выход) |
| NPCs gain experience upon joining | Стартовый XP НПС от среднего или 1/5 партии | Нет |
| Revised Battle Square | Награда за ранг — за одну победу; возврат в Battle Square в Главе 5 | Да: `41NICK`, `41ALTAR` в override |
| Add more scrolls to the game | Свитки у Elytharra, Zack, Suoma, Bered, Sheemish | Магазины (STO, не читаются); диалоги `11ELYTHA` (BIF), `41ZACK`, `50SUOMA`, `52BERED` (BIF), `60SHEEM2` (BIF) |
| Add more traps | Больше ловушек, опаснее существующие | Области (ARE, не читаются) [?] |
| Better XP Progression / Enemies give the same XP / Adjust encounter level-scaling | Меняют CR, XP за убийство, версии энкаунтеров | Балансно, не диалоги; влияют на награды путей [I] |
| Creature Revisions, Item Revisions, Spell Revisions, Class Revisions, Race Revisions и др. | Правки существ, предметов, заклинаний, классов, рас | Нужны проверки на совместимость при добавлении новых существ/предметов [I] |
| Key bindings for buffing, Cosmetic GUI, Core | Интерфейс и удобство | Не влияют |
 
## 4. Открытые вопросы
1. [?] Какие записи хвоста `TRIGGER.IDS`/`ACTION.IDS` добавлены EE, а какие ванильные. Нужны ванильные IWD2 IDS.
2. [?] Сигнатуры и побочные эффекты функций из раздела 1 — прочитать в `IEex_IWD2_State.lua` по каждой нужной.
3. [?] Точные параметры опкодов #500–#502 и роль `ME_*` в `SPLSTATE`.
4. [?] Как `IEex_Lua*` в `.D` ведёт себя при компиляции WeiDU (экранирование кавычек, подстановки вроде `Myself`, `USGEOF`). В BAF аргументы встречаются без кавычек, проверить на тестовом D.
5. [?] Какие компоненты EE реально установлены у пользователя (по `Components-IWD2EE.txt` видно только список возможных).
 
## 5. Следующий шаг
Выбрать квест для первой спецификации и аудита вариативности (кандидат из методологии: AR1000 «Docks», связан с «Гоблинами в подвале»). Для него понадобится текстовый экспорт `AR1000.ARE` и CRE/DLG по участникам.
 