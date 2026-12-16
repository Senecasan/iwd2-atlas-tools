import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TLK_PATH = None
for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.lower() == 'dialog.tlk':
            TLK_PATH = os.path.join(root, fn)
            break

with open(TLK_PATH, 'rb') as f:
    d = f.read()

# Читаем заголовок
strref_count = struct.unpack('<I', d[0x0A:0x0E])[0]
strref_offset = struct.unpack('<I', d[0x0E:0x12])[0]

print(f"Файл: {TLK_PATH}")
print(f"Размер файла: {len(d)} байт")
print(f"Строк: {strref_count}")
print(f"Таблица начинается с: 0x{strref_offset:x}\n")

print("Проверяем первые 3 записи (размер 0x1A):")
for i in range(3):
    base = strref_offset + i * 0x1A
    if base + 0x1A > len(d):
        print(f"  Запись {i} выходит за пределы файла!")
        continue
    
    flags = struct.unpack('<I', d[base:base+4])[0]
    offset = struct.unpack('<I', d[base+0x12:base+0x16])[0]
    length = struct.unpack('<I', d[base+0x16:base+0x1A])[0]
    
    print(f"  Запись {i}: flags={flags}, offset=0x{offset:x}, length={length}")

print("\nПервые 32 байта таблицы строк (hex):")
chunk = d[strref_offset:strref_offset+32]
print(' '.join(f'{b:02x}' for b in chunk))

input("\nСкопируй текст выше и нажми Enter...")