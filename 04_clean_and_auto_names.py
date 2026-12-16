import json
import os
import re

REPORTS_DIR = r"C:\Games\IWD2_Atlas_Tools\reports"
CRE_JSON = os.path.join(REPORTS_DIR, "cre_names_dialogs_report.json")
DLG_JSON = os.path.join(REPORTS_DIR, "dlg_report.json")

def main():
    print("Извлечение имен NPC (расширенный фильтр)...")
    
    if not os.path.exists(CRE_JSON):
        print("Ошибка: cre_names_dialogs_report.json не найден!")
        return

    with open(CRE_JSON, 'r', encoding='utf-8') as f:
        cre_data = json.load(f)
        
    dlg_data = {}
    if os.path.exists(DLG_JSON):
        with open(DLG_JSON, 'r', encoding='utf-8') as f:
            dlg_data = json.load(f)

    def get_prefix_name(cre_ref):
        """Генерация имени по префиксу, если TLK пуст"""
        ref = cre_ref.upper()
        # Убираем цифры в начале (например, 20ORCACH -> ORCACH)
        clean_ref = re.sub(r'^\d+', '', ref)
        
        if 'GOB' in clean_ref: return 'Гоблин'
        if 'ORC' in clean_ref: return 'Орк'
        if 'SOLDR' in clean_ref: return 'Солдат'
        if 'MALE' in clean_ref: return 'Мужчина'
        if 'FEMALE' in clean_ref: return 'Женщина'
        if 'WOLF' in clean_ref: return 'Волк'
        if 'KEG' in clean_ref: return 'Бочка' # DYNOKEG, 20KEG
        if 'SALFRO' in clean_ref: return 'Саламандра' # 61SALFRO
        if 'ARCHON' in clean_ref: return 'Архонт'
        if 'RAKSHA' in clean_ref: return 'Ракшаса'
        if 'DERETH' in clean_ref: return 'Дерет'
        if 'SABRIN' in clean_ref: return 'Сабрин'
        if 'IZBEL' in clean_ref: return 'Избель'
        if 'WEB' in clean_ref: return 'Паук'
        return clean_ref # Если не распознали, возвращаем очищенный код

    def is_strict_valid_name(name):
        """Мягкий фильтр: допускаем английские буквы и дефисы"""
        if not name: return False
        # Разрешаем латиницу, кириллицу, пробелы, дефисы, апострофы
        if re.match(r"^[A-Za-zА-Яа-яЁё\s\-']+$", name):
            return True
        return False

    updated_count = 0
    dialogue_found = 0

    for cre, info in cre_data.items():
        current_name = info.get('name', '')

        # 1. Если имя из TLK прошло фильтр — оставляем
        if is_strict_valid_name(current_name) and len(current_name) > 2:
            continue
            
        # 2. Если имя мусорное, пробуем найти в диалогах
        info['name'] = ""
        dlg_file = info.get('dialog', '').upper()
        found_name = None
        
        if dlg_file in dlg_data:
            dialogs = dlg_data[dlg_file].get('first_dialogs', [])
            for text in dialogs:
                match = re.search(r'(?:Меня зовут|Моё имя|Мое имя|Зовут меня|Я\s*[-—]\s*)\s*([А-ЯЁA-Z][а-яёa-z\-]+(?:\s+[А-ЯЁA-Z][а-яёa-z\-]+)?)', text)
                if match:
                    found_name = match.group(1).strip()
                    break
        
        if found_name and is_strict_valid_name(found_name):
            info['name'] = found_name
            dialogue_found += 1
            continue

        # 3. Если в диалоге нет, берем префикс (Orc, Goblin, и т.д.)
        prefix = get_prefix_name(cre)
        if prefix:
            info['name'] = prefix
            updated_count += 1

    with open(CRE_JSON, 'w', encoding='utf-8') as f:
        json.dump(cre_data, f, ensure_ascii=False, indent=2)

    print(f"Готово!")
    print(f" - Имен найдено в диалогах: {dialogue_found}")
    print(f" - Заменено на префиксы/очищенные коды: {updated_count}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")