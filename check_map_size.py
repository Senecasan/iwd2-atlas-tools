import struct
import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

def check_size(area):
    path = None
    for root, dirs, files in os.walk(RAW_DIR):
        if f"{area}.ARE" in files:
            path = os.path.join(root, f"{area}.ARE")
            break
            
    if not path:
        print(f"Файл {area}.ARE не найден")
        return

    with open(path, 'rb') as f:
        d = f.read()
        
    # В IWD2 ширина и высота в тайлах лежат на смещениях 0x20 и 0x22
    width_tiles = struct.unpack('<H', d[0x20:0x22])[0]
    height_tiles = struct.unpack('<H', d[0x22:0x24])[0]
    
    print(f"Локация: {area}")
    print(f"Ширина (в тайлах): {width_tiles}")
    print(f"Высота (в тайлах): {height_tiles}")
    
    # Обычно 1 тайл в IWD2 = 64 пикселя
    print(f"Примерная ширина в пикселях: {width_tiles * 64}")
    print(f"Примерная высота в пикселях: {height_tiles * 64}")

if __name__ == "__main__":
    check_size("AR1000")
    input("\nНажмите Enter...")