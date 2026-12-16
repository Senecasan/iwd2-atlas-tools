import os
import struct

ARE_PATH = r"C:\Games\IWD2_Atlas_Raw\AR1000.ARE"

if not os.path.exists(ARE_PATH):
    print(f"Файл не найден: {ARE_PATH}")
else:
    with open(ARE_PATH, 'rb') as f:
        d = f.read(128)
    
    print(f"--- Анализ заголовка {ARE_PATH} (первые 128 байт) ---")
    for i in range(0, len(d), 16):
        row = d[i:i+16]
        hexs = ' '.join(f'{b:02X}' for b in row)
        asc  = ''.join(chr(b) if 32 <= b < 127 else '.' for b in row)
        print(f'{i:04X}  {hexs:<48}  {asc}')
        
    print("\n--- Расшифровка полей ---")
    print(f"Флаги локации (0x48):   {struct.unpack('<I', d[0x48:0x4C])[0]:08X}")
    
    raw_script = d[0x54:0x5C]
    print(f"Скрипт зоны (0x54, 8 байт): {raw_script}")
    print(f"Скрипт зоны (декодированный): '{raw_script.split(b'\\x00')[0].decode('ascii', errors='replace')}'")
    
    print(f"Оффсет регионов (0x6C): {struct.unpack('<I', d[0x6C:0x70])[0]}")
    print(f"Кол-во регионов (0x6A): {struct.unpack('<H', d[0x6A:0x6C])[0]}")
    
input("\nНажмите Enter...")