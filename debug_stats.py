import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TARGETS = ["00LEAT97.ITM", "00SWDT97.ITM"]

def dump_debug(filename):
    path = None
    for root, dirs, files in os.walk(RAW_DIR):
        if filename in files:
            path = os.path.join(root, filename)
            break
    if not path:
        print(f"Файл {filename} не найден")
        return
    with open(path, 'rb') as f:
        d = f.read()
    
    print(f"\n=== {filename} ===")
    
    # 1. Ищем базовый AC (для брони)
    if "LEAT" in filename:
        print("Поиск базового AC в заголовке (0x40 - 0x50):")
        for i in range(0x40, 0x50, 2):
            val = struct.unpack('<H', d[i:i+2])[0]
            if val > 0 and val < 20: # AC обычно от 1 до 10
                print(f"  +{i:02X}: {val}")

    # 2. Ищем урон (для оружия)
    if "SWDT" in filename:
        abilities_offset = struct.unpack('<I', d[0x64:0x68])[0]
        print(f"Abilities Offset (0x64): {hex(abilities_offset)}")
        
        if abilities_offset > 0 and abilities_offset < len(d):
            # Выводим 16 байт, начиная с оффсета способности
            chunk = d[abilities_offset:abilities_offset+16]
            hex_str = " ".join(f"{b:02X}" for b in chunk)
            print(f"  Байты способности: {hex_str}")
            
            # Проверяем возможные смещения для кубиков урона
            for shift in range(0, 8):
                if abilities_offset + shift + 1 < len(d):
                    dice_thrown = d[abilities_offset + shift]
                    dice_size = d[abilities_offset + shift + 1]
                    # Проверяем, похоже ли это на реальные кубики (обычно 1d6, 2d4, 1d10 и т.д.)
                    if dice_thrown in [1, 2, 3] and dice_size in [4, 6, 8, 10, 12, 20]:
                        print(f"  Возможный урон на +{shift:02X}: {dice_thrown}d{dice_size}")

if __name__ == "__main__":
    for target in TARGETS:
        dump_debug(target)
    input("\nНажмите Enter...")