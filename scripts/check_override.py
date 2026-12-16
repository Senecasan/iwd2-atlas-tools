import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OVERRIDE_DIR = os.path.join(RAW_DIR, "override")

files_to_check = ["10REIG.CRE", "10HEDRON.CRE", "12SWIFTH.CRE", "10ELDGUL.CRE"]

print("Проверка файлов из папки override...")

for cre_file in files_to_check:
    path = os.path.join(OVERRIDE_DIR, cre_file)
    if not os.path.exists(path):
        print(f"{cre_file}: НЕТ В OVERRIDE")
        continue
        
    with open(path, 'rb') as f:
        d = f.read()
        
    long_name = struct.unpack('<I', d[0x08:0x0C])[0]
    short_name = struct.unpack('<I', d[0x0C:0x10])[0]
    
    print(f"{cre_file} (из override):")
    print(f"  StrRef на 0x08 (Long):  {long_name}")
    print(f"  StrRef на 0x0C (Short): {short_name}")
    print()

input("\nНажмите Enter...")