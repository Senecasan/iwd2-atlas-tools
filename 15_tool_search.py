import sqlite3
import os
import json
import re

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
REPORTS_DIR = r"C:\Games\IWD2_Atlas_Tools\reports"

def load_json(filename):
    path = os.path.join(REPORTS_DIR, filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

item_names = load_json('item_names_report.json')
cre_names = load_json('cre_names_dialogs_report.json')
dlg_data = load_json('dlg_report.json')
dlg_deep_data = load_json('dlg_deep_report.json')

RU_TO_EN = {
    'броган': 'brogan', 'рейг': 'reig', 'хедрон': 'hedron', 'фирта': 'firtha',
    'джон': 'jon', 'джорун': 'jorun', 'крэнда': 'cranda', 'томас': 'thomas',
    'скрид': 'screed', 'элдгул': 'eldgul', 'орк': 'orc', 'гоблин': 'goblin',
    'волк': 'wolf', 'солдат': 'soldier', 'мужчина': 'male', 'женщина': 'female'
}

def ru_to_en(query):
    q_lower = query.lower()
    return RU_TO_EN.get(q_lower, q_lower)

def search(query, conn):
    query = query.strip()
    if not query:
        return

    q_lower = query.lower()
    q_en = ru_to_en(query)
    cursor = conn.cursor()
    found = False

    print(f"\n🔎 Результаты поиска по запросу: '{query}'\n" + "="*60)

    # 1. Локации
    if re.match(r'^AR\d+$', query.upper()):
        cursor.execute("SELECT area_code FROM locations WHERE area_code = ?", (query.upper(),))
        row = cursor.fetchone()
        if row:
            print("🗺️ **Найдена локация:**")
            print(f"  - [**{row['area_code']}**](../Locations/{row['area_code']}.md)\n")
            found = True

    # 2. Предметы
    cursor.execute("SELECT resref, name, damage, ac, enchantment, effects FROM items_stats WHERE name LIKE ? OR resref LIKE ?", (f"%{query}%", f"%{query}%"))
    items = cursor.fetchall()
    if items:
        print("🗡️ **Найдено в предметах:**")
        for it in items[:15]: 
            stats = []
            if it['enchantment'] > 0: stats.append(f"+{it['enchantment']}")
            if it['damage']: stats.append(f"Урон: {it['damage']}")
            if it['ac'] != 0: stats.append(f"AC: {it['ac']:+d}")
            if it['effects']: stats.append(f"Эффекты: {it['effects']}")
            stats_str = f" ({', '.join(stats)})" if stats else ""
            print(f"  - [{it['name']}](../Items/{it['resref']}.md) `{it['resref']}`{stats_str}")
        if len(items) > 15: print(f"  ... и еще {len(items) - 15} предметов.")
        print()
        found = True

    # 3. Магазины
    cursor.execute("SELECT resref FROM stores WHERE resref LIKE ?", (f"%{query}%",))
    stores = cursor.fetchall()
    if stores:
        print("🏪 **Найдено в магазинах:**")
        for s in stores:
            print(f"  - [**{s['resref']}**](../Stores/{s['resref']}.md)")
        print()
        found = True

    # 4. NPC
    cursor.execute("SELECT DISTINCT location, cre_ref FROM are_actors")
    actors = cursor.fetchall()
    npc_results = []
    for act in actors:
        cre = act['cre_ref'].upper()
        name = cre_names.get(cre, {}).get('name') or cre
        
        if q_lower in cre.lower() or q_lower in name.lower() or q_en in cre.lower() or q_en in name.lower():
            npc_results.append(f"  - В локации [**{act['location']}**](../Locations/{act['location']}.md) стоит `{name}` (`{cre}`)")
            
    if npc_results:
        print("👾 **Найдено в NPC:**")
        for r in sorted(list(set(npc_results)))[:15]:
            print(r)
        if len(npc_results) > 15: print("  ... и еще несколько.")
        print()
        found = True

    # 5. Квесты (старый парсер)
    quest_results = []
    for npc, data in dlg_data.items():
        for cmd in data.get('script_logic', []):
            if q_lower in cmd.lower():
                name = cre_names.get(npc, {}).get('name') or npc
                quest_results.append(f"  - У `{name}` (`{npc}`) в диалоге есть: `{cmd}`")
                
    if quest_results:
        print("📜 **Найдено в квестах/диалогах:**")
        for r in sorted(list(set(quest_results)))[:15]:
            print(r)
        if len(quest_results) > 15: print("  ... и еще несколько.")
        print()
        found = True

    # 6. Тексты диалогов
    dlg_text_results = []
    word_pattern = re.compile(r'\b' + re.escape(q_lower) + r'\b', re.IGNORECASE)
    
    for npc, data in dlg_data.items():
        for text in data.get('first_dialogs', []):
            if word_pattern.search(text):
                name = cre_names.get(npc, {}).get('name') or npc
                dlg_text_results.append(f"  - У `{name}`: *«{text[:60]}...»*")
                
    if dlg_text_results:
        print("💬 **Найдено в текстах диалогов:**")
        for r in sorted(list(set(dlg_text_results)))[:10]:
            print(r)
        print()
        found = True

    # 7. Глубокие диалоги (условия/действия)
    deep_results = []
    for dlg_resref, states in dlg_deep_data.items():
        for state in states:
            for reply in state.get('replies', []):
                cond = reply.get('condition', '')
                act = reply.get('action', '')
                text = reply.get('player_text', '')
                
                if q_lower in cond.lower() or q_lower in act.lower() or q_lower in text.lower():
                    name = cre_names.get(dlg_resref, {}).get('name') or dlg_resref
                    deep_results.append(f"  - В диалоге `{name}` (`{dlg_resref}`) найдено условие/действие.")
                    break
                    
    if deep_results:
        print("📜 **Найдено в условиях/действиях диалогов:**")
        for r in sorted(list(set(deep_results)))[:10]:
            print(r)
        print()
        found = True

    if not found:
        print("Ничего не найдено. Попробуйте имя NPC (Броган), код предмета (WS01), магазин (20ARTE) или переменную квеста (Brogan_Quest).")

def main():
    print("=== Глобальный Поиск по Атласу IWD2 ===")
    print("Введите имя (Броган), предмет (Меч, WS01), магазин (20ARTE) или квест (Brogan_Quest).")
    print("Введите 'exit' для выхода.")
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    while True:
        q = input("\nВведите запрос: ")
        if q.lower() == 'exit':
            break
        search(q, conn)
        
    conn.close()

if __name__ == "__main__":
    main()