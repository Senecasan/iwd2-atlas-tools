# Каталог инструментов (read-only, `C:\Games\IWD2_Atlas_Tools\scripts\`, запуск `py scripts\X.py ...`)
Источник: `engine_semantics_registry` F5–F17 и ход работы 15–16.12 [F].

| Скрипт | Назначение |
|---|---|
| `us_binref.py` v2.1 | `py scripts\us_binref.py $g <out> ИМЯ...` — поиск подстроки (без регистра) в `override` и `data\*.bif`; ≤3 совпадения на пару файл+имя + сводка. НЕ доказывает отсутствие файла (имена ресурсов в BIF — в chitin.key). Для существования: `Get-ChildItem "$g\override" -Force` + NI. `$g="C:\Games\Icewind Dale 2 (ReBuild)"` |
| `us_find_text.py`, `us_dump_rows.py` | поиск по БД (первый ≤4 строки на таблицу; второй — все строки) |
| `us_idscheck.py`, `us_idscheck2.py`, `us_argorder.py`, `us_dlgcheck.py` | проверки IDS-символов, порядка аргументов, строк в override DLG |
| `us_usref.py` v2 | ресурсы US* без внешних ссылок |
| `us_nowriter.py`, `us_nowriter2.py`, `us_varwho.py`, `us_conf.py`, `us_engtext.py`, `us_tlkhist.py` | переменные «нет писателя/читателя», конфликты ресурсов, английские строки, история TLK |
| `63_provenance.py` v4 | снимок реестра ресурсов + snapshot_state (`--export/--links/--game`) |
| `us_shadow.py`, `us_shadow2.py` | затенённые стартовые состояния диалогов |
| `us_banter.py`, `us_banter2.py`, `us_banter3.py` | банеры компаньонов EE |
| `us_luafam.py`, `us_owner_scan.py` | семейства спеллов в IEex_WEIDU.LUA; группировка override по mtime |
| `us_tlktail.py`, `us_tlkdelta.py`, `us_strref_users(2).py` | хвост TLK, дельта размера, пользователи strref |
| `us_rtkeys.py` | ключи RT_NORM/RT_FURY против предметов |
| `us_itm254.py`, `us_itm254b.py` | ITM с опкодом 254 (Dispel specific spell), метки-теги |
| `us_schema.py` | дамп схем `atlas.db` и `atlas_links.db` |
| `merge_links_keep.py`, `snapshot_check.py`, `us_lint_d.py` | перечислены в плане как файлы проекта (содержимое — в старом проекте/на ПК) |

## Ловушки
- PowerShell: `foreach(){} | Out-File` → «empty pipe element»; используй присваивание в переменную.
- Python доставляется как here-string: `$py=@'...'@; Set-Content scripts\x.py $py -Encoding utf8`.
- `Select-Object -First N` и списки примеров — не полный счёт.
- ITM V1/V2: смещение эффектов 0x6A; блок эффекта 48 Б; опкод u16 @+0; Resource @+0x14 (8 Б) [F, сверено с NI].
- Opcode 254 Resource = тег источника, не ссылка на файл (гипотеза-обобщение [H]).
