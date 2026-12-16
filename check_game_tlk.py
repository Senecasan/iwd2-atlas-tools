import struct
import os

# ПУТЬ К ТВОЕЙ ИГРЕ
tlk_path = r"C:\Games\Icewind Dale 2 (ReBuild)\dialog.tlk"

strrefs = [489, 21351, 532, 21346]

if not os.path.exists(tlk_path):
    print("Файл не найден по пути:", tlk_path)
else:
    with open(tlk_path, 'rb') as f:
        d = f.read()
        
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
            
        print(f"StrRef {s}:")
        print(f"  UTF-8:  '{u}'")
        print(f"  CP1251: '{c}'")