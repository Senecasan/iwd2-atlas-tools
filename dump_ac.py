import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
target = "00LEAT01.ITM"

found = False
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.upper() == target:
            path = os.path.join(root, fn)
            print(f"--- Чтение: {path} ---")
            with open(path, 'rb') as f:
                d = f.read(256)
            
            # Смотрим разные смещения, где может быть AC
            print(f"0x42 (Uint16): {struct.unpack('<H', d[0x42:0x44])[0]}")
            print(f"0x44 (Uint16): {struct.unpack('<H', d[0x44:0x46])[0]}")
            print(f"0x4A (Int16):  {struct.unpack('<h', d[0x4A:0x4C])[0]}")
            print(f"Тип предмета 0x1C: {struct.unpack('<H', d[0x1C:0x1E])[0]}")
            found = True

if not found:
    print("00LEAT01.ITM не найден!")
input("Enter...")