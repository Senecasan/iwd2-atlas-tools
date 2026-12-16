import os
import struct
import json
import traceback

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OUT_ITEMS = r"C:\Games\IWD2_Atlas_Tools\reports\are_ground_items_report.json"
OUT_CONTS = r"C:\Games\IWD2_Atlas_Tools\reports\are_containers_report.json"

os.makedirs(os.path.dirname(OUT_ITEMS), exist_ok=True)

def classify_item(raw8):
    t = raw8.rstrip(b'\x00')
    if not t or len(t) > 8: return False
    for c in t:
        if not ((0x61 <= c <= 0x7A) or (0x41 <= c <= 0x5A) or (0x30 <= c <= 0x39) or c == 0x5F):
            return False
    return True

def classify_container(raw32):
    t = raw32.rstrip(b'\x00')
    if not t or len(t) > 32: return False
    for c in t:
        # Разрешаем пробелы для контейнеров
        if not ((0x61 <= c <= 0x7A) or (0x41 <= c <= 0x5A) or (0x30 <= c <= 0x39) or c == 0x5F or c == 0x20):
            return False
    return True

def as_str(raw):
    return raw.rstrip(b'\x00').decode('ascii', errors='replace')

def main():
    print("Разбор предметов и контейнеров...")
    items_report = {}
    cont_report = {}

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.ARE'): continue
            area_code = fn[:-4].upper()
            path = os.path.join(root, fn)

            try:
                with open(path, 'rb') as f:
                    d = f.read()
                
                if len(d) < 0x98 or d[:4] != b'AREA': continue

                # Предметы на земле (шаг 0x10)
                items_offset = struct.unpack('<I', d[0x88:0x8C])[0]
                items_count  = struct.unpack('<H', d[0x86:0x88])[0]

                area_items = []
                if items_offset > 0 and items_count > 0 and items_offset < len(d):
                    for i in range(items_count):
                        base = items_offset + i * 0x10
                        if base + 0x10 > len(d): break
                        raw_resref = d[base:base+8]
                        if classify_item(raw_resref):
                            resref = as_str(raw_resref)
                            x = struct.unpack('<H', d[base+0x08:base+0x0A])[0]
                            y = struct.unpack('<H', d[base+0x0A:base+0x0C])[0]
                            area_items.append({'resref': resref, 'x': x, 'y': y})

                if area_items:
                    items_report[area_code] = area_items

                # Контейнеры (шаг 0xC0)
                cont_offset = struct.unpack('<I', d[0x80:0x84])[0]
                cont_count_raw = struct.unpack('<H', d[0x84:0x86])[0]

                area_conts = []
                if cont_offset > 0 and cont_count_raw > 0 and cont_offset < len(d):
                    for i in range(cont_count_raw):
                        base = cont_offset + i * 0xC0
                        if base + 0xC0 > len(d): break
                        
                        # ИСПРАВЛЕНИЕ: Читаем 32 байта вместо 8
                        raw_name = d[base:base+32]
                        if not classify_container(raw_name): continue
                        cont_name = as_str(raw_name).strip()
                        
                        x = struct.unpack('<H', d[base+0x20:base+0x22])[0]
                        y = struct.unpack('<H', d[base+0x22:base+0x24])[0]

                        item_idx = struct.unpack('<I', d[base+0x40:base+0x44])[0]
                        item_cnt = struct.unpack('<I', d[base+0x44:base+0x48])[0]

                        inv = []
                        if item_idx != 0xFFFFFFFF and item_cnt > 0 and item_cnt < 100 and items_offset > 0:
                            for j in range(item_cnt):
                                item_base = items_offset + (item_idx + j) * 0x10
                                if item_base + 0x10 > len(d): break
                                inv_resref = d[item_base:item_base+8]
                                if classify_item(inv_resref):
                                    inv.append(as_str(inv_resref))

                        area_conts.append({'name': cont_name, 'x': x, 'y': y, 'inventory': inv})

                if area_conts:
                    cont_report[area_code] = area_conts

            except Exception:
                pass

    with open(OUT_ITEMS, 'w', encoding='utf-8') as f:
        json.dump(items_report, f, ensure_ascii=False, indent=2)

    with open(OUT_CONTS, 'w', encoding='utf-8') as f:
        json.dump(cont_report, f, ensure_ascii=False, indent=2)

    print("Готово!")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")