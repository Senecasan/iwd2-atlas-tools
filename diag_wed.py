import os
import struct

for area in ['AR1004', 'AR1000']:
    path = fr"C:\Games\IWD2_Atlas_Raw\{area}.WED"
    if not os.path.exists(path):
        print(f"Файл {area}.WED не найден.")
        continue
        
    with open(path, 'rb') as f:
        d = f.read(24)
        
    print(f"--- {area}.WED ---")
    print(f"Сигнатура: {d[:4]}")
    print(f"Версия: {d[4:8]}")
    
    # Пробуем прочитать разными способами
    w32 = struct.unpack('<I', d[0x08:0x0C])[0]
    h32 = struct.unpack('<I', d[0x0C:0x10])[0]
    print(f"Ширина (4 байта): {w32}, Высота (4 байта): {h32}")
    
    w16 = struct.unpack('<H', d[0x08:0x0A])[0]
    h16 = struct.unpack('<H', d[0x0A:0x0C])[0]
    print(f"Ширина (2 байта): {w16}, Высота (2 байта): {h16}")

input("\nНажмите Enter...")