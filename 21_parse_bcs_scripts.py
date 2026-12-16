import os
import re
import json

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
BCS_BAF_DIR = os.path.join(RAW_DIR, "BCS_BAF")
OUT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\bcs_full_report.json"

def classify_script(filename):
    """Определяет тип скрипта по имени"""
    fn = filename.upper()
    if fn.startswith('AR') and fn[2:6].isdigit():
        return 'area'          # AR1000.BAF -> скрипт зоны AR1000
    if fn.startswith('US'):
        return 'custom'        # USJOIN.BAF -> кастомный мод
    if fn.startswith('WT'):
        return 'ai_generic'    # WTARSGT.BAF -> generic AI
    if fn.startswith('SP'):
        return 'spell'         # SPxxx.BAF -> эффект спелла
    if fn.startswith('B'):
        return 'utility'       # BALDUR.BAF -> утилита
    if fn.startswith('D'):
        return 'dialogue'      # DPLAYER.BAF -> для диалога
    return 'other'

def main():
    print("Поиск и разбор скриптов (.BAF) и диалогов (.D)...")
    report = {}
    script_types = {}
    
    # Определяем, где искать .BAF (в корне или в BCS_BAF)
    baf_scan_dir = BCS_BAF_DIR if os.path.exists(BCS_BAF_DIR) else RAW_DIR
    print(f"Сканирование скриптов (.BAF) в: {baf_scan_dir}")

    # 1. Сканируем .BAF
    for root, dirs, files in os.walk(baf_scan_dir):
        for fn in files:
            if not fn.upper().endswith('.BAF'): continue
            script_name = fn[:-4].upper()
            path = os.path.join(root, fn)
            script_type = classify_script(fn)
            script_types[script_type] = script_types.get(script_type, 0) + 1
            
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Извлекаем команды с очисткой (strip) и в верхний регистр (upper)
                create_items = [x.strip().upper() for x in re.findall(r'(?:CreateItem|GiveItemCreate)\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                take_items = [x.strip().upper() for x in re.findall(r'TakePartyItem\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                globals_set = re.findall(r'SetGlobal\s*\(\s*"([^"]+)",\s*"([^"]+)",\s*(\d+)\s*\)', content, re.IGNORECASE)
                change_area = [x.strip().upper() for x in re.findall(r'ChangeArea\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                start_store = [x.strip().upper() for x in re.findall(r'StartStore\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                
                if create_items or take_items or globals_set or change_area or start_store:
                    report[script_name] = {
                        'type': script_type,
                        'create_items': sorted(list(set(create_items))),
                        'take_items': sorted(list(set(take_items))),
                        'globals_set': [{'name': g[0], 'scope': g[1], 'value': int(g[2])} for g in globals_set],
                        'change_area': sorted(list(set(change_area))),
                        'start_store': sorted(list(set(start_store))),
                    }
            except Exception as e:
                print(f"[!] Ошибка .BAF {fn}: {e}")

    # 2. Сканируем .D (диалоги)
    print(f"Сканирование диалогов (.D) в: {RAW_DIR}")
    for root, dirs, files in os.walk(RAW_DIR):
        if 'override' in root.lower(): continue # Пропускаем дубликаты
        
        for fn in files:
            if not fn.upper().endswith('.D'): continue
            dlg_name = fn[:-2].upper()
            path = os.path.join(root, fn)
            
            try:
                with open(path, 'r', encoding='cp1251', errors='replace') as f:
                    content = f.read()
                
                start_store = [x.strip().upper() for x in re.findall(r'StartStore\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                give_items = [x.strip().upper() for x in re.findall(r'(?:CreateItem|GiveItemCreate)\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                take_items = [x.strip().upper() for x in re.findall(r'TakePartyItem\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                change_area = [x.strip().upper() for x in re.findall(r'ChangeArea\s*\(\s*"([^"]+)"', content, re.IGNORECASE)]
                globals_set = re.findall(r'SetGlobal\s*\(\s*"([^"]+)",\s*"([^"]+)",\s*(\d+)\s*\)', content, re.IGNORECASE)
                
                if start_store or give_items or take_items or change_area or globals_set:
                    # Если запись уже есть из .BAF, мы её обновляем/дополняем
                    if dlg_name not in report:
                        report[dlg_name] = {'type': 'dialogue', 'create_items': [], 'take_items': [], 'globals_set': [], 'change_area': [], 'start_store': []}
                    
                    report[dlg_name]['start_store'] = sorted(list(set(report[dlg_name].get('start_store', []) + start_store)))
                    report[dlg_name]['create_items'] = sorted(list(set(report[dlg_name].get('create_items', []) + give_items)))
                    report[dlg_name]['take_items'] = sorted(list(set(report[dlg_name].get('take_items', []) + take_items)))
                    report[dlg_name]['change_area'] = sorted(list(set(report[dlg_name].get('change_area', []) + change_area)))
                    
                    existing_globals = report[dlg_name].get('globals_set', [])
                    new_globals = [{'name': g[0], 'scope': g[1], 'value': int(g[2])} for g in globals_set]
                    # Простая дедупликация глобалов по кортежу (name, scope, value)
                    seen = {(g['name'], g['scope'], g['value']) for g in existing_globals}
                    for ng in new_globals:
                        if (ng['name'], ng['scope'], ng['value']) not in seen:
                            existing_globals.append(ng)
                            seen.add((ng['name'], ng['scope'], ng['value']))
                    report[dlg_name]['globals_set'] = existing_globals
                    
            except Exception as e:
                print(f"[!] Ошибка .D {fn}: {e}")

    # Сохраняем отчет
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n=== Статистика по типам скриптов (BAF) ===")
    for t, cnt in sorted(script_types.items(), key=lambda x: -x[1]):
        print(f"  {t}: {cnt} файлов")
    
    print(f"\n=== Найдено полезных данных ===")
    print(f"Всего файлов с извлекаемыми данными: {len(report)}")
    
    total_stores = sum(len(r.get('start_store', [])) for r in report.values())
    total_creates = sum(len(r.get('create_items', [])) for r in report.values())
    total_changes = sum(len(r.get('change_area', [])) for r in report.values())
    total_globals = sum(len(r.get('globals_set', [])) for r in report.values())
    
    print(f"  StartStore (магазины): {total_stores}")
    print(f"  CreateItem (спавн):   {total_creates}")
    print(f"  ChangeArea (переходы): {total_changes}")
    print(f"  SetGlobal (квесты):   {total_globals}")
    print(f"\nОтчет: {OUT_PATH}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")