import os
import struct

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

def dump_are():
    print(f"Проверяем папку: {RAW_DIR}")
    if not os.path.exists(RAW_DIR):
        print("[-] ОШИБКА: Папка не существует! Проверьте путь.")
        return

    files = [f for f in os.listdir(RAW_DIR) if f.upper().endswith('.ARE')]
    print(f"[*] Найдено файлов .ARE: {len(files)}")
    
    if not files:
        print("[-] ОШИБКА: В папке нет файлов с расширением .ARE")
        return

    # Берем первый попавшийся файл для анализа
    filename = files[0]
    filepath = os.path.join(RAW_DIR, filename)
    print(f"\n[*] Анализ файла: {filename}")
    
    try:
        with open(filepath, 'rb') as f:
            header = f.read(128)
            
            sig = header[:4]
            ver = header[4:8]
            print(f"Сигнатура: {sig} (Версия: {ver.decode('ascii', errors='ignore')})")
            
            # Выводим все смещения от 0x50 до 0x70
            print("\nЗначения в заголовке (Little Endian):")
            for offset in range(0x50, 0x70, 4):
                val = struct.unpack('<I', header[offset:offset+4])[0]
                print(f"Смещение 0x{offset:02X}: {val}")
                
    except Exception as e:
        print(f"[-] Ошибка при чтении файла: {e}")

if __name__ == "__main__":
    dump_are()
    input("\nНажмите Enter, чтобы закрыть окно...")
