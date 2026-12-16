import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TARGETS = ["00LEAT97.ITM", "00SWDT97.ITM"]

def dump_item(filename):
    path = None
    for root, dirs, files in os.walk(RAW_DIR):
        if filename in files:
            path = os.path.join(root, filename)
            break
            
    if not path:
        print(f"Файл {filename} не найден в {RAW_DIR}")
        return

    print(f"\n=== Разбор {filename} ===")
    with open(path, 'rb') as f:
        d = f.read()

    if len(d) < 0x70 or d[:4] != b'ITM ': return

    item_type = struct.unpack('<H', d[0x1C:0x1E])[0]
    print(f"Тип предмета (0x1C): {item_type}")

    # Смещение и количество эффектов
    effects_offset = struct.unpack('<I', d[0x6A:0x6E])[0]
    effects_count = struct.unpack('<H', d[0x6E:0x70])[0]

    print(f"Оффсет эффектов (0x6A): {hex(effects_offset)}")
    print(f"Кол-во эффектов (0x6E): {effects_count}")

    if effects_offset == 0 or effects_count == 0:
        print("ЭФФЕКТОВ НЕТ (возможно, статы зашиты в другом месте).")
        return

    for i in range(effects_count):
        base = effects_offset + i * 0x30
        if base + 0x30 > len(d): break
        
        opcode = struct.unpack('<H', d[base:base+2])[0]
        param1 = struct.unpack('<i', d[base+4:base+8])[0]
        param2 = struct.unpack('<i', d[base+8:base+12])[0]
        
        # Переводим известные опкоды для наглядности
        op_name = ""
        if opcode == 0: op_name = "AC (Броня)"
        elif opcode == 73: op_name = "Damage (Урон)"
        
        print(f"  Эффект {i}: Opcode={opcode} ({op_name}), Param1={param1}, Param2={param2}")

if __name__ == "__main__":
    for target in TARGETS:
        dump_item(target)
    input("\nНажмите Enter...")