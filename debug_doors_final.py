import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

def dump_doors():
    path = None
    for root, dirs, files in os.walk(RAW_DIR):
        if "AR1000.ARE" in files:
            path = os.path.join(root, "AR1000.ARE")
            break

    if not path:
        print("AR1000.ARE не найден!")
        return

    with open(path, 'rb') as f:
        d = f.read()

    doors_offset = struct.unpack('<I', d[0x78:0x7C])[0]
    doors_count = struct.unpack('<H', d[0x7C:0x7E])[0]

    print(f"Смещение дверей: {hex(doors_offset)}")
    print(f"Количество дверей: {doors_count}\n")

    for i in range(min(3, doors_count)): # Смотрим первые 3 двери
        base = doors_offset + i * 0xC0
        name = d[base:base+8].rstrip(b'\x00').decode('ascii', errors='replace')
        
        # Выводим байты, где должен быть Bounding Box (от 0x20 до 0x30)
        hex_bytes = " ".join(f"{b:02X}" for b in d[base+0x20:base+0x30])
        
        print(f"Дверь {i+1}: {name}")
        print(f"  Байты (0x20-0x30): {hex_bytes}")

dump_doors()
input("\nНажмите Enter...")