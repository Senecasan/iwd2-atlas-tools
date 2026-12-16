# Справочник 2DA (325 файлов, `1_tables`)
 
Метки: [F] факт из файла, [I] вывод, [H] гипотеза, [?] неизвестно.
 
## Итоги
- [F] Файлов: 325. Формат заголовка непостоянен (`2DA V1.0`, `2DA<TAB>V1.0`, `2DA_V1.0`, `2DA` без версии у части файлов); разбор строк делался по пробельным разделителям.
- [F] Слой ресурса (BIF/override) в экспорте не указан [?]. Расширения EE по самим 2DA отделить нельзя без ванильных копий.
- [F] Lua EE (`IEex_*.lua`, `EX_*.lua`) читает 16 таблиц через `IEex_2DA*`: ABRACEAD, B3FEATEX, B3FEATS, B3RACE, BAATMKU, BAATNFG, LISTSONG, LISTSPLL, MXSPLBON, MXSPLBRD, MXSPLSOR, QSLOTS, RACERSMD, SKILLS, WSPECIAL, XPLEVEL. Все 16 есть в экспорте.
- [F] Столбец «Назначение» — гипотеза [H] по имени и содержимому. Пусто там, где назначение по имени неочевидно [?]; всего без пометки: 108 файлов. Колонки и значения [F] верны, смысл колонок нужно сверять с IESDP.
 
## Квестовый XP: `EXPTABLE.2DA` ↔ `AddXPVar`
- [F] `EXPTABLE.2DA` содержит 61 ключей вида `Level_<N>_<Сложность>` со значением XP, например `Level_1_Easy` = 300, `Level_2_Easy` = 450.
- [F] В диалогах `AddXPVar("<ключ>", strref)` встречается 709 раз с 55 различными ключами; в BAF — 122 раз с 36 ключами.
- [F] Ключей из D, которых нет в `EXPTABLE`: 4 (`Level_6_Hard_Very_Hard` в 30YQUOG; `Level_6_Medium` в 31BRASTO; `Level_7_ Average` в 40GBLKA; `Level_Nine_Easy` в 50WITBA); из BAF (без учёта регистра): 0. [H] Это опечатки в ключах: при отсутствии ключа начисление XP, вероятно, не происходит; проверить в игре [?].
- [I] Для критерия аудита «награда нового пути сопоставима с боевым» достаточно выбрать ключ из этой таблицы. Правило «XP не зависит от пути» нужно проверить на каждом квесте отдельно [H].
- [H] Значение читается как «XP за событие» для партии. Уточнить по IESDP/поведению игры [?].
 
| Ключ | XP | Использований в D | Диалогов | Использований в BAF |
|---|---:|---:|---:|---:|
| `Level_1_Easy` | 300 | 51 | 10 | 3 |
| `Level_3_Easy` | 375 | 10 | 5 | 0 |
| `Level_1_Average` | 400 | 30 | 6 | 2 |
| `Level_2_Easy` | 450 | 52 | 14 | 0 |
| `Level_3_Average` | 500 | 12 | 4 | 0 |
| `Level_4_Easy` | 525 | 32 | 3 | 1 |
| `Level_5_Easy` | 525 | 14 | 4 | 1 |
| `Level_1_Hard` | 600 | 7 | 2 | 0 |
| `Level_2_Average` | 600 | 20 | 7 | 0 |
| `Level_4_Average` | 700 | 2 | 1 | 0 |
| `Level_5_Average` | 700 | 2 | 2 | 1 |
| `Level_14_Easy` | 750 | 49 | 15 | 0 |
| `Level_3_Hard` | 750 | 14 | 4 | 1 |
| `Level_1_Very_Hard` | 900 | 0 | 0 | 3 |
| `Level_2_Hard` | 900 | 17 | 6 | 0 |
| `Level_14_Average` | 1000 | 21 | 11 | 0 |
| `Level_4_Hard` | 1050 | 4 | 4 | 1 |
| `Level_5_Hard` | 1050 | 2 | 2 | 1 |
| `Level_6_Easy` | 1050 | 0 | 0 | 0 |
| `Level_3_Very_Hard` | 1125 | 0 | 0 | 0 |
| `Level_12_Easy` | 1200 | 79 | 10 | 4 |
| `Level_2_Very_Hard` | 1350 | 0 | 0 | 6 |
| `Level_6_Average` | 1400 | 3 | 2 | 0 |
| `Level_7_Easy` | 1425 | 11 | 2 | 1 |
| `Level_14_Hard` | 1500 | 19 | 12 | 3 |
| `Level_4_Very_Hard` | 1575 | 1 | 1 | 1 |
| `Level_5_Very_Hard` | 1575 | 3 | 1 | 1 |
| `Level_8_Easy` | 1575 | 8 | 2 | 5 |
| `Level_9_Easy` | 1575 | 19 | 5 | 1 |
| `Level_12_Average` | 1600 | 8 | 2 | 4 |
| `Level_10_Easy` | 1725 | 8 | 2 | 0 |
| `Level_7_Average` | 1900 | 14 | 5 | 3 |
| `Level_13_Easy` | 1950 | 2 | 2 | 1 |
| `Level_6_Hard` | 2100 | 7 | 3 | 0 |
| `Level_8_Average` | 2100 | 23 | 3 | 2 |
| `Level_9_Average` | 2100 | 13 | 3 | 6 |
| `Level_14_Very_Hard` | 2250 | 3 | 2 | 0 |
| `Level_10_Average` | 2300 | 5 | 2 | 48 |
| `Level_12_Hard` | 2400 | 15 | 3 | 5 |
| `Level_15_Easy` | 2475 | 2 | 1 | 0 |
| `Level_13_Average` | 2600 | 3 | 2 | 0 |
| `Level_7_Hard` | 2850 | 6 | 2 | 0 |
| `Level_11_Easy` | 2925 | 8 | 3 | 1 |
| `Level_6_Very_Hard` | 3150 | 2 | 1 | 0 |
| `Level_8_Hard` | 3150 | 25 | 3 | 1 |
| `Level_9_Hard` | 3150 | 2 | 1 | 1 |
| `Level_15_Average` | 3300 | 4 | 2 | 0 |
| `Level_10_Hard` | 3450 | 0 | 0 | 0 |
| `Level_12_Very_Hard` | 3600 | 0 | 0 | 2 |
| `Level_11_Average` | 3900 | 13 | 5 | 0 |
| `Level_13_Hard` | 3900 | 5 | 2 | 1 |
| `Level_7_Very_Hard` | 4275 | 11 | 3 | 0 |
| `Level_8_Very_Hard` | 4725 | 15 | 3 | 2 |
| `Level_9_Very_Hard` | 4725 | 0 | 0 | 0 |
| `Level_15_Hard` | 4950 | 2 | 2 | 0 |
| `Level_10_Very_Hard` | 5175 | 1 | 1 | 0 |
| `Level_11_Hard` | 5850 | 3 | 1 | 0 |
| `Level_13_Very_Hard` | 5850 | 0 | 0 | 1 |
| `Level_15_Very_Hard` | 7425 | 5 | 2 | 7 |
| `Level_11_Very_Hard` | 8775 | 0 | 0 | 0 |
| `Level_20_Very_Hard` | 30000 | 0 | 0 | 1 |
 
## Каталог всех 2DA
| 2DA | Строк | Колонок | Колонки (начало) | Default | Lua | Назначение [H] |
|---|---:|---:|---|---|---|---|
| `ABCLASRQ` | 1 | 6 | MIN_STR MIN_DEX MIN_CON MIN_INT MIN_WIS | 0 |  |  |
| `ABCLSMOD` | 50 | 6 | MOD_STR MOD_DEX MOD_CON MOD_INT MOD_WIS | 0 |  |  |
| `ABDCDSRQ` | 1 | 6 | MIN_STR MIN_DEX MIN_CON MIN_INT MIN_WIS | 0 |  |  |
| `ABDCSCRQ` | 1 | 6 | MIN_STR MIN_DEX MIN_CON MIN_INT MIN_WIS | 0 |  |  |
| `ABRACEAD` | 16 | 6 | MOD_STR MOD_DEX MOD_CON MOD_INT MOD_WIS | 0 | IEex_Key_State.lua |  |
| `ABRACERQ` | 16 | 12 | MIN_STR MAX_STR MIN_DEX MAX_DEX MIN_CON | 0 |  |  |
| `ADEAD` | 10 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `ADEADL` | 7 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `ALIGNMNT` | 34 | 9 | L_G L_N L_E N_G N_N | 1 |  | мировоззрения |
| `AREALINK` | 3 | 7 | NUMBER_AREAS AREARESREF1 AREARESREF2 AREARESREF3 AREARESREF4 | NO_AREA |  | связи областей (соседние области по resref) |
| `AREALOAD` | 116 | 2 | LOADSCRN MAPICON | LOAD1000 |  | загрузка/порядок областей |
| `ASUMMO1` | 2 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `ASUMMO2` | 2 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `ASUMMO3` | 2 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `AVALANCH` | 10 | 2 | Frame STRREF | 0 |  |  |
| `B3FEATEX` | 23 | 5 | ID MAX PREREQUISITE_FUNCTION INCREMENTABLE_FUNCTION FEAT_COUNT_OFFSET | * | IEex_Core_State.lua |  |
| `B3FEATS` | 39 | 4 | ID MAX PREREQUISITE_FUNCTION INCREMENTABLE_FUNCTION | * | IEex_Core_State.lua, IEex_IWD2_State.lua |  |
| `B3RACE` | 11 | 2 | STRREF FAVORED_CLASS | * | IEex_Core_State.lua |  |
| `BAATFGT` | 50 | 2 | BASE_ATTACK NUM_ATTACKS | 0 |  |  |
| `BAATMAG` | 50 | 2 | BASE_ATTACK NUM_ATTACKS | 0 |  |  |
| `BAATMKU` | 50 | 2 | BASE_ATTACK NUM_ATTACKS | 0 | IEex_Gui_State.lua, IEex_IWD2_State.lua |  |
| `BAATNFG` | 50 | 2 | BASE_ATTACK NUM_ATTACKS | 0 | IEex_Gui_State.lua, IEex_IWD2_State.lua |  |
| `BACKSTAB` | 1 | 41 | 0 1 2 3 4 | 1 |  | множитель удара в спину |
| `CACHVALD` | 189 | 2 | FILE_NAME MINIMUM_SIZE | 600000000 |  |  |
| `CDOOM` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `CEELEMM` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `CEELEMP` | 20 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `CEELEMW` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `CFELEMP` | 20 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `CFELEMW` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `CHAPTERS` | 8 | 3 | 0 1 2 | NONE |  | главы: тики и строки экранов глав |
| `CHARSND` | 13 | 8 | MALE FEMALE CUSTOM1 CUSTOM2 CUSTOM3 | -1 |  |  |
| `CHARSTR` | 42 | 42 | 1 2 3 4 5 | -1 |  |  |
| `CHPTXT0` | 3 | 5 | 0 1 2 3 4 | NONE |  | тексты экранов глав |
| `CHPTXT1` | 2 | 4 | 0 1 2 3 | NONE |  | тексты экранов глав |
| `CHPTXT2` | 27 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHPTXT3` | 27 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHPTXT4` | 27 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHPTXT5` | 27 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHPTXT6` | 27 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHPTXT7` | 27 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHPTXT8` | 2 | 2 | 0 1 | NONE |  | тексты экранов глав |
| `CHRMODST` | 1 | 80 | 1 2 3 4 5 | 0 |  |  |
| `CLABBA01` | 6 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABBA02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABBA03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABBA04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL01` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL05` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL06` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL07` | 6 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL08` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABCL09` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABDR01` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABDR02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABDR03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABDR04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABFI01` | 6 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABFI02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABFI03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABFI04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABFI05` | 7 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA01` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA02` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA03` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA04` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA05` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA06` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA07` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA08` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMA09` | 10 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABMO01` | 11 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPA01` | 6 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPA02` | 12 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPA03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPA04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPR01` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPR02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPR03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABPR04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABRN01` | 6 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABRN02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABRN03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABRN04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABSR01` | 11 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABTH01` | 6 | 50 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABTH02` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABTH03` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLABTH04` | 6 | 40 | 1 2 3 4 5 | **** |  | классовые способности по уровням (CLAB*) |
| `CLASWEAP` | 50 | 17 | BOW CROSSBOW MISSILE AXE CLUBMACE | 0 |  |  |
| `CLSSRSMD` | 13 | 11 | FIRE COLD ELEC ACID SPELL | 0 |  |  |
| `CREHIDEM` | 7 | 1 | HIDEMOD | 0 |  |  |
| `CRELIGHT` | 13 | 1 | LIGHTMOD | 100 |  |  |
| `CSOUND` | 54 | 1 | LETTER | * |  |  |
| `CWELEMW` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `DONARUMR` | 1 | 1 | VALUE | 0 |  |  |
| `DRMTXT2` | 6 | 2 | 0 1 | NONE |  | тексты снов |
| `DRMTXT3` | 6 | 2 | 0 1 | NONE |  | тексты снов |
| `DRMTXT4` | 6 | 2 | 0 1 | NONE |  | тексты снов |
| `DRMTXT5` | 6 | 2 | 0 1 | NONE |  | тексты снов |
| `DRMTXT6` | 6 | 2 | 0 1 | NONE |  | тексты снов |
| `DRMTXT7` | 6 | 2 | 0 1 | NONE |  | тексты снов |
| `DSMONST` | 7 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | описания монстров |
| `DUALCLAS` | 47 | 6 | FIGHTER CLERIC MAGE THIEF DRUID | 0 |  | правила мультикласса |
| `EFFTEXT` | 3 | 2 | EFFECT_NAME STRREF | -1 |  | тексты эффектов |
| `ENCMOD` | 51 | 1 | ENCUMBRANCE_MOD_PERCENT | 0 |  | модификаторы нагрузки |
| `END` | 16 | 2 | Frame STRREF | 0 |  |  |
| `EXPTABLE` | 61 | 2 | 0 0 | NULL |  | таблица квестового XP для `AddXPVar` (см. ниже) |
| `FATIGMOD` | 101 | 1 | LUCK | -94 |  |  |
| `FEATCLAS` | 50 | 11 | BARBARIAN BARD CLERIC DRUID FIGHTER | 0 |  |  |
| `FEATLVL` | 50 | 1 | FEATS | 0 |  | черты по уровням |
| `FEATS` | 114 | 39 | ID NAMEREF DESCREF BBN BRD | 0 |  | черты: ID, строки, требования |
| `GINSECT` | 2 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `HAIRAASM` | 26 | 1 | HAIRCOLOR | 0 |  | палитры внешности |
| `HAIRDARK` | 26 | 1 | HAIRCOLOR | 0 |  | палитры внешности |
| `HAIRGOLD` | 26 | 1 | HAIRCOLOR | 0 |  | палитры внешности |
| `HAIRGRAY` | 26 | 1 | HAIRCOLOR | 0 |  | палитры внешности |
| `HAIRNORM` | 26 | 1 | HAIRCOLOR | 79 |  | палитры внешности |
| `HAIRTIEF` | 26 | 1 | HAIRCOLOR | 0 |  | палитры внешности |
| `HAIRWOOD` | 26 | 1 | HAIRCOLOR | 0 |  | палитры внешности |
| `HAPPY` | 20 | 3 | GOOD NEUTRAL EVIL | 0 |  | таблица настроения |
| `HELP01` | 6 | 2 | NAMEREF HELPREF | 0 |  | тексты справки |
| `HELP02` | 11 | 2 | NAMEREF HELPREF | 0 |  | тексты справки |
| `HELP03` | 24 | 2 | NAMEREF HELPREF | 0 |  | тексты справки |
| `HELP04` | 16 | 2 | NAMEREF HELPREF | 0 |  | тексты справки |
| `HOWDRAG` | 11 | 2 | Frame STRREF | 0 |  |  |
| `HOWSEER` | 13 | 2 | Frame STRREF | 0 |  |  |
| `HPBARB` | 50 | 3 | SIDES ROLLS MODIFIER | 0 |  | HP/бонусы HP |
| `HPCONBON` | 80 | 4 | OTHER WARRIOR MIN_ROLL REGENERATION_RATE | 0 |  | HP/бонусы HP |
| `HPMONK` | 50 | 3 | SIDES ROLLS MODIFIER | 0 |  | HP/бонусы HP |
| `HPPRS` | 50 | 3 | SIDES ROLLS MODIFIER | 0 |  | HP/бонусы HP |
| `HPROG` | 50 | 3 | SIDES ROLLS MODIFIER | 0 |  | HP/бонусы HP |
| `HPWAR` | 50 | 3 | SIDES ROLLS MODIFIER | 0 |  | HP по уровням (воин-группа) |
| `HPWIZ` | 50 | 3 | SIDES ROLLS MODIFIER | 0 |  | HP по уровням (маг-группа) |
| `IGEFFECT` | 114 | 41 | Effect Sub 1 Sub 2 | * |  |  |
| `INTMOD` | 81 | 4 | LEARN_SPELL MAX_SPELL_LEVEL MAX_SPELLS_PER_LEVEL BONUS_PROFICIENCIES | 0 |  |  |
| `INTOXCON` | 25 | 3 | INTOXICATION_RATE RECOVERY_RATE INTOXICATION_CAP | 0 |  |  |
| `INTOXMOD` | 101 | 2 | LUCK MORALE | 0 |  |  |
| `INTRO` | 20 | 2 | Frame STRREF | 0 |  |  |
| `ISTALKE` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `ITEMABIL` | 30 | 2 | 00ax2h94 1 | 0 |  |  |
| `ITEMEXCL` | 0 | 1 | VALUE | 0 |  | исключения предметов |
| `ITEMTEXT` | 165 | 130 | 1 NUMTYPES TYPE1 3 4 | * |  |  |
| `KITLIST` | 23 | 7 | LOWER MIXED HELP ABILITIES PROFICIENCY | * |  | список кастомизаций (kit) |
| `KITTABLE` | 21 | 7 | HUMAN DWARF GNOME ELF HALF_ELF | * |  | таблица kit |
| `K_B_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_B_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_B_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_B_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_B_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_B_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_B_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_C_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_D_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_F_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_P_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_R_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_D` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_E` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_G` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_H` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_HE` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_HL` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `K_T_HO` | 4 | 1 | KIT | * |  | таблицы по kit/классу (K_*) |
| `LAYHANDS` | 1 | 40 | 1 2 3 4 5 | 0 |  |  |
| `LISTDOMN` | 198 | 10 | CIL CLA CSE CHE COG | 0 |  |  |
| `LISTINNT` | 259 | 1 | INNATE_RESREF | 0 |  |  |
| `LISTMAGE` | 227 | 9 | ABJ CON DIV ENC ILL | 0 |  |  |
| `LISTSHAP` | 24 | 1 | SHAPE_RESREF | 0 |  |  |
| `LISTSONG` | 6 | 1 | SONG_RESREF | 0 | IEex_IWD2_State.lua |  |
| `LISTSPLL` | 447 | 8 | BRD CLR DRD PAL RGR | 0 | IEex_Gui_State.lua |  |
| `LOADHINT` | 41 | 1 | RES_REF | 4294967296 |  |  |
| `LORE` | 40 | 2 | BASE RATE | 1 |  | прирост Lore по классам |
| `LVLFEAT` | 50 | 1 | FEATS | 0 |  |  |
| `MASTAREA` | 113 | 1 | LABEL | value |  | список «мастер-областей» |
| `MIDDLE` | 9 | 2 | Frame STRREF | 0 |  |  |
| `MONCRATE` | 50 | 42 | 0.25 0.5 1 2 3 | 0 |  |  |
| `MONTHS` | 17 | 2 | DAYS NAME | 0 |  |  |
| `MOVIDESC` | 5 | 1 | DESCRIPTION | -1 |  |  |
| `MSUMMO1` | 3 | 3 | RESREF Hit AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMO2` | 4 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMO3` | 5 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMO4` | 3 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMO5` | 3 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMO6` | 4 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMO7` | 2 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MSUMMOM` | 4 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | таблицы призыва |
| `MUSIC` | 33 | 1 | 0 | * |  |  |
| `MXDRDSHP` | 50 | 1 | USES_PER_DAY | 0 |  |  |
| `MXSPLBON` | 69 | 9 | 1 2 3 4 5 | 0 | IEex_IWD2_State.lua | лимиты заклинаний (MXSPL*) |
| `MXSPLBRD` | 50 | 8 | 1 2 3 4 5 | 0 | IEex_Gui_State.lua, IEex_Key_State.lua | лимиты заклинаний (MXSPL*) |
| `MXSPLCLR` | 50 | 9 | 1 2 3 4 5 | 0 |  | лимиты заклинаний (MXSPL*) |
| `MXSPLDRD` | 50 | 9 | 1 2 3 4 5 | 0 |  | лимиты заклинаний (MXSPL*) |
| `MXSPLPAL` | 50 | 6 | 1 2 3 4 5 | 0 |  | лимиты заклинаний (MXSPL*) |
| `MXSPLRGR` | 50 | 6 | 1 2 3 4 5 | 0 |  | лимиты заклинаний (MXSPL*) |
| `MXSPLSOR` | 50 | 9 | 1 2 3 4 5 | 0 | IEex_Gui_State.lua, IEex_Key_State.lua | лимиты заклинаний (MXSPL*) |
| `MXSPLWIZ` | 50 | 9 | 1 2 3 4 5 | 0 |  | лимиты заклинаний (MXSPL*) |
| `PDIALOG` | 25 | 2 | POST_DIALOG_FILE JOIN_DIALOG_FILE | 0 |  |  |
| `PORTCOLR` | 83 | 4 | SKIN HAIR MAJOR MINOR | 37 |  |  |
| `PORTRAIT` | 64 | 1 | REPLACEMENT | MAN2S |  | портреты |
| `PROFS` | 51 | 2 | FIRST_LEVEL RATE | 0 |  |  |
| `PROFSMAX` | 51 | 1 | FIRST_LEVEL | 0 |  |  |
| `QSLOTS` | 11 | 9 | SLOT1 SLOT2 SLOT3 SLOT4 SLOT5 | 100 | IEex_IWD2_State.lua |  |
| `RACERSMD` | 17 | 11 | FIRE COLD ELEC ACID SPELL | 0 | IEex_IWD2_State.lua |  |
| `RACESPAB` | 16 | 1 | SPECIAL_ABILITIES_FILE | * |  |  |
| `RACEXPMD` | 16 | 1 | MOD_XP | 0 |  | множители опыта по расам |
| `RAISDEAD` | 31 | 1 | VALUE | 1000 |  |  |
| `REPMODST` | 1 | 20 | 1 2 3 4 5 | 1000 |  | репутация: модификаторы цен/реакций |
| `REPSTART` | 9 | 1 | VALUE | 10 |  | стартовая репутация по мировоззрению |
| `REPTXT` | 21 | 1 | VALUE | -1 |  | тексты репутации |
| `REPUTATI` | 20 | 9 | KILL_INNOCENT INJURE_INNOCENT STEAL KILL_FIST MONEY_CHURCH | 0 |  | модификаторы по репутации |
| `RETURN` | 11 | 2 | Frame STRREF | 0 |  |  |
| `REVERB` | 19 | 5 | ENVIRONMENT VOLUME DECAY DAMPING REVERB_LEVEL | -1 |  |  |
| `RMODCHR` | 1 | 25 | 1 2 3 4 5 | 0 |  |  |
| `RMODREP` | 1 | 20 | 1 2 3 4 5 | 0 |  |  |
| `RNDTRES` | 95 | 20 | 1 2 3 4 5 | * |  | таблицы случайных сокровищ (RT_*) |
| `RT_FURY` | 847 | 20 | 1 2 3 4 5 | * |  | таблицы сокровищ (Heart of Fury) |
| `RT_NORM` | 847 | 40 | 1 2 3 4 5 | * |  | таблицы сокровищ (обычный режим) |
| `SAVEBRD` | 50 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SAVECNDH` | 5 | 25 | 1 2 3 4 5 | 0 |  | спасброски по классу/расе |
| `SAVECNG` | 5 | 25 | 1 2 3 4 5 | 0 |  | спасброски по классу/расе |
| `SAVEMONK` | 50 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SAVEPRS` | 50 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SAVERACE` | 16 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SAVEROG` | 50 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SAVEWAR` | 50 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SAVEWIZ` | 50 | 3 | FORTITUDE REFLEX WILL | 0 |  | спасброски по классу/расе |
| `SCRPDESC` | 31 | 2 | TITLE DESCRIPTION | -1 |  |  |
| `SCRY` | 9 | 2 | Frame STRREF | 0 |  |  |
| `SHADES` | 11 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `SKILCOST` | 16 | 11 | BBN BRD CLR DRD FTR | 0 |  | стоимость навыков |
| `SKILLBRD` | 31 | 2 | PICK_POCKETS USE_MAGIC_DEVICE | 0 |  |  |
| `SKILLCLS` | 41 | 8 | PICK_POCKETS OPEN_LOCKS FIND_TRAPS MOVE_SILENTLY HIDE_IN_SHADOWS | 0 |  | классовые навыки |
| `SKILLDEX` | 40 | 7 | PICK_POCKETS OPEN_LOCKS FIND_TRAPS MOVE_SILENTLY HIDE_IN_SHADOWS | 0 |  |  |
| `SKILLPTS` | 1 | 11 | BBN BRD CLR DRD FTR | 0 |  | очки навыков по классам |
| `SKILLRAC` | 16 | 8 | PICK_POCKETS OPEN_LOCKS FIND_TRAPS MOVE_SILENTLY HIDE_IN_SHADOWS | 0 |  | расовые бонусы к навыкам |
| `SKILLRNG` | 40 | 1 | STEALTH | 0 |  |  |
| `SKILLS` | 16 | 40 | ID NAME_REF DESC_REF UNTRAINED BBN | 0 | IEex_Core_State.lua, IEex_IWD2_State.lua | навыки: ID, строки, доступность по классам |
| `SKILLSKD` | 31 | 2 | PICK_POCKETS USE_MAGIC_DEVICE | 0 |  | навыки: ID, строки, доступность по классам |
| `SKINAASM` | 29 | 1 | SKINCOLOR | 0 |  | палитры внешности |
| `SKINDARK` | 29 | 1 | SKINCOLOR | 0 |  | палитры внешности |
| `SKINGOLD` | 29 | 1 | SKINCOLOR | 0 |  | палитры внешности |
| `SKINGRAY` | 29 | 1 | SKINCOLOR | 0 |  | палитры внешности |
| `SKINNORM` | 29 | 1 | SKINCOLOR | 83 |  | палитры внешности |
| `SKINTIEF` | 29 | 1 | SKINCOLOR | 0 |  | палитры внешности |
| `SKINWOOD` | 29 | 1 | SKINCOLOR | 0 |  | палитры внешности |
| `SLIZARD` | 6 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `SMONSTE` | 8 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  | призыв монстров (см. префиксы *SUMMO*) |
| `SNDCHANN` | 21 | 3 | VOLUME 3D_SOUND REVERB_LEVEL | 80 |  |  |
| `SPCD_GR` | 2 | 2 | SPELL NUM_PER_DAY | * |  |  |
| `SPCE_D` | 2 | 2 | SPELL NUM_PER_DAY | * |  |  |
| `SPCG_D` | 3 | 2 | SPELL NUM_PER_DAY | * |  |  |
| `SPCHF_GW` | 1 | 2 | SPELL NUM_PER_DAY | * |  |  |
| `SPCH_A` | 1 | 2 | SPELL NUM_PER_DAY | * |  |  |
| `SPCH_T` | 1 | 2 | SPELL NUM_PER_DAY | * |  |  |
| `SPELDESC` | 44 | 1 | DESCRIPTION | -1 |  |  |
| `SPELLS` | 2 | 9 | 1 2 3 4 5 | 0 |  | число заклинаний по уровням (по виду магии) |
| `SPLAUTOP` | 13 | 1 | MAGE_LVL1 | 0 |  |  |
| `SPLBRDKN` | 50 | 8 | 1 2 3 4 5 | 0 |  |  |
| `SPLSRCKN` | 50 | 9 | 1 2 3 4 5 | 0 |  |  |
| `SPONCAST` | 9 | 4 | SplLvl Cure Inflict Summon | 0 |  |  |
| `SPRKLCLR` | 12 | 5 | START FADE1 FADE2 FADE3 FADE4 | 0 |  |  |
| `SRLIST` | 17 | 7 | ROWNAME LOWER MIXED HELP ID | * |  | таблицы SR* |
| `SRTABLE` | 7 | 1 | SRFILE | * |  | таблицы SR* |
| `SR_D` | 3 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SR_E` | 3 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SR_G` | 2 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SR_H` | 3 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SR_HE` | 1 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SR_HF` | 3 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SR_HO` | 1 | 1 | SUBRACE | 0 |  | таблицы SR* |
| `SSHADOW` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `STARTARE` | 6 | 1 | VALUE | BADVAL |  | стартовая область и координаты |
| `STARTPOS` | 6 | 6 | 1 2 3 4 5 | 0 |  | стартовые позиции партии |
| `STATDESC` | 183 | 1 | DESCRIPTION | -1 |  |  |
| `STRMOD` | 101 | 4 | TO_HIT DAMAGE BEND_BARS_LIFT_GATES WEIGHT_ALLOWANCE | 0 |  |  |
| `STRMODEX` | 101 | 4 | TO_HIT DAMAGE BEND_BARS_LIFT_GATES WEIGHT_ALLOWANCE | 0 |  |  |
| `STROLLS` | 1 | 3 | RESREF HitAnimation AreaHitAnimation | 0 |  |  |
| `STRTGOLD` | 11 | 5 | SIDES ROLLS MODIFIER MULTIPLIER BONUS_PER_LEVEL | 0 |  |  |
| `STRTXP` | 5 | 1 | VALUE | 0 |  | опыт/штраф подрас |
| `SUBRACES` | 5 | 5 | PURE_RACE SUBRACE1 SUBRACE2 SUBRACE3 SUBRACE4 | 0 |  |  |
| `THAC0` | 51 | 40 | 1 2 3 4 5 | 0 |  | THAC0 по уровням |
| `TOOLTIP` | 153 | 3 | 1 2 3 | -1 |  |  |
| `TOWER` | 14 | 2 | Frame STRREF | 0 |  |  |
| `TRACKING` | 112 | 2 | StrRef Mod | 19534 |  | следопыт |
| `TRAPSAVE` | 30 | 11 | BARBARIAN BARD CLERIC DRUID FIGHTER | 0 |  |  |
| `WORLDE` | 22 | 2 | 0 1 | * |  |  |
| `WSPATCK` | 6 | 51 | LEVEL1 2 3 4 5 | 0 |  |  |
| `WSPECIAL` | 6 | 2 | HIT DAMAGE | 0 | IEex_IWD2_State.lua |  |
| `XPCAP` | 20 | 1 | VALUE | 8000000 |  | лимит опыта по классам |
| `XPLEVEL` | 11 | 55 | 1 2 3 4 5 | -1 | IEex_Key_State.lua | порог опыта по уровням для каждого класса |
| `YEARS` | 4 | 1 | VALUE | 0 |  |  |
 