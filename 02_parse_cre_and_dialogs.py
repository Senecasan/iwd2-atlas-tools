import os
import struct
import json
import traceback
import re

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
REPORT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\cre_names_dialogs_report.json"
os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)

TLK_PATH = None
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.lower() == 'dialogf.tlk':
            TLK_PATH = os.path.join(root, fn)
            break
    if TLK_PATH: break
    
if not TLK_PATH:
    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if fn.lower() == 'dialog.tlk':
                TLK_PATH = os.path.join(root, fn)
                break
        if TLK_PATH: break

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
            text_utf = text_bytes.decode('utf-8', errors='ignore').replace('\x00', '').strip()
            text_cp = text_bytes.decode('cp1251', errors='ignore').replace('\x00', '').strip()
            
            if len(re.findall(r'[А-Яа-я]', text_cp)) > len(re.findall(r'[А-Яа-я]', text_utf)):
                tlk_dict[i] = text_cp
            else:
                tlk_dict[i] = text_utf
    return tlk_dict

def is_valid_name(name):
    if not name: return False
    if len(name) > 30: return False
    if ',' in name or '.' in name: return False
    if not re.search(r'[A-Za-zА-Яа-я]{3,}', name): return False
    return True

def main():
    if not TLK_PATH:
        print("TLK не найден!"); return

    print("Чтение TLK...")
    tlk = parse_tlk(TLK_PATH)

    print("Разбор .CRE файлов...")
    report = {}
    count = 0

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.CRE'): continue
            resref = fn[:-4].upper()
            path = os.path.join(root, fn)
            
            try:
                with open(path, 'rb') as f:
                    d = f.read()
                    
                if len(d) < 0x62E or d[:4] != b'CRE ': 
                    continue
        
                long_strref = struct.unpack('<I', d[0x08:0x0C])[0]
                short_strref = struct.unpack('<I', d[0x0C:0x10])[0]
                
                long_name = tlk.get(long_strref, "")
                short_name = tlk.get(short_strref, "")
                
                if is_valid_name(long_name):
                    real_name = long_name
                elif is_valid_name(short_name):
                    real_name = short_name
                else:
                    real_name = ""
                
                dialog_raw = d[0x626:0x62E].rstrip(b'\x00')
                dialog = dialog_raw.decode('ascii', errors='replace').upper()
        
                if dialog == "NONE":
                    dialog = ""
        
                report[resref] = {'name': real_name, 'dialog': dialog}
                count += 1
                
            except Exception:
                pass

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n[+] Успешно обработано NPC: {count}")
    print(f"[+] Отчет сохранен: {REPORT_PATH}")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\n--- КРИТИЧЕСКАЯ ОШИБКА ---")
        traceback.print_exc()

    input("\nНажмите Enter, чтобы закрыть...")