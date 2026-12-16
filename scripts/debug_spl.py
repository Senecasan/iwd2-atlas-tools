import struct
import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TARGET_FILE = "SPWI304.SPL"
TLK_PATH = os.path.join(RAW_DIR, "dialogf.tlk")
if not os.path.exists(TLK_PATH):
    TLK_PATH = os.path.join(RAW_DIR, "dialog.tlk")

spl_path = None
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.upper() == TARGET_FILE:
            spl_path = os.path.join(root, fn)
            break
    if spl_path: break

if not spl_path:
    print(f"Файл {TARGET_FILE} не найден нигде в {RAW_DIR}!")
else:
    print(f"Файл найден: {spl_path}")
    with open(spl_path, 'rb') as f:
        d = f.read()

    print("\n=== Дамп байтов (0x00 - 0x40) ===")
    for i in range(0, 0x40, 16):
        chunk = d[i:i+16]
        hex_str = " ".join(f"{b:02X}" for b in chunk)
        print(f"+{i:04X}: {hex_str}")

    # Читаем StrRef имен
    name1 = struct.unpack('<I', d[0x08:0x0C])[0]
    name2 = struct.unpack('<I', d[0x0C:0x10])[0]
    print(f"\nStrRef на 0x08 (Unidentified): {name1}")
    print(f"StrRef на 0x0C (Identified): {name2}")

    # Читаем TLK
    if os.path.exists(TLK_PATH):
        with open(TLK_PATH, 'rb') as f:
            tlk_data = f.read()
            
        def get_tlk_str(strref):
            if strref == 0 or strref == 0xFFFFFFFF: return "NONE"
            base = 0x12 + strref * 0x1A
            if base + 0x1A > len(tlk_data): return "OUT OF BOUNDS"
            str_offset = struct.unpack('<I', tlk_data[base+0x12:base+0x16])[0]
            str_length = struct.unpack('<I', tlk_data[base+0x16:base+0x1A])[0]
            if str_offset == 0 or str_length == 0: return "EMPTY"
            raw = tlk_data[str_offset:str_offset+str_length]
            try:
                return raw.decode('utf-8').strip()
            except:
                return raw.decode('cp1251', errors='ignore').strip()

        print(f"\nТекст из TLK для {name1}: '{get_tlk_str(name1)}'")
        print(f"Текст из TLK для {name2}: '{get_tlk_str(name2)}'")

input("\nНажмите Enter...")