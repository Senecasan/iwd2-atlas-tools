import os
import struct

# 1. Диагностика AC для 00LEAT01
target_item = r"C:\Games\IWD2_Atlas_Raw\00LEAT01.ITM"
if os.path.exists(target_item):
    print(f"--- Чтение эффектов: {target_item} ---")
    with open(target_item, 'rb') as f:
        d = f.read()
        
    effects_offset = struct.unpack('<I', d[0x6A:0x6E])[0]
    effects_count = struct.unpack('<H', d[0x6E:0x70])[0]
    
    print(f"Смещение эффектов: {hex(effects_offset)}, Кол-во: {effects_count}")
    
    if 0 < effects_offset < len(d) and effects_count > 0:
        for i in range(effects_count):
            base = effects_offset + i * 0x30
            opcode = struct.unpack('<H', d[base:base+2])[0]
            param1 = struct.unpack('<i', d[base+4:base+8])[0]
            print(f"  Эффект {i}: Опкод={opcode}, Значение={param1}")
    else:
        print("  Эффектов нет или ошибка чтения.")

# 2. Поиск файлов .STO (Магазины)
print("\n--- Поиск магазинов (.STO) ---")
RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
sto_files = []
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.upper().endswith('.STO'):
            sto_files.append(os.path.join(root, fn))

if sto_files:
    print(f"Найдено файлов магазинов: {len(sto_files)}")
    print(f"Пример пути: {sto_files[0]}")
else:
    print("Файлы .STO не найдены в папке RAW_DIR!")

input("\nНажмите Enter...")