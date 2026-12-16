import os
import struct
import json

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
REPORT_PATH = r"C:\Games\IWD2_Atlas_Tools\stores_report.json"

def is_valid_resref(raw8):
    t = raw8.rstrip(b'\x00')
    if not t:
        return 'empty'
    for c in t:
        ch = chr(c).lower()          # <-- приводим к нижнему регистру
        if not (ch.isalnum() or ch == '_'):
            return 'garbage'
    return 'item'

def parse_stores():
    print("Начинаем разбор файлов магазинов .STO...")
    stores_data = {}
    count = 0
    diag_printed = 0

    for filename in os.listdir(RAW_DIR):
        if not filename.upper().endswith('.STO'):
            continue

        filepath = os.path.join(RAW_DIR, filename)
        store_name = filename[:-4].upper()

        try:
            with open(filepath, 'rb') as f:
                header = f.read(0x40)
                if len(header) < 0x40 or header[:4] != b'STOR':
                    continue

                items_offset = struct.unpack('<I', header[0x34:0x38])[0]
                items_count = struct.unpack('<I', header[0x38:0x3C])[0]

                if items_offset == 0 or items_count == 0:
                    continue

                f.seek(items_offset)
                items = []
                n_ok = n_bad = n_empty = 0
                first_raw = None

                for i in range(items_count):
                    item_data = f.read(0x1C)  # 28 байт на запись
                    if len(item_data) < 0x1C:
                        break
                    raw = item_data[0:8]
                    if i == 0:
                        first_raw = item_data[:0x1C]
                    kind = is_valid_resref(raw)
                    if kind == 'item':
                        n_ok += 1
                        items.append(raw.rstrip(b'\x00').decode('ascii').upper())
                    elif kind == 'empty':
                        n_empty += 1
                    else:
                        n_bad += 1

                if diag_printed < 3:
                    diag_printed += 1
                    print(f"  [diag] {store_name}: "
                          f"off=0x{items_offset:x} cnt={items_count} "
                          f"ok={n_ok} empty={n_empty} garbage={n_bad}")
                    if first_raw is not None:
                        print(f"         hex@first_item: "
                              + ' '.join(f'{b:02x}' for b in first_raw))

                if n_ok > 0:
                    stores_data[store_name] = items
                    count += 1

        except Exception as e:
            print(f"  [!] {store_name}: {e}")

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(stores_data, f, ensure_ascii=False, indent=2)

    print(f"[+] Магазинов с валидными предметами: {count}")
    print(f"[+] Отчет сохранен: {REPORT_PATH}")

if __name__ == "__main__":
    parse_stores()
    input("\nНажмите Enter, чтобы закрыть окно...")