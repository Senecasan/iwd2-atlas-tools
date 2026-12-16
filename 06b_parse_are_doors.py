import os
import struct
import json
import traceback
import re

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OUT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\are_doors_report.json"

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

def as_str(raw8):
    return raw8.rstrip(b'\x00').decode('ascii', errors='replace').upper()

def main():
    print("Чтение дверей...")
    report = {}
    count = 0

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.ARE'): continue
            area_code = fn[:-4].upper()
            path = os.path.join(root, fn)

            try:
                with open(path, 'rb') as f:
                    d = f.read()
                
                if len(d) < 0x80 or d[:4] != b'AREA': continue

                area_doors = []
                doors_offset = struct.unpack('<I', d[0x78:0x7C])[0]
                doors_count = struct.unpack('<H', d[0x7C:0x7E])[0]

                if doors_offset > 0 and doors_count > 0 and doors_offset < len(d):
                    for i in range(doors_count):
                        base = doors_offset + i * 0xC0
                        if base + 0xC0 > len(d): break
                        
                        name = as_str(d[base:base+8]).strip()
                        
                        # Если имени нет или оно мусорное — пропускаем слот
                        if not name or len(name) < 3 or not re.match(r'^[A-Z0-9_]+$', name):
                            continue

                        # ИСПРАВЛЕННЫЕ КООРДИНАТЫ (0x20 и 0x22)
                        x = struct.unpack('<H', d[base+0x20:base+0x22])[0]
                        y = struct.unpack('<H', d[base+0x22:base+0x24])[0]
                        
                        # Отсекаем мусор и пустые слоты
                        if x > 10000 or y > 10000: continue
                        if x == 0 and y == 0: continue

                        flags = struct.unpack('<H', d[base+0x08:base+0x0A])[0]
                        is_locked = bool(flags & 0x02)
                        
                        lock_diff = struct.unpack('<I', d[base+0x40:base+0x44])[0]
                        if lock_diff > 100: lock_diff = 0

                        area_doors.append({
                            'name': name, 'x': x, 'y': y, 'type': 'Door',
                            'is_locked': is_locked or lock_diff > 0,
                            'lock_diff': lock_diff, 'has_trap': False
                        })

                if area_doors:
                    report[area_code] = area_doors
                    count += len(area_doors)
            except Exception:
                pass

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\nГотово! Найдено реальных дверей в .ARE: {count}")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter...")