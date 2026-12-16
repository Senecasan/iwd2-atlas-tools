import struct

path = r"C:\Games\IWD2_Atlas_Raw\AR1000.ARE"
with open(path, 'rb') as f:
    d = f.read()

print(f"Размер файла: {len(d)} байт\n")
print("Дамп заголовка (смещение : значение uint32 : hex):")

# Смотрим с 0x40 по 0x90
for i in range(0x40, 0x94, 4):
    val = struct.unpack('<I', d[i:i+4])[0]
    print(f"0x{i:02X} : {val:10} : {hex(val)}")

input("\nНажмите Enter...")