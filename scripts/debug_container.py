import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

def main():
    target = 'AR1004.ARE'
    path = os.path.join(RAW_DIR, target)
    
    with open(path, 'rb') as f:
        d = f.read()

    # Читаем смещение до контейнеров
    cont_offset = struct.unpack('<I', d[0x80:0x84])[0]
    cont_count  = struct.unpack('<H', d[0x84:0x86])[0]

    print(f"Смещение контейнеров: 0x{cont_offset:x}, Количество: {cont_count}\n")

    # Читаем первый контейнер (размер 0xC0 = 192 байта)
    base = cont_offset
    print(f"--- ДАМП ПЕРВОГО КОНТЕЙНЕРА (0x{base:x}) ---")
    for i in range(0, 0xC0, 16):
        chunk = d[base+i:base+i+16]
        hexs = ' '.join(f'{b:02x}' for b in chunk)
        asci = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
        print(f"  {i:02x}: {hexs:<48} {asci}")

    print("\n--- ДАМП ВТОРОГО КОНТЕЙНЕРА (0x%x) ---" % (base + 0xC0))
    base2 = base + 0xC0
    for i in range(0, 0xC0, 16):
        chunk = d[base2+i:base2+i+16]
        hexs = ' '.join(f'{b:02x}' for b in chunk)
        asci = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
        print(f"  {i:02x}: {hexs:<48} {asci}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")