# Near Infinity: меню и возможности (по скриншотам пользователя, 2026-12-09)
 
Метки: [F] видно на скриншотах NI (IWD2:EE, `C:\Games\Icewind Dale 2 (ReBuild)`), [?] что делает пункт и формат вывода — не проверено, смотреть в окне. NI — независимый от Atlas источник: резолвит ресурсы по BIF + override (слой, которого нет в `res_registry`).
 
## Game
Open File… (Ctrl-I), Open Game… (Ctrl-O), Refresh Tree (F5), Game Properties…, Preferences… (Ctrl-P), Bookmarked games (IWD2:EE Ctrl+Alt+1; Add current game; Edit bookmarks), Recently opened games, Quit.
 
## File (для выделенного ресурса)
New Resource, Open in New Window, Open Biffed Resource in New Window (неактивно для override-файла), **Find references…** (обратные ссылки на ресурс), Export…, Create zip archive…, Add Copy Of…, Rename…, Delete, Restore backup, **Generate WeiDU changelog**.
 
## Edit
String table (Ctrl-S), BIFF (Ctrl-E).
 
## Search
- StringRef… (Ctrl-L).
- CRE/ITM/SPL/STO/ARE… (Ctrl-F): поиск по полям ресурсов; Find по подстроке resref.
- Advanced Search: Advanced search… (Ctrl+Alt+A), Legacy extended search (deprecated) (Ctrl+Alt+X).
- Text Search: 2DA, BCS, DLG, IDS, INI, LUA.
 
## Tools
- Creature Animation Browser, InfinityAmp, IDS Browser (Ctrl-B), Script Drop Zone (Ctrl-Z), SPLPROT Converter (неактивно), Mass Export (Ctrl-M; экспортирует бинарные файлы), Show Clipboard, Show Debug Console (Ctrl-D), Convert ▸.
- **Check ▸**: Dialogues (All / Override Only), Scripts, For CRE Items Not in Inventory, **For Illegal ResourceRefs…** (использовано: `result.txt`), For Unknown IDS References In ▸, For Corrupted Files…, For Unused Strings, For Illegal SoundRefs in Strings, For Duplicate Strings, For String Encoding Errors, For Illegal Strrefs…, For Unused Files…, For Mis-indexed Effects…, For Invalid Effect Opcodes….
 
## Help
About, Wiki (F1), License, Third-party licenses, Update settings…, Check for updates.
 
## Как использовать в аудите [I]
- Illegal ResourceRefs → кросс-проверка висячих ссылок с учётом BIF (см. `finding_ni_illegal_refs_2026-12-09`).
- Find references → кто ссылается на ресурс (проверка «нет писателя/читателя»).
- Check Scripts / Dialogues / Unused Files / Invalid Effect Opcodes / Mis-indexed Effects — готовые проверки целостности для плана `plan_model_audit`; прогнать и сохранить выводы как эталон T1.
- Generate WeiDU changelog — сверка с WeiDU-логом наших US_* компонентов.
 
## Открытые вопросы
Формат экспорта результатов каждой проверки; не знает ли Illegal ResourceRefs про ключи RT (по данным — не знает: помечает их как отсутствующие).
 