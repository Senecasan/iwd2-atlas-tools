import os
import struct

TARGETS = [
    r"C:\Games\IWD2_Atlas_Raw\10BROGAN.CRE",
    r"C:\Games\IWD2_Atlas_Raw\10GOB.CRE",
    r"C:\Games\IWD2_Atlas_Raw\USRTHF01.CRE" # любой кастомный
]

for path in TARGETS:
    if not os.path.exists(path):
        print(f"❌ Файл не найден: {path}")
        continue

    print(f"\n--- Анализ инвентаря: {os.path.basename(path)} ---")
    with open(path, 'rb') as f:
        d = f.read()
    
    # Пробуем прочитать смещение и количество по стандарту BG2/IWD2
    inv_offset = struct.unpack('<I', d[0x2BC:0x2C0])[0]
    inv_count = struct.unpack('<I', d[0x2C0:0x2C4])[0]
    
    print(f"Смещение инвентаря (0x2BC): {inv_offset}")
    print(f"Количество предметов (0x2C0): {inv_count}")
    
    if inv_count > 0 and inv_offset < len(d) and inv_count < 50:
        print("  Найденные предметы:")
        for i in range(inv_count):
            base = inv_offset + i * 20
            if base + 20 > len(d): break
            resref = d[base:base+8].rstrip(b'\x00').decode('ascii', errors='replace').upper()
            qty1 = struct.unpack('<H', d[base+0x0A:base+0x0C])[0]
            print(f"    - {resref} (Кол-во: {qty1})")
    else:
        print("  Инвентарь пуст или смещения не совпадают.")

input("\nНажмите Enter...")