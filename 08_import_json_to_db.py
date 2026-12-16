import sqlite3
import os
import json
import traceback

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
REPORTS_DIR = r"C:\Games\IWD2_Atlas_Tools\reports"


def load_json(filename):
    path = os.path.join(REPORTS_DIR, filename)
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"[!] ОШИБКА ЧТЕНИЯ {filename}: {e}")
            return {}
    print(f"[-] Внимание: Файл {filename} не найден!")
    return {}


def main():
    print("Подключение к БД...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for tbl in ["locations", "are_regions", "are_actors", "are_doors",
                "are_ground_items", "are_containers", "are_container_items"]:
        cursor.execute(f"DROP TABLE IF EXISTS {tbl}")

    cursor.execute('''CREATE TABLE locations (area_code TEXT PRIMARY KEY, area_type TEXT, can_rest INTEGER, area_script TEXT)''')
    cursor.execute('''CREATE TABLE are_regions (location TEXT, region_name TEXT, target_area TEXT, x INTEGER, y INTEGER)''')
    cursor.execute('''CREATE TABLE are_actors (location TEXT, cre_ref TEXT, x INTEGER, y INTEGER)''')
    cursor.execute('''CREATE TABLE are_doors (location TEXT, door_name TEXT, x INTEGER, y INTEGER, entity_type TEXT, is_locked INTEGER, lock_difficulty INTEGER, has_trap INTEGER)''')
    cursor.execute('''CREATE TABLE are_ground_items (location TEXT, item_resref TEXT, x INTEGER, y INTEGER)''')
    cursor.execute('''CREATE TABLE are_containers (location TEXT, container_name TEXT, x INTEGER, y INTEGER, container_idx INTEGER)''')
    cursor.execute('''CREATE TABLE are_container_items (location TEXT, container_name TEXT, item_resref TEXT, container_idx INTEGER)''')
    conn.commit()

    # 1. Локации
    props = load_json('are_properties.json')
    for area, info in props.items():
        cursor.execute('''INSERT OR REPLACE INTO locations (area_code, area_type, can_rest, area_script)
                          VALUES (?, ?, ?, ?)''',
                       (area, info.get('area_type', ''), 1 if info.get('can_rest') else 0,
                        info.get('area_script', '')))
    print(f"[+] Локаций: {len(props)}")

    # 2. Переходы — с диагностикой
    regions = load_json('regions_report.json')
    n_areas = len(regions)
    n_entries = sum(len(v) for v in regions.values() if isinstance(v, list))
    print(f"[i] regions_report.json: областей={n_areas}, записей={n_entries}")

    reg_count = 0
    for area, regs in regions.items():
        if not isinstance(regs, list):
            continue
        for r in regs:
            cursor.execute('''INSERT INTO are_regions (location, region_name, target_area, x, y)
                              VALUES (?, ?, ?, ?, ?)''',
                           (area, r.get('name', ''), r.get('target_area', ''),
                            r.get('x', 0), r.get('y', 0)))
            reg_count += 1
    print(f"[+] Переходов вставлено: {reg_count}")

    cursor.execute("SELECT COUNT(*) FROM are_regions")
    db_regions = cursor.fetchone()[0]
    if db_regions != reg_count:
        print(f"[!] ВНИМАНИЕ: в БД {db_regions}, ожидалось {reg_count} — расхождение!")
    else:
        print(f"[i] Проверка БД: are_regions содержит {db_regions} записей ✓")

    # 3. NPC
    actors = load_json('are_actors_report.json')
    act_count = 0
    for area, acts in actors.items():
        for a in acts:
            cursor.execute('''INSERT INTO are_actors (location, cre_ref, x, y)
                              VALUES (?, ?, ?, ?)''',
                           (area, a['cre_ref'], a['x'], a['y']))
            act_count += 1
    print(f"[+] NPC: {act_count}")

    # 4. Двери
    doors_are = load_json('are_doors_report.json')
    door_count = 0
    for area, d_list in doors_are.items():
        for dr in d_list:
            cursor.execute('''INSERT INTO are_doors (location, door_name, x, y, entity_type, is_locked, lock_difficulty, has_trap)
                              VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                           (area, dr['name'], dr['x'], dr['y'], dr['type'],
                            1 if dr['is_locked'] else 0, dr['lock_diff'],
                            1 if dr['has_trap'] else 0))
            door_count += 1
    print(f"[+] Дверей: {door_count}")

    # 5. Предметы на земле
    ground = load_json('are_ground_items_report.json')
    gi_count = 0
    for area, items in ground.items():
        for it in items:
            cursor.execute('''INSERT INTO are_ground_items (location, item_resref, x, y)
                              VALUES (?, ?, ?, ?)''',
                           (area, it['resref'], it['x'], it['y']))
            gi_count += 1
    print(f"[+] Предметов на земле: {gi_count}")

    # 6. Контейнеры
    conts = load_json('are_containers_report.json')
    c_count = 0
    ci_count = 0
    for area, clist in conts.items():
        for c in clist:
            cursor.execute('''INSERT INTO are_containers (location, container_name, x, y, container_idx)
                              VALUES (?, ?, ?, ?, ?)''',
                           (area, c['name'], c['x'], c['y'], c.get('idx')))
            c_count += 1
            for inv_item in c.get('inventory', []):
                cursor.execute('''INSERT INTO are_container_items (location, container_name, item_resref, container_idx)
                                  VALUES (?, ?, ?, ?)''',
                               (area, c['name'], inv_item, c.get('idx')))
                ci_count += 1
    print(f"[+] Контейнеров: {c_count} (предметов внутри: {ci_count})")

    conn.commit()
    conn.close()
    print("\n[+] База данных успешно обновлена!")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\n--- КРИТИЧЕСКАЯ ОШИБКА ---")
        traceback.print_exc()
