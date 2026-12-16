import os
import struct
import json
import traceback
import re

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OUT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\are_properties.json"

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

def parse_area_flags(flags):
    types = []
    if flags & 0x01: types.append("Открытая местность")
    if flags & 0x02: types.append("День/Ночь")
    if flags & 0x04: types.append("Погода")
    if flags & 0x08: types.append("Город")
    if flags & 0x10: types.append("Лес")
    if flags & 0x20: types.append("Подземелье")
    if flags & 0x40: types.append("Расширенная ночь")
    
    type_str = ", ".join(types) if types else "Неизвестно"
    can_rest = not (flags & 0x100)
    return type_str, can_rest

def main():
    print("Чтение свойств локаций...")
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
                
                if len(d) < 0x60 or d[:4] != b'AREA': continue

                area_flags = struct.unpack('<I', d[0x48:0x4C])[0]
                area_type_str, can_rest = parse_area_flags(area_flags)

                # Читаем скрипт (8 байт)
                script_raw = d[0x54:0x5C].split(b'\x00')[0]
                script = script_raw.decode('ascii', errors='ignore').strip()
                
                # ИСПРАВЛЕНИЕ: Разрешаем строчные буквы (A-Za-z) в имени скрипта
                if not re.match(r'^[A-Za-z0-9_]+$', script) or script.upper() == "NONE":
                    script = ""

                report[area_code] = {
                    'area_type': area_type_str,
                    'can_rest': can_rest,
                    'area_script': script
                }
                count += 1
            except Exception:
                pass

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\nГотово! Обработано локаций: {count}")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter...")