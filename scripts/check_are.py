import struct

# Берем локацию, где точно должны быть переходы (например, первая локация пролога)
path = r"C:\Games\IWD2_Atlas_Raw\AR1000.ARE"

with open(path, 'rb') as f:
    d = f.read()

print(f"Размер файла: {len(d)} байт")
print("--- Проверка заголовка ---")
print(f"Смещение триггеров (0x68): {struct.unpack('<I', d[0x68:0x6C])[0]}")
print(f"Кол-во триггеров (0x6C uint16): {struct.unpack('<H', d[0x6C:0x6E])[0]}")
print(f"Кол-во триггеров (0x6C uint32): {struct.unpack('<I', d[0x6C:0x70])[0]}")

print("\n--- Проверка актеров (для сверки) ---")
print(f"Смещение актеров (0x64): {struct.unpack('<I', d[0x64:0x68])[0]}")
print(f"Кол-во актеров (0x68 uint16): {struct.unpack('<H', d[0x68:0x6A])[0]}")

print("\n--- Проверка предметов на земле ---")
print(f"Смещение предметов (0x88): {struct.unpack('<I', d[0x88:0x8C])[0]}")
print(f"Кол-во предметов (0x86 uint16): {struct.unpack('<H', d[0x86:0x88])[0]}")

input("\nНажмите Enter...")