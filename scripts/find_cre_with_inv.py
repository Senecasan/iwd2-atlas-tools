import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OFFSETS_TO_TEST = [0x2B4, 0x2B8, 0x2BC, 0x2C0, 0x2C4]

found_any = False
scanned = 0

print("Сканируем .CRE файлы в поисках инвентаря...")

for root, dirs, files in os.walk(RAW_DIR):
    # Пропускаем override, чтобы не дублировать
    if 'override' in root: continue
    
    for fn in files:
        if not fn.upper().endswith('.CRE'): continue
        scanned += 1
        
        path = os.path.join(root, fn)
        try:
            with open(path, 'rb') as f:
                d = f.read()
            
            if len(d) < 0x2D8 or d[:4] != b'CRE ': continue
            
            for offset in OFFSETS_TO_TEST:
                inv_off = struct.unpack('<I', d[offset:offset+4])[0]
                inv_cnt = struct.unpack('<I', d[offset+4:offset+8])[0]
                
                # Если смещение указывает внутрь файла и количество предметов от 1 до 50
                if 0 < inv_off < len(d) and 0 < inv_cnt < 50:
                    print(f"\n✅ НАЙДЕН ИНВЕНТАРЬ: {fn}")
                    print(f"   Смещение в файле: {hex(offset)}")
                    print(f"   Оффсет списка: {inv_off}, Кол-во: {inv_cnt}")
                    
                    # Читаем первые 3 предмета для проверки
                    for i in range(min(3, inv_cnt)):
                        base = inv_off + i * 20 # 20 байт на предмет
                        if base + 20 > len(d): break
                        resref = d[base:base+8].rstrip(b'\x00').decode('ascii', errors='replace').upper()
                        print(f"      - {resref}")
                    
                    found_any = True
                    break # Переходим к следующему файлу
                    
        except Exception:
            pass

if not found_any:
    print(f"\n❌ Проверено файлов: {scanned}. Ни у одного нет инвентаря по стандартным смещениям.")
else:
    print(f"\nВсего проверено файлов: {scanned}")

input("\nНажмите Enter...")