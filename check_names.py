import json
import os

path = r"C:\Games\IWD2_Atlas_Tools\reports\cre_names_dialogs_report.json"

print(f"Проверка файла: {path}")
if not os.path.exists(path):
    print("ОШИБКА: Файл не найден! Запусти step20!")
else:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    for key in ["10REIG", "10HEDRON", "10ELDGUL", "12SWIFTH"]:
        if key in data:
            print(f"{key}: {data[key]}")
        else:
            print(f"{key}: ОТСУТСТВУЕТ В БАЗЕ")

input("\nНажмите Enter...")