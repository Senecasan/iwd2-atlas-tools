import struct
import os
import traceback

try:
    RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
    tlk_path = os.path.join(RAW_DIR, "dialogf.tlk")
    
    if not os.path.exists(tlk_path):
        tlk_path = os.path.join(RAW_DIR, "dialog.tlk")
        
    print(f"Читаем файл: {tlk_path}")
    
    with open(tlk_path, 'rb') as f:
        d = f.read()
        
    # Проверяем StrRef 21351 (Короткое имя Рейга) и 489 (Длинное имя)
    strrefs = [21351, 489, 21346, 532]
    
    for s in strrefs:
        base = 0x12 + s * 0x1A
        if base + 0x1A > len(d):
            print(f"StrRef {s}: за пределами файла")
            continue
            
        str_offset = struct.unpack('<I', d[base+0x12:base+0x16])[0]
        str_length = struct.unpack('<I', d[base+0x16:base+0x1A])[0]
        
        if str_offset == 0 or str_length == 0:
            print(f"StrRef {s}: ПУСТО")
            continue
            
        raw = d[str_offset:str_offset+str_length]
        
        try:
            u = raw.decode('utf-8').strip()
        except:
            u = ""
        try:
            c = raw.decode('cp1251').strip()
        except:
            c = ""
            
        print(f"\nStrRef {s}:")
        print(f"  UTF-8:  '{u}'")
        print(f"  CP1251: '{c}'")

except Exception:
    print("\n--- ОШИБКА ---")
    traceback.print_exc()

input("\nНажмите Enter, чтобы закрыть...")