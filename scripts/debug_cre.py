import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
TARGET_FILE = "10FIRTH.CRE"
SEARCH_STR = b"10FIRTHA"

filepath = os.path.join(RAW_DIR, TARGET_FILE)

if os.path.exists(filepath):
    with open(filepath, 'rb') as f:
        data = f.read()
        index = data.find(SEARCH_STR)
        
        if index != -1:
            print(f"[+] Успех! Строка '10FIRTHA' найдена в {TARGET_FILE}")
            print(f"Смещение в файле: 0x{index:X} ({index})")
        else:
            print(f"[-] Строка '10FIRTHA' НЕ найдена в {TARGET_FILE}")
            # Попробуем поискать без последней 'A'
            index2 = data.find(b"10FIRTH")
            if index2 != -1:
                print(f"    Но найдена строка '10FIRTH' на смещении 0x{index2:X}")
else:
    print(f"[-] Файл {TARGET_FILE} не найден в папке!")

input("\nНажмите Enter, чтобы закрыть окно...")
