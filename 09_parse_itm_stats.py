#!/usr/bin/env python3
"""
09_parse_itm_stats.py — ITM V2.0 (IWD2) -> таблица items_stats.   (исправленная версия)

Что исправлено относительно прежней (по IESDP «ITM V2.0» и hex-дампам 00GBGA01/00CIARMA):
  * эффекты: индекс/число блоков экипировки лежат в 0x6E (word) / 0x70 (word), а не count=0x6E.
    Из-за этого effects был пуст у всех 3869 предметов;
  * enchantment: dword по 0x60 (раньше читали «stack amount» по 0x38);
  * AC: убрано чтение 0x42 (это Lore to ID); AC — только из эффекта opcode 0;
  * урон: dice sides 0x16, dice thrown 0x18, bonus 0x1A (word) внутри расширенного заголовка (56 байт);
    прежние +0x02/+0x03 — это Location и Alternative dice. Догадочная таблица BASE_DAMAGE удалена;
  * названия opcode: прежняя таблица была неверной (1, 2, 16–20, 39, 44, 45). Теперь только проверенные
    по IESDP (BG2 opcodes), остальные выводятся как «opcode N (p1=…, p2=…)»;
  * новая колонка name_source: 'tlk' | 'guess' | 'noname' (оба strref=FFFFFFFF) | 'none' (strref есть, текст не найден). «guess» — название угадано по RESREF.
Запуск: py 09_parse_itm_stats.py [RAW_DIR] [DB_PATH] [item_names_report.json]
Служебные предметы существ 00CI*/00CW* пропускаются намеренно (как и раньше).
"""
import os, sys, re, json, struct, sqlite3, hashlib

RAW_DIR   = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw"
DB_PATH   = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\atlas.db"
ITEMS_JSON= sys.argv[3] if len(sys.argv) > 3 else r"C:\Games\IWD2_Atlas_Tools\reports\item_names_report.json"

# Проверено по IESDP (BG2 opcodes); для IWD2 номера <200 те же [H]
OPCODES = {
    0: "Бонус к AC", 1: "Атак за раунд", 6: "Харизма", 10: "Телосложение", 12: "Урон", 15: "Ловкость",
    17: "Текущие HP", 18: "Макс. HP", 19: "Интеллект", 44: "Сила", 49: "Мудрость",
    21: "Знание (Lore)", 22: "Удача", 23: "Мораль",
    27: "Сопр. кислоте", 28: "Сопр. холоду", 29: "Сопр. электричеству", 30: "Сопр. огню", 31: "Сопр. магическому урону",
    33: "Спасбросок: смерть", 34: "Спасбросок: жезлы", 35: "Спасбросок: окаменение/полиморф",
    36: "Спасбросок: дыхание", 37: "Спасбросок: заклинания",
}
SIGNED = {0, 1, 6, 10, 15, 17, 18, 19, 21, 22, 23, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 44, 49}

GUESS = [  # прежняя эвристика по RESREF — только как запасной вариант, помечается name_source='guess'
    ('BOW', 'Лук'), ('AROW', 'Стрелы'), ('BOLT', 'Болты'), ('BULL', 'Пули'), ('DART', 'Дротики'),
    ('SWDK', 'Меч'), ('SWDS', 'Меч'), ('SW1H', 'Меч'), ('WS', 'Меч'), ('SWDL', 'Длинный меч'),
    ('SWDB', 'Двуручный меч'), ('SW2H', 'Двуручный меч'), ('SWDT', 'Двуручный меч'),
    ('AX1H', 'Топор'), ('AX2H', 'Двуручный топор'), ('HAMM', 'Молот'), ('HAMT', 'Молот'), ('DAGG', 'Кинжал'),
    ('MACE', 'Булава'), ('FLAL', 'Цеп'), ('SLNG', 'Праща'), ('SPER', 'Копье'), ('STAFF', 'Посох'),
    ('CLUB', 'Дубина'), ('SHLD', 'Щит'), ('LEAT', 'Кожаная броня'), ('LD0', 'Кожаная броня'),
    ('CHAN', 'Кольчуга'), ('PLAT', 'Латы'), ('POTN', 'Зелье'), ('SCRL', 'Свиток'), ('SPWI', 'Свиток'),
    ('SPPR', 'Свиток'), ('RING', 'Кольцо'), ('AMUL', 'Амулет'), ('BOOT', 'Сапоги'), ('HELM', 'Шлем'),
    ('BELT', 'Пояс'), ('BRAC', 'Наручи'), ('GLOV', 'Перчатки'), ('CLOAK', 'Плащ'), ('GEM', 'Драгоценный камень'),
    ('KEY', 'Ключ'), ('BOOK', 'Книга'),
]

def clean_name(resref, raw):
    if raw and re.search(r'[A-Za-zА-Яа-яЁё]', raw):
        return raw.strip(), 'tlk'
    for k, v in GUESS:
        if k in resref:
            return v, 'guess'
    return f"Неизвестный ({resref})", 'none'

def u16(d, o): return struct.unpack_from('<H', d, o)[0]
def u32(d, o): return struct.unpack_from('<I', d, o)[0]
def s32(d, o): return struct.unpack_from('<i', d, o)[0]

def parse_itm(d):
    if len(d) < 0x72 or d[:4] != b'ITM ' or d[4:8] != b'V2.0':
        return None
    r = {
        'item_type': u16(d, 0x1C), 'price': max(0, s32(d, 0x34)), 'weight': u32(d, 0x4C),
        'enchantment': s32(d, 0x60),
        'name_strref': u32(d, 0x0C), 'unid_strref': u32(d, 0x08),
    }
    # расширенные заголовки (способности), 56 байт
    ab_off, ab_cnt = u32(d, 0x64), u16(d, 0x68)
    damage = ''
    if 0 < ab_off < len(d):
        for i in range(ab_cnt):
            b = ab_off + i * 0x38
            if b + 0x38 > len(d): break
            sides, thrown, bonus = d[b + 0x16], d[b + 0x18], struct.unpack_from('<h', d, b + 0x1A)[0]
            if sides > 0 and thrown > 0:
                damage = f"{thrown}d{sides}" + (f"{bonus:+d}" if bonus else "")
                break
    r['damage'] = damage
    # эффекты экипировки (feature blocks), 48 байт
    fb_off, fb_first, fb_cnt = u32(d, 0x6A), u16(d, 0x6E), u16(d, 0x70)
    ac, eff = 0, []
    if 0 < fb_off < len(d):
        for i in range(fb_cnt):
            b = fb_off + (fb_first + i) * 0x30
            if b + 0x30 > len(d): break
            op, p1, p2 = u16(d, b), s32(d, b + 4), s32(d, b + 8)
            name = OPCODES.get(op)
            if op == 0 and p2 == 0:
                ac += p1
            if name:
                eff.append(f"{name}: {p1:+d}" if op in SIGNED else f"{name}: {p1}")
            else:
                eff.append(f"opcode {op} (p1={p1}, p2={p2})")
    r['ac'], r['effects'] = ac, " | ".join(eff)
    return r

def main():
    items_json = {}
    if os.path.exists(ITEMS_JSON):
        with open(ITEMS_JSON, 'r', encoding='utf-8-sig') as f:
            items_json = json.load(f)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DROP TABLE IF EXISTS items_stats")
    cur.execute('''CREATE TABLE items_stats (
        resref TEXT PRIMARY KEY, name TEXT, item_type INTEGER, weight INTEGER, price INTEGER,
        ac INTEGER DEFAULT 0, damage TEXT DEFAULT '', effects TEXT DEFAULT '', enchantment INTEGER DEFAULT 0,
        name_source TEXT DEFAULT 'none')''')
    count = skipped = errors = 0
    seen, dups = {}, []
    src = {'tlk': 0, 'guess': 0, 'none': 0, 'noname': 0}
    for root, _, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.ITM'): continue
            if fn.upper().startswith(('00CI', '00CW')):
                skipped += 1; continue
            resref = fn[:-4].upper()
            try:
                path = os.path.join(root, fn)
                with open(path, 'rb') as f:
                    raw = f.read()
                r = parse_itm(raw)
                if r is None: continue
                h = hashlib.md5(raw).hexdigest()
                if resref in seen:
                    dups.append((resref, seen[resref][0], path, seen[resref][1] == h))
                seen[resref] = (path, h)
                name, how = clean_name(resref, items_json.get(resref, ""))
                if how == 'none' and r['name_strref'] == 0xFFFFFFFF and r['unid_strref'] == 0xFFFFFFFF:
                    how = 'noname'  # в самом ITM имени нет (оба strref = FFFFFFFF) [F]
                src[how] += 1
                cur.execute("INSERT OR REPLACE INTO items_stats VALUES (?,?,?,?,?,?,?,?,?,?)",
                            (resref, name, r['item_type'], r['weight'], r['price'], r['ac'],
                             r['damage'], r['effects'], r['enchantment'], how))
                count += 1
            except Exception as e:
                errors += 1; print("ERR", fn, e)
    conn.commit(); conn.close()
    print(f"Готово: {count} предметов; служебных 00CI/00CW пропущено: {skipped}; ошибок: {errors}")
    diff = [x for x in dups if not x[3]]
    print(f"Дубли ITM: {len(dups)} (идентичных: {len(dups) - len(diff)}, РАЗНЫХ: {len(diff)}). Побеждает последний найденный.")
    for code, a, b, _ in diff[:20]:
        print(f"  {code}: {a}  ->  {b}")
    print(f"Имена: из TLK {src['tlk']}, угадано по RESREF {src['guess']}, без имени в ITM {src['noname']}, strref есть, но текста нет {src['none']}")

if __name__ == "__main__":
    main()
