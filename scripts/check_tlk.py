import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

def read_strref(tlk_path, strref):
    with open(tlk_path, 'rb') as f:
        d = f.read()
    try:
        base = 0x12 + strref * 0x1A
        str_offset = struct.unpack('<I', d[base+0x12:base+0x16])[0]
        str_length = struct.unpack('<I', d[base+0x16:base+0x1A])[0]
        raw = d[str_offset:str_offset+str_length]
        
        try:
            u = raw.decode('utf-8').strip()
        except:
            u = ""
        try:
            c = raw.decode('cp1251').strip()
        except:
            c = ""
        return f"UTF8: '{u}' | CP1251: '{c}' | Длина: {str_length} байт"
    except Exception as e:
        return f"Ошибка чтения: {e}"

print("Поиск всех dialog.tlk в папке RAW_DIR...")
found = False
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.lower() == 'dialog.tlk':
            found = True
            path = os.path.join(root, fn)
            print(f"\nФайл: {path}")
            print(f"StrRef 489: {read_strref(path, 489)}")
            print(f"StrRef 2579 (Хедрон): {read_strref(path, 2579)}")

if not found:
    print("Файлы dialog.tlk вообще не найдены!")

input("\nНажмите Enter...")