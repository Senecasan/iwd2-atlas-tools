import os
import struct
import sqlite3
import traceback

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"

def main():
    print("Подключение к БД...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS creatures_stats (
            resref TEXT PRIMARY KEY,
            hp INTEGER,
            ac INTEGER,
            xp INTEGER
        )
    ''')
    cursor.execute("DELETE FROM creatures_stats")
    conn.commit()

    print("Поиск и разбор .CRE файлов (HP, AC, XP)...")
    count = 0

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.CRE'): continue
            path = os.path.join(root, fn)
            resref = fn[:-4].upper()

            try:
                with open(path, 'rb') as f:
                    d = f.read()
                
                if len(d) < 0x62E or d[:4] != b'CRE ': continue
                
                # Читаем статы
                xp = struct.unpack('<I', d[0x14:0x18])[0]
                hp = struct.unpack('<H', d[0x24:0x26])[0]
                ac = struct.unpack('<H', d[0x46:0x48])[0]
                
                # Если HP = 0 (бывает у невидимых маркеров), ставим 1
                if hp == 0: hp = 1

                cursor.execute('''
                    INSERT INTO creatures_stats (resref, hp, ac, xp)
                    VALUES (?, ?, ?, ?)
                ''', (resref, hp, ac, xp))
                
                count += 1
            except Exception:
                pass

    conn.commit()
    conn.close()
    print(f"\nГотово! Обработано существ: {count}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")