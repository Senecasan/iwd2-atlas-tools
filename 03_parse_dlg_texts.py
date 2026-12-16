import os
import json
import re

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
REPORT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\dlg_report.json"

def is_valid_dialog(text, resref):
    text = text.strip()
    if len(text) < 5: return False
    if text.upper() == resref.upper(): return False
    
    # ЖЕСТКИЙ ФИЛЬТР: если есть скобки — это скриптовая команда, а не текст
    if '(' in text or ')' in text: return False
    
    script_words = ['GOTO', 'THEN', 'REPLY', 'EXIT', 'DO', 'IF ', 'Global', 'SetGlobal', 'True()', 'False()', 'BEGIN', 'APPEND']
    if any(word in text for word in script_words): return False
    
    if text.startswith('#') or text.startswith('/*') or text.startswith('*/'): return False
    
    letters_count = len(re.findall(r'[A-Za-zА-Яа-я]', text))
    if letters_count < 10: return False
    
    return True

def main():
    print("Поиск текстовых файлов диалогов (.D)...")
    report = {}
    count = 0

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.D'): continue
            
            resref = fn[:-2].upper() 
            path = os.path.join(root, fn)
            
            try:
                with open(path, 'rb') as f:
                    raw_data = f.read()
                
                try:
                    content = raw_data.decode('utf-8')
                except UnicodeDecodeError:
                    content = raw_data.decode('cp1251', errors='replace')
                
                raw_matches = re.findall(r'~(.*?)~', content, re.DOTALL) + re.findall(r'/\*\s*(.*?)\s*\*/', content, re.DOTALL)
                
                first_dialogs = []
                for text in raw_matches:
                    if is_valid_dialog(text, resref):
                        clean_text = text.strip()
                        if clean_text not in first_dialogs:
                            first_dialogs.append(clean_text)
                    if len(first_dialogs) >= 5:
                        break

                commands = re.findall(r'(GiveXP\(\d+\)|SetGlobal\([^)]+\)|Global\([^)]+\))', content)
                unique_cmds = list(set(commands))[:5]

                report[resref] = {
                    'first_dialogs': first_dialogs,
                    'script_logic': unique_cmds
                }
                count += 1
                
            except Exception as e:
                pass

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n[+] Обработано текстовых диалогов: {count}")
    print(f"[+] Отчет сохранен: {REPORT_PATH}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")