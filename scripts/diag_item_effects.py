import os
import struct

TARGETS = [
    r"C:\Games\IWD2_Atlas_Raw\USSWDK45.ITM",
    r"C:\Games\IWD2_Atlas_Raw\00SWDS91.ITM"
]

for path in TARGETS:
    if not os.path.exists(path):
        print(f"❌ Файл не найден: {path}")
        continue

    print(f"\n--- Анализ: {os.path.basename(path)} ---")
    with open(path, 'rb') as f:
        d = f.read()
    
    print(f"Размер файла: {len(d)} байт")
    
    # Читаем заголовок
    itype = struct.unpack('<H', d[0x1C:0x1E])[0]
    print(f"Тип предмета (0x1C): {itype}")
    
    # Поле Enchantment (уровень зачарования) - пробуем разные смещения
    for off in [0x38, 0x3A, 0x3C, 0x3E]:
        val = struct.unpack('<H', d[off:off+2])[0]
        if 0 < val < 20:
            print(f"Возможный Enchantment (0x{off:02X}): {val}")
    
    # Читаем эффекты
    eff_off = struct.unpack('<I', d[0x6A:0x6E])[0]
    eff_cnt = struct.unpack('<H', d[0x6E:0x70])[0]
    print(f"Эффекты: смещение={hex(eff_off)}, количество={eff_cnt}")
    
    if eff_cnt > 0 and eff_off < len(d):
        for i in range(min(eff_cnt, 10)):
            base = eff_off + i * 0x30
            if base + 0x30 > len(d): break
            opcode = struct.unpack('<H', d[base:base+2])[0]
            param1 = struct.unpack('<i', d[base+4:base+8])[0]
            param2 = struct.unpack('<i', d[base+8:base+12])[0]
            print(f"  Эффект {i}: Opcode={opcode}, Param1={param1}, Param2={param2}")

    # Читаем способности (урон)
    ab_off = struct.unpack('<I', d[0x64:0x68])[0]
    ab_cnt = struct.unpack('<H', d[0x68:0x6A])[0]
    print(f"Способности: смещение={hex(ab_off)}, количество={ab_cnt}")

input("\nНажмите Enter...")