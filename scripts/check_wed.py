import struct
import os
from PIL import Image

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
BG_DIR = r"C:\Games\IWD2_Atlas_Raw\Maps_BG"
TARGET = "AR1000"

def get_wed_size():
    path = None
    for root, dirs, files in os.walk(RAW_DIR):
        if f"{TARGET}.WED" in files:
            path = os.path.join(root, f"{TARGET}.WED")
            break
    if not path: return "WED файл не найден"
    
    with open(path, 'rb') as f:
        d = f.read()
    
    try:
        overlay_offset = struct.unpack('<I', d[0x10:0x14])[0]
        w = struct.unpack('<I', d[overlay_offset:overlay_offset+4])[0]
        h = struct.unpack('<I', d[overlay_offset+4:overlay_offset+8])[0]
        return f"{w} x {h} тайлов (в пикселях: {w*64} x {h*64})"
    except Exception as e:
        return f"Ошибка чтения WED: {e}"

def get_are_size():
    path = None
    for root, dirs, files in os.walk(RAW_DIR):
        if f"{TARGET}.ARE" in files:
            path = os.path.join(root, f"{TARGET}.ARE")
            break
    if not path: return "ARE файл не найден"
    
    with open(path, 'rb') as f:
        d = f.read()
    
    try:
        # В IWD2 ширина и высота в .ARE часто лежат на 0x28 и 0x2C
        w = struct.unpack('<I', d[0x28:0x2C])[0]
        h = struct.unpack('<I', d[0x2C:0x30])[0]
        return f"{w} x {h} тайлов"
    except Exception as e:
        return f"Ошибка чтения ARE: {e}"

def get_png_size():
    path = os.path.join(BG_DIR, f"{TARGET}.png")
    if not os.path.exists(path): return "PNG файл не найден"
    
    try:
        with Image.open(path) as img:
            return f"{img.width} x {img.height} пикселей"
    except Exception as e:
        return f"Ошибка чтения PNG: {e}"

print(f"=== Размеры для {TARGET} ===")
print(f"WED (игра): {get_wed_size()}")
print(f"ARE (игра): {get_are_size()}")
print(f"PNG (картинка): {get_png_size()}")

input("\nНажмите Enter, чтобы закрыть...")