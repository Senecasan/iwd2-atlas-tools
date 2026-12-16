import sqlite3
import os
import json
import re

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
OUT_DIR = r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Stores"
ITEMS_JSON = r"C:\Games\IWD2_Atlas_Tools\reports\item_names_report.json"

os.makedirs(OUT_DIR, exist_ok=True)

def load_json(path):
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

item_names = load_json(ITEMS_JSON)

STORE_TYPES = {
    0: "Обычный магазин", 1: "Таверна", 2: "Кузнец", 3: "Книжная лавка",
    4: "Магазин магии", 5: "Храм", 100: "Контейнер (сундук/бочка)",
    20: "Специальный магазин (Арте)"
}

def get_smart_name(resref, cursor):
    """Умный поиск имени: БД -> JSON -> Префикс"""
    # 1. Ищем в БД (там самые точные имена)
    cursor.execute("SELECT name, price FROM items_stats WHERE resref = ?", (resref,))
    row = cursor.fetchone()
    if row and row['name']:
        return row['name'], row['price']
        
    # 2. Ищем в JSON (если база не видела файл)
    raw_name = item_names.get(resref, "")
    if raw_name:
        name = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', raw_name).strip()
        if re.match(r"^[A-Za-zА-Яа-яЁё0-9\s\-'\(\)]+$", name) and len(name) > 2:
            return name, 0

    # 3. Умный фоллбэк по префиксу для неизвестных предметов
    ref = resref.upper()
    if 'RTHF' in ref: return f"Случайное оружие ({resref})", 0
    if 'SPWI' in ref or 'SPPR' in ref: return f"Свиток/Заклинание ({resref})", 0
    if 'US' in ref: return f"Кастомный предмет ({resref})", 0

    return resref, 0

def is_valid_resref(resref):
    return bool(re.match(r'^[A-Z0-9_]+$', resref))

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM stores")
    stores = cursor.fetchall()
    
    print(f"Генерация карточек для {len(stores)} магазинов...")

    for store in stores:
        resref = store['resref']
        stype = STORE_TYPES.get(store['store_type'], f"Тип {store['store_type']}")

        md = [
            f"# 🏪 Магазин / Контейнер: {resref}",
            f"**ResRef:** `{resref}`\n",
            "## 📊 Свойства",
            f"* **Тип:** {stype}",
            f"* **Наценка при покупке у игрока (Buy):** {store['buy_markup']}%",
            f"* **Наценка при продаже игроку (Sell):** {store['sell_markup']}%\n"
        ]

        # Товары на продажу
        cursor.execute("SELECT * FROM store_items WHERE store_resref = ? AND action = 'sale'", (resref,))
        sale_items = cursor.fetchall()
        
        # Предметы на покупку
        cursor.execute("SELECT * FROM store_items WHERE store_resref = ? AND action = 'buy'", (resref,))
        buy_items = cursor.fetchall()

        if sale_items:
            md.append("## 🛒 Товары на продажу")
            md.append("| Предмет | ResRef | Количество | Цена |")
            md.append("|---|---|---|---|")
            for item in sale_items:
                if not is_valid_resref(item['item_resref']): continue
                
                name, base_price = get_smart_name(item['item_resref'], cursor)
                price = base_price if item['price'] <= 1 else item['price']
                price_str = f"{price} зол." if price > 0 else "базовая"
                
                md.append(f"| {name} | `{item['item_resref']}` | {item['quantity']} | {price_str} |")
            md.append("")

        if buy_items:
            md.append("## 💰 Принимает на скупку")
            md.append("| Предмет | ResRef |")
            md.append("|---|---|")
            for item in buy_items:
                if not is_valid_resref(item['item_resref']): continue
                name, _ = get_smart_name(item['item_resref'], cursor)
                md.append(f"| {name} | `{item['item_resref']}` |")
            md.append("")

        if not sale_items and not buy_items:
            md.append("*Этот контейнер пуст. Вероятно, является шаблоном для случайного лута (или магазин был закрыт скриптом).*")

        with open(os.path.join(OUT_DIR, f"{resref}.md"), 'w', encoding='utf-8') as f:
            f.write("\n".join(md))

    conn.close()
    print("Готово!")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")