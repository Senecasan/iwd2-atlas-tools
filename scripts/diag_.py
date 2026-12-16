import os
import re
import json

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

# 1. Проверяем, есть ли CreateItem в скриптах гоблинов
print("=== CreateItem в скриптах гоблинов ===")
for fn in ["10GOB.BAF", "10GOBD.BAF", "10GOBAR.BAF", "10GOBARD.BAF"]:
    path = os.path.join(RAW_DIR, fn)
    if not os.path.exists(path):
        print(f"  ❌ {fn}")
        continue
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    items = re.findall(r'(?:CreateItem|GiveItemCreate)\s*\(\s*"([^"]+)"', content, re.IGNORECASE)
    print(f"  {fn}: {sorted(set(items)) if items else 'нет CreateItem'}")

# 2. Проверяем 10GOHAR — диалог и скрипт
print("\n=== 10GOHAR ===")
for ext in [".D", ".BAF"]:
    path = os.path.join(RAW_DIR, f"10GOHAR{ext}")
    if not os.path.exists(path):
        print(f"  ❌ 10GOHAR{ext}")
        continue
    enc = 'cp1251' if ext == '.D' else 'utf-8'
    with open(path, 'r', encoding=enc, errors='replace') as f:
        content = f.read()
    stores = re.findall(r'StartStore\s*\(\s*"([^"]+)"', content, re.IGNORECASE)
    print(f"  10GOHAR{ext}: StartStore = {sorted(set(stores)) if stores else 'нет'}")

# 3. Проверяем 10GUTHE
print("\n=== 10GUTHE ===")
for ext in [".D", ".BAF"]:
    path = os.path.join(RAW_DIR, f"10GUTHE{ext}")
    if not os.path.exists(path):
        print(f"  ❌ 10GUTHE{ext}")
        continue
    enc = 'cp1251' if ext == '.D' else 'utf-8'
    with open(path, 'r', encoding=enc, errors='replace') as f:
        content = f.read()
    stores = re.findall(r'StartStore\s*\(\s*"([^"]+)"', content, re.IGNORECASE)
    print(f"  10GUTHE{ext}: StartStore = {sorted(set(stores)) if stores else 'нет'}")

# 4. Показываем, что в bcs_report для AR1000 и гоблинов
print("\n=== bcs_report для AR1000 и гоблинов ===")
bcs_path = r"C:\Games\IWD2_Atlas_Tools\reports\bcs_full_report.json"
if os.path.exists(bcs_path):
    with open(bcs_path, 'r', encoding='utf-8') as f:
        bcs = json.load(f)
    for key in ["AR1000", "10GOB", "10GOBD", "10GOBAR", "10GOBARD", "10GOHAR", "10GUTHE"]:
        if key in bcs:
            print(f"  {key}: type={bcs[key].get('type')}, create_items={bcs[key].get('create_items')[:3]}..., start_store={bcs[key].get('start_store')}")
        else:
            print(f"  {key}: не найден в bcs_report")

input("\nНажмите Enter...")