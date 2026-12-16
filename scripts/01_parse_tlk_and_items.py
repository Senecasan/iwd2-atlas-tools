import os
import struct
import json
import traceback
import re

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
ITEMS_JSON = r"C:\Games\IWD2_Atlas_Tools\reports\item_names_report.json"
os.makedirs(os.path.dirname(ITEMS_JSON), exist_ok=True)

TLK_PATH = None
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.lower() == 'dialog.tlk':
            TLK_PATH = os.path.join(root, fn)
            break

def parse_tlk(path):
    print(f"Чтение {path}...")
    with open(path, 'rb') as f:
        d = f.read()
    
    strref_count = struct.unpack('<I', d[0x0A:0x0E])[0]
    strings_offset = struct.unpack('<I', d[0x0E:0x12])[0] # ИСПРАВЛЕНО
    table_offset = 0x12
    entry_size = 0x1A
    
    tlk_dict = {}
    for i in range(strref_count):
        base = table_offset + i * entry_size
        if base + entry_size > len(d): break
        
        relative_offset = struct.unpack('<I', d[base+0x12:base+0x16])[0] # ИСПРАВЛЕНО
        str_length = struct.unpack('<I', d[base+0x16:base+0x1A])[0]
        
        if str_length == 0: continue
        absolute_start = strings_offset + relative_offset # ИСПРАВЛЕНО
        absolute_end = absolute_start + str_length
        
        if absolute_end <= len(d):
            text_bytes = d[absolute_start:absolute_end]
            text = text_bytes.decode('cp1251', errors='replace').replace('\x00', '').strip()   # TLK русской сборки — cp1251; utf-8+ignore отбрасывал всю кириллицу
            tlk_dict[i] = text
            
    return tlk_dict

def main():
    if not TLK_PATH:
        print("TLK не найден!"); return

    tlk_dict = parse_tlk(TLK_PATH)
    print("Поиск .ITM файлов...")
    
    items_report = {}
    count = 0
    errors = []

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.ITM'): continue
            
            resref = fn[:-4].upper()
            path = os.path.join(root, fn)
            
            try:
                with open(path, 'rb') as f:
                    d = f.read()
                
                if len(d) < 0x10 or d[:4] != b'ITM ': 
                    continue
                
                name_strref = struct.unpack('<I', d[0x0C:0x10])[0]
                if name_strref == 0 or name_strref == 0xFFFFFFFF:
                    name_strref = struct.unpack('<I', d[0x08:0x0C])[0]

                if name_strref in tlk_dict and tlk_dict[name_strref] and name_strref != 0 and name_strref != 0xFFFFFFFF:
                    items_report[resref] = tlk_dict[name_strref]
                    count += 1
                    
            except Exception as e:
                errors.append((fn, str(e)))

    with open(ITEMS_JSON, 'w', encoding='utf-8') as f:
        json.dump(items_report, f, ensure_ascii=False, indent=2)

    print(f"\n[+] Распознано предметов с именами: {count}")
    print(f"[+] Отчет сохранен: {ITEMS_JSON}")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
