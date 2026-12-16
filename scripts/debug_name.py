import struct
import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
CRE_PATH = os.path.join(RAW_DIR, "10REIG.CRE")
TLK_PATH = os.path.join(RAW_DIR, "dialog.tlk")

with open(CRE_PATH, 'rb') as f:
    cre_data = f.read()

name_strref = struct.unpack('<I', cre_data[0x08:0x0C])[0]
if name_strref == 0 or name_strref == 0xFFFFFFFF:
    name_strref = struct.unpack('<I', cre_data[0x0C:0x10])[0]

print(f"StrRef имени: {name_strref}")

with open(TLK_PATH, 'rb') as f:
    tlk_data = f.read()

strref_count = struct.unpack('<I', tlk_data[0x0A:0x0E])[0]
table_offset = 0x12
entry_size = 0x1A

base = table_offset + name_strref * entry_size
str_offset = struct.unpack('<I', tlk_data[base+0x12:base+0x16])[0]
str_length = struct.unpack('<I', tlk_data[base+0x16:base+0x1A])[0]

raw_bytes = tlk_data[str_offset:str_offset+str_length]
print(f"Сырые байты: {raw_bytes}")

print("\nПопытка декодировать:")
try:
    print(f"UTF-8:   {raw_bytes.decode('utf-8')}")
except Exception as e:
    print(f"UTF-8:   Ошибка ({e})")

try:
    print(f"CP1251:  {raw_bytes.decode('cp1251')}")
except Exception as e:
    print(f"CP1251:  Ошибка ({e})")

try:
    print(f"UTF-16LE:{raw_bytes.decode('utf-16le')}")
except Exception as e:
    print(f"UTF-16LE:Ошибка ({e})")

input("\nНажмите Enter...")