import sqlite3
import os
import re

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
OUT_DIR = r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Items"
os.makedirs(OUT_DIR, exist_ok=True)

ITEM_TYPES = {
    0: "Разное", 1: "Амулет", 2: "Броня", 3: "Пояс", 4: "Сапоги",
    5: "Стрелы", 6: "Наручи", 7: "Перчатки", 8: "Шлем", 9: "Ключ",
    10: "Зелье", 11: "Кольцо", 12: "Свиток", 13: "Щит", 14: "Пули",
    15: "Лук", 16: "Арбалет", 17: "Кинжал", 18: "Алебарда", 19: "Цеп",
    20: "Булава", 21: "Моргенштерн", 22: "Длинный меч", 23: "Короткий меч",
    24: "Скимитар", 25: "Двуручный меч", 26: "Боевой молот", 27: "Копье",
    28: "Посох", 29: "Дубина", 30: "Жезл", 31: "Книга", 32: "Большой щит",
    33: "Средний щит", 34: "Малый щит", 35: "Щит",
    57: "Двуручный меч", 60: "Кожаный доспех", 69: "Специальное оружие"
}

WEAPON_TYPES = [15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 57, 58, 69]

NAME_TO_TYPES = {
    'Меч': [22, 23, 24, 25, 57],
    'Копье': [27],
    'Топор': [15, 18],
    'Молот': [26],
    'Кинжал': [17],
    'Булава': [20],
    'Дубина': [29],
    'Цеп': [19],
    'Лук': [15],
    'Арбалет': [16],
    'Посох': [28]
}

def clean_text(text):
    if not text: return ""
    return re.sub(r'[|\r\n\t]', '', text).strip()

def get_fallback_name(resref):
    ref = resref.upper()
    # ВАЖНО: Сначала проверяем BOW, чтобы BOWS не попадал под WS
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

def generate_item_cards():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM items_stats")
    items = cursor.fetchall()
    print(f"Найдено предметов со статами в БД: {len(items)}. Генерация...")

    for item in items:
        resref = item['resref']
        name = clean_text(item['name'])
        
        if not name or name.startswith('Неизвестный'):
            name = get_fallback_name(resref)
            
        item_type_id = item['item_type']
        item_type_str = ITEM_TYPES.get(item_type_id, f"Тип {item_type_id}")
        
        weight = item['weight']
        price = item['price']
        ac = item['ac']
        damage = item['damage']
        effects = item['effects']
        enchant = item['enchantment']

        # --- ЛОГИКА ПРИМЕЧАНИЙ ДЛЯ МОДДЕРА ---
        notes = []
        
        if item_type_id in WEAPON_TYPES and not damage:
            notes.append("У этого оружия не задан стандартный урон в файле `.ITM`. Скорее всего, оно наносит урон через магические эффекты или является специальным предметом.")
            
        for n_key, valid_types in NAME_TO_TYPES.items():
            if n_key in name and item_type_id not in valid_types:
                notes.append(f"Название предмета («{name}») не совпадает с его типом в файле («{item_type_str}»). Игра может использовать механику типа «{item_type_str}» для этого предмета.")
                break
        # -------------------------------------

        md = []
        md.append(f"# 🗡️ Предмет: {name}")
        md.append(f"**ResRef:** `{resref}`\n")
        
        md.append("## 📊 Характеристики (из файла .ITM)")
        md.append(f"* **Тип:** {item_type_str}")
        md.append(f"* **Вес:** {weight} фнт.")
        md.append(f"* **Базовая цена:** {price} золотых")
        
        if enchant > 0:
            md.append(f"* **Зачарование:** +{enchant}")
        if damage:
            md.append(f"* **Урон:** {damage}")
        if ac != 0:
            md.append(f"* **Класс брони (AC):** {ac:+d}")
        if effects:
            md.append(f"* **Магические эффекты:** {effects}")
            
        if notes:
            md.append("\n> **📝 Примечание для моддера:**")
            for note in notes:
                md.append(f"> *{note}*")
            
        md.append("")
        md.append("## 📍 Где найти")
        md.append("*Информация о локациях, где можно найти этот предмет, появится на следующем этапе.*\n")

        out_path = os.path.join(OUT_DIR, f"{resref}.md")
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(md))

    # Честные заглушки для отсутствующих файлов
    print("Поиск предметов в локациях без файлов .ITM...")
    cursor.execute("SELECT DISTINCT item_resref FROM are_ground_items")
    ground_refs = [row[0] for row in cursor.fetchall()]
    cursor.execute("SELECT DISTINCT item_resref FROM are_container_items")
    cont_refs = [row[0] for row in cursor.fetchall()]
    
    all_loc_items = set(ground_refs + cont_refs)
    missing_count = 0

    for resref in all_loc_items:
        if not resref: continue
        resref = resref.upper()
        out_path = os.path.join(OUT_DIR, f"{resref}.md")
        
        cursor.execute("SELECT 1 FROM items_stats WHERE resref = ?", (resref,))
        if cursor.fetchone(): continue 

        name = get_fallback_name(resref)

        md = []
        md.append(f"# 🗡️ Предмет: {name}")
        md.append(f"**ResRef:** `{resref}`\n")
        md.append("## 📊 Характеристики")
        md.append("*⚠️ Файл `.ITM` отсутствует в директории `RAW_DIR`.*")
        md.append("*Данные недоступны. В игре этот предмет использует базовый прототип движка. Для получения точных характеристик необходимо экспортировать файл `.ITM` из игры.*")
        
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(md))
        missing_count += 1

    conn.close()
    print(f"Готово! Карточек из БД: {len(items)}. Честных заглушек: {missing_count}")

if __name__ == "__main__":
    generate_item_cards()
    input("\nНажмите Enter...")