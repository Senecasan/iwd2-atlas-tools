import os
import struct
import json
import traceback

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OUT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\are_wed_doors_report.json"

def as_str(raw8):
    return raw8.rstrip(b'\x00').decode('ascii', errors='replace').upper()

def main():
    print("Чтение дверей из .WED файлов...")
    report = {}
    count = 0

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.WED'): continue
            area_code = fn[:-4].upper()
            path = os.path.join(root, fn)

            try:
                with open(path, 'rb') as f:
                    d = f.read()
                
                if len(d) < 0x18 or d[:4] != b'WED ': continue

                # ИСПРАВЛЕННЫЕ СМЕЩЕНИЯ ДЛЯ WED
                doors_count = struct.unpack('<H', d[0x10:0x12])[0]
                doors_offset = struct.unpack('<I', d[0x14:0x18])[0]

                area_doors = []
                if doors_offset > 0 and doors_count > 0 and doors_offset < len(d):
                    for i in range(doors_count):
                        base = doors_offset + i * 0x10
                        if base + 0x10 > len(d): break
                        
                        name = as_str(d[base:base+8]).strip()
                        if not name or len(name) < 2:
                            name = f"{area_code}_Door{i+1}"

                        x = struct.unpack('<H', d[base+0x08:base+0x0A])[0]
                        y = struct.unpack('<H', d[base+0x0A:base+0x0C])[0]

                        area_doors.append({
                            'name': name, 'x': x, 'y': y, 'type': 'Door (WED)',
                            'is_locked': False, 'lock_diff': 0, 'has_trap': False
                        })

                if area_doors:
                    report[area_code] = area_doors
                    count += len(area_doors)
            except Exception:
                pass

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\nГотово! Найдено дверей в WED: {count}")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter...")