import os
import struct

TARGETS = [
    r"C:\Games\IWD2_Atlas_Raw\10BROGAN.CRE",
    r"C:\Games\IWD2_Atlas_Raw\10GOB.CRE",
    r"C:\Games\IWD2_Atlas_Raw\10GOBD.CRE" # Еще один гоблин
]

for path in TARGETS:
    if not os.path.exists(path):
        print(f"❌ Файл не найден: {path}")
        continue

    print(f"\n--- Поиск инвентаря: {os.path.basename(path)} ---")
    with open(path, 'rb') as f:
        d = f.read()
    
    print(f"Размер файла: {len(d)} байт")
    
    # Проверяем разные возможные смещения для инвентаря в IWD2
    for offset in [0x2B4, 0x2BC, 0x2C0, 0x2C4, 0x2C8, 0x2D0, 0x2D4]:
        if offset + 8 <= len(d):
            inv_off = struct.unpack('<I', d[offset:offset+4])[0]
            inv_cnt = struct.unpack('<I', d[offset+4:offset+8])[0]
            
            # Если смещение указывает внутрь файла и количество адекватное (до 50)
            if inv_off > 0 and inv_off < len(d) and 0 < inv_cnt < 50:
                print(f"  [УСПЕХ] Найдено на смещении {hex(offset)}: оффсет={inv_off}, кол-во={inv_cnt}")
                
                # Читаем первые 3 предмета для проверки
                for i in range(min(3, inv_cnt)):
                    base = inv_off + i * 20
                    if base + 20 > len(d): break
                    resref = d[base:base+8].rstrip(b'\x00').decode('ascii', errors='replace').upper()
                    qty = struct.unpack('<H', d[base+0x0A:base+0x0C])[0]
                    print(f"      - {resref} (Кол-во: {qty})")
                break # Если нашли, дальше не ищем

input("\nНажмите Enter...")