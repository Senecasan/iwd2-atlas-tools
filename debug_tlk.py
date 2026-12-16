import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TLK_PATH = None

for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.lower() == 'dialog.tlk':
            TLK_PATH = os.path.join(root, fn)
            break

if TLK_PATH:
    with open(TLK_PATH, 'rb') as f:
        d = f.read(32)
    print("Первые 32 байта dialog.tlk:")
    hexs = ' '.join(f'{b:02x}' for b in d)
    asci = ''.join(chr(b) if 32 <= b < 127 else '.' for b in d)
    print(f"HEX: {hexs}")
    print(f"ASCII: {asci}")
    
    # Попробуем разные смещения
    import struct
    print("\nПроверка смещений:")
    for off, name in [(0x08, "0x08"), (0x0A, "0x0A"), (0x0C, "0x0C"), (0x10, "0x10")]:
        if off + 4 <= len(d):
            val = struct.unpack('<I', d[off:off+4])[0]
            print(f"  {name}: {val} (0x{val:x})")
else:
    print("dialog.tlk не найден")
input("\nНажмите Enter...")