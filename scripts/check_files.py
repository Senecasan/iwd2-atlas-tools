import os

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"

are_count = 0
itm_count = 0
cre_count = 0
are_samples = []
itm_samples = []

for root, dirs, files in os.walk(RAW_DIR):
    for fn in files:
        if fn.upper().endswith('.ARE'):
            are_count += 1
            if len(are_samples) < 3: are_samples.append(os.path.join(root, fn))
        elif fn.upper().endswith('.ITM'):
            itm_count += 1
            if len(itm_samples) < 3: itm_samples.append(os.path.join(root, fn))
        elif fn.upper().endswith('.CRE'):
            cre_count += 1

print(f"Найдено .ARE файлов: {are_count}")
print(f"Примеры: {are_samples}")
print(f"\nНайдено .ITM файлов: {itm_count}")
print(f"Примеры: {itm_samples}")
print(f"\nНайдено .CRE файлов: {cre_count}")
input("Enter...")