import os
import struct
import sqlite3
import re

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"

def parse_item_list(d, offset, count):
    items = []
    # ШАГ ПРЕДМЕТА В IWD2 STORV9.0 = 28 БАЙТ
    step = 28
    for i in range(count):
        base = offset + i * step
        if base + step > len(d): break
        
        resref = d[base:base+8].rstrip(b'\x00').decode('ascii', errors='replace').upper()
        
        # Строгий фильтр: ResRef должен состоять только из букв, цифр и подчеркиваний
        if not resref or len(resref) < 3: continue
        if not re.match(r'^[A-Z0-9_]+$', resref): continue
        
        # Количество лежит по смещению 0x0A (2 байта)
        quantity = struct.unpack('<H', d[base+0x0A:base+0x0C])[0]
        # Цена лежит по смещению 0x10 (4 байта) !!!
        price = struct.unpack('<I', d[base+0x10:base+0x14])[0]
        
        items.append({'resref': resref, 'quantity': quantity, 'price': price})
    return items

def main():
    print("Подключение к БД...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS stores")
    cursor.execute('''
        CREATE TABLE stores (
            resref TEXT PRIMARY KEY,
            name_strref INTEGER,
            store_type INTEGER,
            buy_markup INTEGER,
            sell_markup INTEGER
        )
    ''')
    
    cursor.execute("DROP TABLE IF EXISTS store_items")
    cursor.execute('''
        CREATE TABLE store_items (
            store_resref TEXT,
            item_resref TEXT,
            quantity INTEGER,
            price INTEGER,
            action TEXT
        )
    ''')
    conn.commit()

    print("Поиск и разбор .STO файлов...")
    stores_found = 0
    items_found = 0

    seen_stores = set()

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.STO'): continue
            resref = fn[:-4].upper()
            
            if resref in seen_stores:
                continue
            seen_stores.add(resref)

            path = os.path.join(root, fn)
            try:
                with open(path, 'rb') as f:
                    d = f.read()
                
                if len(d) < 0x3C or d[:4] != b'STOR': continue

                name_strref = struct.unpack('<I', d[0x08:0x0C])[0]
                store_type = struct.unpack('<I', d[0x20:0x24])[0]
                sell_markup = struct.unpack('<I', d[0x14:0x18])[0]
                buy_markup = struct.unpack('<I', d[0x18:0x1C])[0]
                
                # ИСТИННЫЕ СМЕЩЕНИЯ ДЛЯ IWD2 V9.0
                purchased_offset = struct.unpack('<I', d[0x2C:0x30])[0]
                purchased_count = struct.unpack('<I', d[0x30:0x34])[0]
                sale_offset = struct.unpack('<I', d[0x34:0x38])[0]
                sale_count = struct.unpack('<I', d[0x38:0x3C])[0]

                cursor.execute('''
                    INSERT OR REPLACE INTO stores (resref, name_strref, store_type, buy_markup, sell_markup)
                    VALUES (?, ?, ?, ?, ?)
                ''', (resref, name_strref, store_type, buy_markup, sell_markup))

                # Предметы на продажу
                sale_items = parse_item_list(d, sale_offset, sale_count)
                for item in sale_items:
                    cursor.execute('''
                        INSERT INTO store_items (store_resref, item_resref, quantity, price, action)
                        VALUES (?, ?, ?, ?, 'sale')
                    ''', (resref, item['resref'], item['quantity'], item['price']))
                    items_found += 1

                # Предметы на покупку
                buy_items = parse_item_list(d, purchased_offset, purchased_count)
                for item in buy_items:
                    cursor.execute('''
                        INSERT INTO store_items (store_resref, item_resref, quantity, price, action)
                        VALUES (?, ?, ?, ?, 'buy')
                    ''', (resref, item['resref'], item['quantity'], item['price']))
                    items_found += 1

                stores_found += 1
            except Exception as e:
                pass

    conn.commit()
    conn.close()
    
    print(f"\nГотово!")
    print(f"[+] Обработано магазинов/контейнеров: {stores_found}")
    print(f"[+] Записано записей о предметах: {items_found}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")