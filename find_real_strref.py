import struct
import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TLK_PATH = os.path.join(RAW_DIR, "dialogf.tlk") # или dialog.tlk

if not os.path.exists(TLK_PATH):
    TLK_PATH = os.path.join(RAW_DIR, "dialog.tlk")

print(f"Сканируем файл: {TLK_PATH}")

with open(TLK_PATH, 'rb') as f:
    d = f.read()

strref_count = struct.unpack('<I', d[0x0A:0x0E])[0]

targets = ["Рейг", "Хедрон", "Элдгул", "Стремительный"]

for i in range(strref_count):
    base = 0x12 + i * 0x1A
    if base + 0x1A > len(d): break
    
    str_offset = struct.unpack('<I', d[base+0x12:base+0x16])[0]
    str_length = struct.unpack('<I', d[base+0x16:base+0x1A])[0]
    
    if str_offset == 0 or str_length == 0 or str_offset + str_length > len(d):
        continue
        
    raw = d[str_offset:str_offset+str_length]
    
    # Проверяем обе кодировки
    text = raw.decode('cp1251', errors='ignore')
    if not any(t in text for t in targets):
        text = raw.decode('utf-8', errors='ignore')
        
    for t in targets:
        if t in text and len(text) < 50: # Ищем короткие строки (имена)
            print(f"Найдено '{t}' -> StrRef {i} | Текст: '{text.strip()}'")

input("\nНажмите Enter...")