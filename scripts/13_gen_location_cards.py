import sqlite3
import os
import json
import traceback
import re

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
OUT_DIR = r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Locations"
os.makedirs(OUT_DIR, exist_ok=True)

def load_json(filename):
    path = os.path.join(r"C:\Games\IWD2_Atlas_Tools\reports", filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

item_names = load_json('item_names_report.json')
cre_names = load_json('cre_names_dialogs_report.json')
dlg_data = load_json('dlg_report.json')
dlg_deep_data = load_json('dlg_deep_report.json')
bcs_report = load_json('bcs_full_report.json')

def get_fallback_name(resref):
    ref = resref.upper()
    if 'BOW' in ref: return 'Лук'
    if 'AROW' in ref: return 'Стрелы'
    if 'BOLT' in ref: return 'Болты'
    if 'BULL' in ref: return 'Пули'
    if 'DART' in ref: return 'Дротики'
    if 'SWDK' in ref: return 'Меч'
    if 'SWDS' in ref or 'WS' in ref: return 'Короткий меч'
    if 'SWDL' in ref: return 'Длинный меч'
    if 'SWDB' in ref: return 'Двуручный меч'
    if 'LD' in ref or 'LEAT' in ref: return 'Кожаная броня'
    if 'CHAN' in ref: return 'Кольчуга'
    if 'PLAT' in ref: return 'Латы'
    if 'SHLD' in ref: return 'Щит'
    if 'CLUB' in ref: return 'Дубина'
    if 'AX1H' in ref: return 'Топор'
    if 'AX2H' in ref: return 'Двуручный топор'
    if 'HAMM' in ref or 'HAMT' in ref: return 'Молот'
    if 'DAGG' in ref: return 'Кинжал'
    if 'MACE' in ref: return 'Булава'
    if 'FLAL' in ref: return 'Цеп'
    if 'SLNG' in ref: return 'Праща'
    if 'SPER' in ref: return 'Копье'
    if 'POTN' in ref: return 'Зелье'
    if 'SCRL' in ref or 'SPWI' in ref or 'SPPR' in ref: return 'Свиток'
    if 'RING' in ref: return 'Кольцо'
    if 'AMUL' in ref: return 'Амулет'
    if 'BOOT' in ref: return 'Сапоги'
    if 'HELM' in ref: return 'Шлем'
    if 'BELT' in ref: return 'Пояс'
    if 'BRAC' in ref: return 'Наручи'
    if 'GLOV' in ref: return 'Перчатки'
    if 'CLOAK' in ref: return 'Плащ'
    if 'GEM' in ref: return 'Драгоценный камень'
    if 'KEY' in ref: return 'Ключ'
    if 'BOOK' in ref: return 'Книга'
    if 'GOB' in ref: return 'Гоблин'
    if 'ORC' in ref: return 'Орк'
    if 'WOLF' in ref: return 'Волк'
    if 'SOLD' in ref: return 'Солдат'
    return resref

def get_item_info(resref, cursor):
    resref = resref.upper()
    try:
        cursor.execute("SELECT name, damage, ac, item_type, enchantment FROM items_stats WHERE resref = ?", (resref,))
        row = cursor.fetchone()
        ench = row['enchantment'] if row else 0
    except sqlite3.OperationalError:
        cursor.execute("SELECT name, damage, ac, item_type FROM items_stats WHERE resref = ?", (resref,))
        row = cursor.fetchone()
        ench = 0
    
    if row:
        name = row['name']
        if not name or name.startswith('Неизвестный'):
            name = get_fallback_name(resref)
        dmg, ac, itype = row['damage'], row['ac'], row['item_type']
        stats = []
        if ench and ench > 0: stats.append(f"+{ench}")
        if dmg: stats.append(f"Урон: {dmg}")
        elif itype in [15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,57,58,69]: stats.append("Урон: базовый")
        if ac != 0: stats.append(f"AC: {ac:+d}")
        elif itype in [2, 8, 9, 60, 67, 68, 32, 33, 34, 35]: stats.append("AC: базовый")
        return name, ", ".join(stats) if stats else "Нет данных"
    return get_fallback_name(resref), "Нет данных (нет .ITM)"

def format_item_coords(x, y):
    if x == 0 and y == 0: return "*Спавнится скриптом*"
    if x == 0 or y == 0: return f"{x}, {y} *(вероятно, скрипт)*"
    return f"{x}, {y}"

def is_service_region(region_name):
    rname = (region_name or '').upper()
    return rname == 'USCUSTOM' or 'TRAP' in rname

def generate_card(area_code, conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM locations WHERE area_code = ?", (area_code,))
    loc = cursor.fetchone()
    if not loc: return

    md = [f"# 🗺️ Локация: {area_code}\n"]

    cursor.execute("SELECT * FROM are_actors WHERE location = ?", (area_code,))
    actors_all = cursor.fetchall()
    
    key_npcs = set()
    active_quests = set()
    
    for a in actors_all:
        cre = a['cre_ref'].upper()
        name = cre_names.get(cre, {}).get('name') or get_fallback_name(cre)
        if not name.startswith('Гоблин') and not name.startswith('Орк') and len(name) > 2:
            key_npcs.add(name)
        if cre in cre_names and cre_names[cre].get('dialog'):
            dlg_file = cre_names[cre]['dialog'].upper()
            if dlg_file in dlg_data:
                for cmd in dlg_data[dlg_file].get('script_logic', []):
                    match = re.search(r'(?:Set)?Global\("([^"]+)"', cmd)
                    if match: active_quests.add(match.group(1))

    bcs_area = bcs_report.get(area_code, {})
    if bcs_area.get('globals_set'):
        for g in bcs_area['globals_set']:
            if isinstance(g, dict) and 'name' in g:
                active_quests.add(g['name'])
    
    prefix = area_code[2:4]
    cursor.execute("SELECT resref FROM stores WHERE resref LIKE ?", (f"{prefix}%",))
    prefix_stores = {s['resref'].upper() for s in cursor.fetchall()}
    
    exact_stores = set()
    
    # 1. Ищем привязку через NPC (если они есть в локации)
    for a in actors_all:
        cre = a['cre_ref'].upper()
        if cre in cre_names and cre_names[cre].get('dialog'):
            dlg = cre_names[cre]['dialog'].upper()
            if dlg in bcs_report:
                for st in bcs_report[dlg].get('start_store', []):
                    exact_stores.add(st.upper())
                    
    # 2. Ищем привязку напрямую через диалоги магазинов (даже если NPC нет в списке)
    for st in prefix_stores:
        if st in bcs_report:
            if st in bcs_report[st].get('start_store', []):
                exact_stores.add(st)

    all_stores = sorted(list(exact_stores | prefix_stores))

    cursor.execute("SELECT COUNT(*) FROM are_ground_items WHERE location = ?", (area_code,))
    item_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM are_containers WHERE location = ?", (area_code,))
    cont_count = cursor.fetchone()[0]

    md.append("## 📌 Краткая сводка для ИИ")
    if key_npcs:
        npcs_str = ", ".join(sorted(list(key_npcs))[:10])
        md.append(f"* **Ключевые NPC:** {npcs_str}")
    if active_quests:
        quests_str = ", ".join(f"`{q}`" for q in sorted(list(active_quests)))
        md.append(f"* **Глобальные переменные (Global/SetGlobal в диалогах и скриптах локации):** {quests_str}")
    if all_stores:
        stores_str = ", ".join(f"[{s}](../Stores/{s}.md)" for s in all_stores)
        md.append(f"* **Магазины:** {stores_str}")
    if item_count > 0 or cont_count > 0:
        md.append(f"* **Объекты:** Предметов на земле: {item_count}, Контейнеров: {cont_count}")
    md.append("")

    map_path = os.path.join(r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Maps", f"{area_code}.png")
    if os.path.exists(map_path):
        md.append(f"![Карта локации](../Maps/{area_code}.png)\n")
        md.append("> 📝 *Примечание: точки на карте соответствуют реальным координатам из файлов игры. Фоновое изображение может иметь неточности (из-за чего точки могут не совпадать с нарисованными объектами).*\n")

    if 'area_type' in loc.keys():
        md.append("## 📍 Свойства локации")
        md.append(f"- **Тип местности:** {loc['area_type'] or 'Неизвестно'}")
        rest_text = "✅ Разрешен" if loc['can_rest'] else "❌ Запрещен"
        md.append(f"- **Отдых:** {rest_text}")
        if loc['area_script']: md.append(f"- **Скрипт зоны:** `{loc['area_script']}`")
        md.append("")

    if bcs_area.get('create_items'):
        md.append(f"## 📦 Спавн предметов (скрипт `{area_code}.BCS`)")
        md.append("> *Эти предметы создаются скриптом зоны в процессе игры.*")
        for item in bcs_area['create_items']:
            item_clean = item.strip().upper()
            name = get_fallback_name(item_clean)
            md.append(f"- {name} (`{item_clean}`)")
        md.append("")
    elif item_count > 0:
        md.append("## 📦 Спавн предметов")
        md.append("> *В локации есть предметы с координатами (0,0), которые создаются скриптами. Файлы скриптов монстров (.BAF) отсутствуют в RAW_DIR, поэтому точный источник лута неизвестен.*")
        md.append("")

    if all_stores:
        md.append("## 🏪 Магазины и Торговцы")
        for s in all_stores:
            note = " *(привязан к NPC)*" if s in exact_stores else ""
            md.append(f"- [**{s}**](../Stores/{s}.md){note}")
        md.append("")

    cursor.execute("SELECT * FROM are_regions WHERE location = ?", (area_code,))
    travel_regs, info_regs = [], []
    for r in cursor.fetchall():
        if is_service_region(r['region_name']): continue
        if r['target_area'] and r['target_area'] not in ("Неизвестно", ""): travel_regs.append(r)
        else: info_regs.append(r)

    if travel_regs:
        md.extend(["## 🚪 Переходы", "| Имя триггера | Целевая зона | Центр триггера (X, Y) |", "|---|---|---|"])
        for r in travel_regs: md.append(f"| {r['region_name']} | [**{r['target_area']}**](./{r['target_area']}.md) | {r['x']}, {r['y']} |")
        md.append("")

    if info_regs:
        md.extend(["## ℹ️ Информационные триггеры", "| Имя триггера | Центр триггера (X, Y) |", "|---|---|"])
        for r in info_regs: md.append(f"| {r['region_name']} | {r['x']}, {r['y']} |")
        md.append("")

    cursor.execute("SELECT * FROM are_doors WHERE location = ?", (area_code,))
    doors = cursor.fetchall()
    if doors:
        md.extend(["## 🚪 Двери и Ловушки", "| Имя | Тип | Координаты (X, Y) | Состояние | Сложность взлома |", "|---|---|---|---|---|"])
        for dr in doors:
            state = "🔒 Заперта" if dr['is_locked'] else "🔓 Открыта"
            if dr['has_trap']: state += " ⚠️ Ловушка"
            lock = str(dr['lock_difficulty']) if dr['is_locked'] else "-"
            pos = f"{dr['x']}, {dr['y']}" if (dr['x'] or dr['y']) else "нет геометрии в ARE"
            md.append(f"| {dr['door_name']} | {dr['entity_type']} | {pos} | {state} | {lock} |")
        md.append("")

    if actors_all:
        md.extend(["## 👾 NPC и Монстры", "| Имя | CRE | Диалог | HP / AC / XP | Координаты (X, Y) |", "|---|---|---|---|---|"])
        for a in actors_all:
            if a['cre_ref'].upper().startswith('USAREAGL'): continue
            cre = a['cre_ref'].upper()
            name = cre_names.get(cre, {}).get('name') or get_fallback_name(cre)
            dialog = f"`{cre_names[cre]['dialog']}`" if cre in cre_names and cre_names[cre].get('dialog') else ""
            cursor.execute("SELECT hp, ac, xp FROM creatures_stats WHERE resref = ?", (cre,))
            stats = cursor.fetchone()
            stats_str = f"HP: {stats['hp']}, AC: {stats['ac']}, XP: {stats['xp']}" if stats else "*Нет данных*"
            md.append(f"| {name} | `{a['cre_ref']}` | {dialog} | {stats_str} | {a['x']}, {a['y']} |")
        md.append("")

    cursor.execute("SELECT * FROM are_ground_items WHERE location = ?", (area_code,))
    items = cursor.fetchall()
    if items:
        md.extend(["## 🗡️ Предметы на земле", "| Название | ResRef | Характеристики | Координаты (X, Y) |", "|---|---|---|---|"])
        for it in items:
            name, stats = get_item_info(it['item_resref'], cursor)
            resref = it['item_resref'].upper()
            name_link = f"[{name}](../Items/{resref}.md)" if len(resref) >= 3 else name
            md.append(f"| {name_link} | `{it['item_resref']}` | {stats} | {format_item_coords(it['x'], it['y'])} |")
        md.append("")

    cursor.execute("SELECT * FROM are_containers WHERE location = ?", (area_code,))
    containers = cursor.fetchall()
    if containers:
        md.append("## 📦 Контейнеры и Сундуки")
        for c in containers:
            md.append(f"### {c['container_name']} (X: {c['x']}, Y: {c['y']})")
            if c['container_idx'] is not None:
                cursor.execute("SELECT * FROM are_container_items WHERE location = ? AND container_idx = ?", (area_code, c['container_idx']))
            else:
                cursor.execute("SELECT * FROM are_container_items WHERE location = ? AND container_name = ?", (area_code, c['container_name']))
            inside = cursor.fetchall()
            if inside:
                md.append("- **Содержимое:**")
                for i in inside:
                    name, stats = get_item_info(i['item_resref'], cursor)
                    resref = i['item_resref'].upper()
                    name_link = f"[{name}](../Items/{resref}.md)" if len(resref) >= 3 else name
                    stats_str = f" ({stats})" if stats != "Нет данных" else ""
                    md.append(f"  - {name_link} (`{i['item_resref']}`){stats_str}")
            else:
                md.append("- *Пусто*")
            md.append("")

    if actors_all and dlg_deep_data:
        md.append("## 📜 Диалоги и Квесты")
        processed_dlgs = set()
        for a in actors_all:
            cre = a['cre_ref']
            if cre in cre_names and cre_names[cre].get('dialog'):
                dlg_file = cre_names[cre]['dialog'].upper()
                if dlg_file in processed_dlgs: continue
                if dlg_file in dlg_deep_data:
                    name = cre_names.get(cre, {}).get('name') or get_fallback_name(cre)
                    md.append(f"- [{name}](../Dialogs/{dlg_file}.md) (полное дерево диалога)")
                    processed_dlgs.add(dlg_file)
        md.append("")

    with open(os.path.join(OUT_DIR, f"{area_code}.md"), 'w', encoding='utf-8') as f:
        f.write("\n".join(md))

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT area_code FROM locations")
    areas = [row[0] for row in cursor.fetchall()]
    print(f"Найдено локаций: {len(areas)}. Начинаем генерацию...")
    for area in areas:
        try: generate_card(area, conn)
        except Exception as e: print(f"[!] ОШИБКА при генерации {area}: {e}")
    conn.close()
    print("Готово!")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()