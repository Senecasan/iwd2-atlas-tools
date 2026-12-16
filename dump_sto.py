import os
import struct

STO_PATH = r"C:\Games\IWD2_Atlas_Raw\00BASHS1.STO"

def dump_sto():
    if not os.path.exists(STO_PATH):
        print(f"❌ Файл не найден: {STO_PATH}")
        return

    print(f"--- Дамп файла: {STO_PATH} ---\n")
    
    with open(STO_PATH, 'rb') as f:
        d = f.read(512) # Читаем первые 512 байт
        
    for i in range(0, len(d), 16):
        row = d[i:i+16]
        hexs = ' '.join(f'{b:02X}' for b in row)
        asc  = ''.join(chr(b) if 32 <= b < 127 else '.' for b in row)
        print(f'{i:04X}  {hexs:<48}  {asc}')

if __name__ == "__main__":
    dump_sto()
    input("\nНажмите Enter, чтобы закрыть...")