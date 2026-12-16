import os
import re

TARGETS = [
    r"C:\Games\IWD2_Atlas_Raw\10BROGAN.CRE",
    r"C:\Games\IWD2_Atlas_Raw\10GOB.CRE",
    r"C:\Games\IWD2_Atlas_Raw\10GOBD.CRE"
]

# Префиксы предметов в IWD2
PREFIXES = ('SW', 'AX', 'LD', 'SHLD', 'POTN', 'MISC', 'AROW', 'BOLT', 'CLUB', 'HAMM', 'DAGG', 'LEAT', 'CHAN', 'PLAT', 'HELM', 'BOOT', 'SPER', 'DART', 'RING', 'AMUL')

for path in TARGETS:
    if not os.path.exists(path):
        continue

    print(f"\n--- Поиск предметов в {os.path.basename(path)} ---")
    with open(path, 'rb') as f:
        d = f.read()

    found = False
    for i in range(len(d) - 8):
        chunk = d[i:i+8]
        try:
            s = chunk.decode('ascii').upper()
            if any(s.startswith(p) for p in PREFIXES) and re.match(r'^[A-Z0-9_]+$', s):
                print(f"  Смещение 0x{i:04X}: {s}")
                found = True
        except:
            pass
        
    if not found:
        print("  Строки с префиксами предметов не найдены (возможно, лут спавнится скриптом).")
        
    # Дампим область заголовка 0x2B0 - 0x300
    print("  Дамп области 0x2B0 - 0x300:")
    for i in range(0x2B0, min(0x300, len(d)), 16):
        row = d[i:i+16]
        hexs = ' '.join(f'{b:02X}' for b in row)
        asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in row)
        print(f"    {i:04X}  {hexs:<48}  {asc}")

input("\nНажмите Enter...")