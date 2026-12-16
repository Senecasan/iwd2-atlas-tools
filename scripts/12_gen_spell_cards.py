import sqlite3
import os
import re

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
OUT_DIR = r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Spells"
os.makedirs(OUT_DIR, exist_ok=True)

SCHOOLS = {
    0: 'Нет', 1: 'Ограждение', 2: 'Вызов', 3: 'Прорицание',
    4: 'Очарование', 5: 'Иллюзия', 6: 'Воплощение',
    7: 'Некромантия', 8: 'Изменение', 9: 'Универсальное'
}
TYPES = {0: 'Жреческое', 1: 'Волшебное', 2: 'Врожденное'}

# Минимальный словарь стандартных опкодов
OPCODE_NAMES = {
    0: "Бонус к AC", 1: "Бонус к атаке", 2: "Бонус к урону",
    12: "Доп. урон", 15: "Бонус к Ловкости", 16: "Бонус к Интеллекту",
    17: "Бонус к Силе", 18: "Бонус к Телосложению", 19: "Бонус к Харизме",
    20: "Бонус к Мудрости", 39: "Лечение", 44: "Сопротивление магии",
    45: "Установка характеристики", 101: "Защита от заклинаний",
    206: "Защита от магии"
}

def clean_text(text):
    if not text: return ""
    return re.sub(r'[|\r\n\t]', ' ', text).strip()

def decode_exdamage(p1):
    """Распаковка p1 для EXDAMAGE по формуле IWD2EE: base + (size << 8) + (count << 16)"""
    base = p1 & 0xFF
    size = (p1 >> 8) & 0xFF
    count = (p1 >> 16) & 0xFF
    
    if count > 0 and size > 0:
        dmg = f"{count}d{size}"
        if base > 0: 
            dmg += f"+{base}"
        return dmg
    elif p1 == 0:
        return "0"
    else:
        return f"Сырое значение ({p1})"

def format_effect(block):
    opcode = block['opcode']
    res = block['resource']
    p1 = block['parameter1']
    p2 = block['parameter2']
    
    if opcode == 500:
        if res == 'EXDAMAGE':
            return f"**Урон (IWD2EE):** `{decode_exdamage(p1)}`"
        elif res == 'MEONCAST':
            return "**Триггер:** При произнесении (MEONCAST)"
        elif res == 'MESPLPRT':
            return "**Маркер:** Сообщение/Портрет (MESPLPRT)"
        elif res == 'MESAFESP':
            return "**Маркер:** Безопасное место (MESAFESP)"
        elif res == 'EXMETALV':
            return "**Метамагия:** Изменение уровня (EXMETALV)"
        else:
            return f"**IWD2EE Opcode 500:** `{res}` (P1: {p1})"
    else:
        op_name = OPCODE_NAMES.get(opcode, f"Неизвестный эффект (Opcode {opcode})")
        # Для некоторых опкодов удобно показывать p1 как значение
        if opcode in [1, 2, 15, 16, 17, 18, 19, 20, 0]:
            return f"{op_name}: {p1:+d}"
        elif opcode == 12:
            return f"{op_name}: {p1}"
        elif opcode == 39:
            return f"{op_name}: {p1} HP"
        elif opcode in [44, 101, 206]:
            return f"{op_name}: {p1}%"
        else:
            return f"{op_name} (P1: {p1}, P2: {p2})"

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM spells_stats")
    spells = cursor.fetchall()

    print(f"Генерация карточек для {len(spells)} заклинаний...")
    count = 0

    for s in spells:
        resref = s['resref']
        name = clean_text(s['name']) if s['name'] else f"{resref} (Без имени)"
        level = s['spell_level']
        school_str = SCHOOLS.get(s['school'], f"Школа {s['school']}")
        type_str = TYPES.get(s['spell_type'], f"Тип {s['spell_type']}")
        
        # Читаем эффекты из новых таблиц
        cursor.execute("""
            SELECT l.group_type, l.header_index, b.*
            FROM spl_effect_links l
            JOIN spl_feature_blocks b ON b.resref = l.resref AND b.block_index = l.block_index
            WHERE l.resref = ?
            ORDER BY l.group_type, l.header_index, l.sequence_index
        """, (resref,))
        effects = cursor.fetchall()

        md = [
            f"# 🪄 Заклинание: {name}",
            f"**ResRef:** `{resref}`\n",
            "## 📊 Характеристики",
            f"- **Уровень:** {level}",
            f"- **Школа:** {school_str}",
            f"- **Тип:** {type_str}"
        ]

        if effects:
            md.append("\n## ✨ Эффекты заклинания")
            
            # 1. Casting Effects (Произнесение)
            casting = [e for e in effects if e['group_type'] == 'casting']
            if casting:
                md.append("### 🗣️ При произнесении (Casting):")
                for e in casting:
                    md.append(f"- {format_effect(e)}")
            
            # 2. Header Effects (Срабатывание / Вариации)
            headers = [e for e in effects if e['group_type'] == 'extended_header']
            if headers:
                # Группируем по header_index
                grouped = {}
                for e in headers:
                    grouped.setdefault(e['header_index'], []).append(e)
                
                md.append("\n### 🎯 Эффекты срабатывания:")
                
                for h_idx, h_effects in grouped.items():
                    # Проверяем, есть ли EXDAMAGE в этой группе, чтобы дать осмысленное название
                    has_dmg = any(e['resource'] == 'EXDAMAGE' for e in h_effects)
                    title = f"**Вариант {h_idx + 1}** (Header `{h_idx}`)"
                    
                    if has_dmg:
                        # Ищем урон для заголовка
                        for e in h_effects:
                            if e['resource'] == 'EXDAMAGE':
                                dmg_str = decode_exdamage(e['parameter1'])
                                title += f" — Урон: `{dmg_str}`"
                                break
                    
                    md.append(title + ":")
                    
                    for e in h_effects:
                        # Пропускаем EXDAMAGE в списке, так как он уже в заголовке
                        if e['resource'] == 'EXDAMAGE' and has_dmg:
                            continue
                        md.append(f"  - {format_effect(e)}")
        else:
            md.append("\n## ✨ Эффекты заклинания")
            md.append("*Структура эффектов не найдена (возможно, служебное или пустое заклинание).*")

        md.append("")

        out_path = os.path.join(OUT_DIR, f"{resref}.md")
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(md))
        count += 1

    conn.close()
    print(f"Готово! Карточек: {count}")

if __name__ == "__main__":
    main()
    input("\nНажмите Enter...")