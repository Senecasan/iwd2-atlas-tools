import os
import struct
import sqlite3

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"

TARGETS = ["WS01", "LD04", "LM01", "00SWDS01"]

print("=== ПРОВЕРКА ФАЙЛОВ В ПАПКЕ RAW ===")
found_files = {}
for target in TARGETS:
    # Ищем файлы с таким именем
    found = False
    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if fn.upper() == f"{target}.ITM":
                path = os.path.join(root, fn)
                found = True
                size = os.path.getsize(path)
                print(f"НАЙДЕН: {fn} (Размер: {size} байт) -> {path}")
                
                # Смотрим, что внутри
                with open(path, 'rb') as f:
                    d = f.read()
                if len(d) >= 0x54 and d[:4] == b'ITM ':
                    itype = struct.unpack('<H', d[0x1C:0x1E])[0]
                    weight = struct.unpack('<I', d[0x4C:0x50])[0]
                    price = struct.unpack('<i', d[0x34:0x38])[0]
                    print(f"  -> Тип: {itype}, Вес: {weight}, Цена: {price}")
                else:
                    print("  -> Файл слишком короткий или не имеет сигнатуры ITM!")
                break
        if found: break
    
    if not found:
        print(f"НЕ НАЙДЕН: {target}.ITM")
        # Ищем похожие
        similar = []
        for root, dirs, files in os.walk(RAW_DIR):
            for fn in files:
                if fn.upper().endswith('.ITM') and target[:2] in fn.upper():
                    similar.append(fn)
        if similar:
            print(f"  -> Но есть похожие: {similar[:10]}")

print("\n=== ПРОВЕРКА В БАЗЕ ДАННЫХ ===")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
for target in TARGETS:
    cursor.execute("SELECT * FROM items_stats WHERE resref = ?", (target,))
    row = cursor.fetchone()
    if row:
        print(f"В БАЗЕ: {target} -> Имя: '{row[1]}', Вес: {row[3]}, Цена: {row[4]}, AC: {row[5]}, Урон: {row[6]}")
    else:
        print(f"В БАЗЕ НЕТ: {target}")
conn.close()

input("\nНажмите Enter...")