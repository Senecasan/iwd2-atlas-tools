import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TARGET_FILE = "11DEIRD.STO" # Магазин Дейдры

filepath = os.path.join(RAW_DIR, TARGET_FILE)

if os.path.exists(filepath):
    with open(filepath, 'rb') as f:
        header = f.read(64)
        
        print(f"Анализ файла: {TARGET_FILE}")
        print(f"Сигнатура: {header[:4]}")
        
        # Выводим все возможные числа от 0x20 до 0x3C
        print("\nЗначения в заголовке (Little Endian):")
        for offset in range(0x20, 0x40, 4):
            val = struct.unpack('<I', header[offset:offset+4])[0]
            print(f"Смещение 0x{offset:02X}: {val}")
else:
    print(f"[-] Файл {TARGET_FILE} не найден в папке!")

input("\nНажмите Enter, чтобы закрыть окно...")