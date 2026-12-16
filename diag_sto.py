import os
import struct

TARGETS = [
    r"C:\Games\IWD2_Atlas_Raw\20ARTE.STO",
    r"C:\Games\IWD2_Atlas_Raw\61ARCHON.STO"
]

for path in TARGETS:
    if not os.path.exists(path):
        print(f"❌ Файл не найден: {path}")
        continue

    print(f"\n--- Дамп файла: {path} ---\n")
    with open(path, 'rb') as f:
        d = f.read(512) # Читаем первые 512 байт
        
    for i in range(0, len(d), 16):
        row = d[i:i+16]
        hexs = ' '.join(f'{b:02X}' for b in row)
        asc  = ''.join(chr(b) if 32 <= b < 127 else '.' for b in row)
        print(f'{i:04X}  {hexs:<48}  {asc}')

    print("\n--- Расшифровка заголовка ---")
    print(f"Тип магазина (0x20): {struct.unpack('<I', d[0x20:0x24])[0]}")
    print(f"Оффсет покупки (0x28): {struct.unpack('<I', d[0x28:0x2C])[0]}")
    print(f"Кол-во покупки (0x2C): {struct.unpack('<I', d[0x2C:0x30])[0]}")
    print(f"Оффсет продажи (0x30): {struct.unpack('<I', d[0x30:0x34])[0]}")
    print(f"Кол-во продажи (0x34): {struct.unpack('<I', d[0x34:0x38])[0]}")

input("\nНажмите Enter...")