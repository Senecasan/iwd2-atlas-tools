import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TARGET_FILE = 'AR1006.ARE'

def dump_container():
    path = os.path.join(RAW_DIR, TARGET_FILE)
    with open(path, 'rb') as f:
        d = f.read()

    # Получаем оффсет контейнеров
    cont_offset = struct.unpack('<I', d[0x80:0x84])[0]
    
    # Берем первый контейнер (Crate 1)
    base = cont_offset
    
    print(f"=== Дамп первого контейнера в {TARGET_FILE} ===")
    print(f"Смещение контейнеров в файле: {hex(cont_offset)}")
    print(f"Байты с {hex(base)} по {hex(base + 0xC0)}:\n")

    # Выводим по 16 байт с адресами
    for i in range(0, 0xC0, 16):
        chunk = d[base+i : base+i+16]
        hex_str = " ".join(f"{b:02X}" for b in chunk)
        # Декодируем ASCII, чтобы сразу видеть имена
        ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
        print(f"+{i:04X}: {hex_str}  |{ascii_str}|")

if __name__ == "__main__":
    dump_container()
    input("\nНажмите Enter...")