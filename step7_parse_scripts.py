import os
import re
import json

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
REPORT_PATH = r"C:\Games\IWD2_Atlas_Tools\scripts_report.json"

def parse_scripts():
    print("Начинаем разбор скриптов .BAF...")
    scripts_data = {}
    
    # Регулярные выражения для поиска
    re_set_global = re.compile(r'SetGlobal\("([^"]+)",\s*"[^"]+",\s*([0-9]+)\)')
    re_check_global = re.compile(r'(Global(?:LT|GT)?|!Global)\("([^"]+)",\s*"[^"]+"(?:,\s*([0-9]+))?\)')
    re_start_dialog = re.compile(r'StartDialog(?:NoInterrupt|Interrupt)?\("([^"]+)"')

    count = 0
    for filename in os.listdir(RAW_DIR):
        if not filename.upper().endswith('.BAF'):
            continue
            
        filepath = os.path.join(RAW_DIR, filename)
        script_name = filename[:-4].upper()
        
        try:
            with open(filepath, 'r', encoding='cp1251', errors='replace') as f:
                content = f.read()
                
            # Ищем установки переменных
            sets = []
            for match in re_set_global.finditer(content):
                sets.append({"var": match.group(1), "value": match.group(2)})
                
            # Ищем проверки переменных
            checks = []
            for match in re_check_global.finditer(content):
                checks.append({
                    "type": match.group(1),
                    "var": match.group(2),
                    "value": match.group(3) if match.group(3) else "exists"
                })
                
            # Ищем запуск диалогов
            dialogs = []
            for match in re_start_dialog.finditer(content):
                dialogs.append(match.group(1).upper())
                
            if sets or checks or dialogs:
                scripts_data[script_name] = {
                    "checks": checks,
                    "sets": sets,
                    "start_dialogs": list(set(dialogs)) # Убираем дубликаты
                }
                count += 1
                
        except Exception as e:
            pass

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(scripts_data, f, ensure_ascii=False, indent=2)
        
    print(f"[+] Обработано скриптов с логикой: {count}")
    print(f"[+] Отчет сохранен: {REPORT_PATH}")

if __name__ == "__main__":
    parse_scripts()
    input("\nНажмите Enter, чтобы закрыть окно...")