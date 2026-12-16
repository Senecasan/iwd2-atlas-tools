import json
import os

ITEM_NAMES_JSON = r"C:\Games\IWD2_Atlas_Tools\item_names_report.json"
NAMES_JSON = r"C:\Games\IWD2_Atlas_Tools\cre_names_dialogs_report.json"

print("--- ПРОВЕРКА ITEM_NAMES ---")
if os.path.exists(ITEM_NAMES_JSON):
    with open(ITEM_NAMES_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
        print(f"Всего предметов в словаре: {len(data)}")
        print("Первые 5 ключей:", list(data.keys())[:5])
        print("Есть ли MISC07?", "MISC07" in data)
        print("Есть ли misc07?", "misc07" in data)
else:
    print("Файл item_names_report.json НЕ НАЙДЕН!")

print("\n--- ПРОВЕРКА CRE_NAMES ---")
if os.path.exists(NAMES_JSON):
    with open(NAMES_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
        print(f"Всего NPC в словаре: {len(data)}")
        print("Первые 5 ключей:", list(data.keys())[:5])
        print("Есть ли 10HEDRON?", "10HEDRON" in data)
        if "10HEDRON" in data:
            print("Что внутри 10HEDRON:", data["10HEDRON"])
else:
    print("Файл cre_names_dialogs_report.json НЕ НАЙДЕН!")