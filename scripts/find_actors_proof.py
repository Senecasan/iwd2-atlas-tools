import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

# Будем искать имена существ, которые точно есть в этих локациях
SEARCH_TERMS = [b"1000_Goblin_01", b"10FIRTHA", b"GOB_DEAD"]

for filename in os.listdir(RAW_DIR):
    if not filename.upper().endswith('.ARE'):
        continue
        
    filepath = os.path.join(RAW_DIR, filename)
    
    with open(filepath, 'rb') as f:
        data = f.read()
        
        for term in SEARCH_TERMS:
            index = data.find(term)
            if index != -1:
                print(f"[+] НАЙДЕНО в {filename}: '{term.decode()}' на смещении 0x{index:X} ({index})")
                # Выводим кусочек байтов вокруг найденного имени для понимания структуры
                hex_context = data[max(0, index-4):index+20].hex().upper()
                print(f"    Байты: {hex_context}")

input("\nНажмите Enter, чтобы закрыть окно...")
