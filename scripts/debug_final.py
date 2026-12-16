import struct
import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
path = os.path.join(RAW_DIR, "AR1000.ARE")
with open(path, 'rb') as f:
    d = f.read()

# --- Переходы (Регионы) ---
reg_off = struct.unpack('<I', d[0x6C:0x70])[0]
print(f"Region offset: {hex(reg_off)}")
print("First region bytes (0x00-0x30):")
for i in range(0, 0x30, 16):
    chunk = d[reg_off+i:reg_off+i+16]
    print(f"+{i:02X}: {' '.join(f'{b:02X}' for b in chunk)}")

# --- Предметы на земле ---
item_off = struct.unpack('<I', d[0x88:0x8C])[0]
print(f"\nItem offset: {hex(item_off)}")
print("First item bytes (0x00-0x10):")
for i in range(0, 0x10, 16):
    chunk = d[item_off+i:item_off+i+16]
    print(f"+{i:02X}: {' '.join(f'{b:02X}' for b in chunk)}")

input("\nНажмите Enter...")