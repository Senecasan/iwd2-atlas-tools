import sqlite3
import json
import os
import sys
import traceback
from pathlib import Path

TOOLS_DIR = Path(r"C:\Games\IWD2_Atlas_Tools")
DB_PATH = TOOLS_DIR / "atlas.db"
OUT_DIR = TOOLS_DIR / "Atlas_Cards"
REPORTS_DIR = TOOLS_DIR / "reports"

def main():
    print("Подключение к БД...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Пересоздание таблиц графа...")
    cursor.execute("DROP TABLE IF EXISTS graph_nodes")
    cursor.execute("DROP TABLE IF EXISTS graph_edges")
    cursor.execute("CREATE TABLE graph_nodes (id TEXT PRIMARY KEY, type TEXT, label TEXT, degree INTEGER DEFAULT 0, extra TEXT)")
    cursor.execute("CREATE TABLE graph_edges (source TEXT, target TEXT, type TEXT, PRIMARY KEY (source, target, type))")

    nodes = {}
    edges = set()
    def add_node(nid, ntype, label, extra=""):
        if nid not in nodes: nodes[nid] = (ntype, label, extra)
    def add_edge(src, tgt, etype):
        if src in nodes and tgt in nodes: edges.add((src, tgt, etype))

    # 1. Локации
    cursor.execute("SELECT area_code, area_type FROM locations")
    for loc, atype in cursor.fetchall(): 
        add_node(f"loc:{loc}", "location", loc, f"Тип: {atype or 'Неизвестно'}")

    # 2. NPC Экземпляры (Гоблины, Коты и т.д. в конкретных координатах)
    cursor.execute("SELECT location, cre_ref, x, y FROM are_actors")
    for loc, cre, x, y in cursor.fetchall():
        # Уникальный ID для каждого экземпляра
        inst_id = f"npc_inst:{loc}:{cre.upper()}:{x}:{y}"
        add_node(inst_id, "npc", f"{cre.upper()} [{x},{y}]", "Экземпляр")
        
        # Локация содержит Экземпляр
        add_edge(f"loc:{loc}", inst_id, "contains_npc")

    # 3. Шаблоны NPC (с HP и AC)
    cursor.execute("SELECT resref, hp, ac FROM creatures_stats")
    for cre, hp, ac in cursor.fetchall():
        tmpl_id = f"npc_tmpl:{cre.upper()}"
        add_node(tmpl_id, "npc_template", cre.upper(), f"HP: {hp or '?'}, AC: {ac or '?'}")

    # 4. Привязываем экземпляры к шаблонам
    cursor.execute("SELECT DISTINCT location, cre_ref, x, y FROM are_actors")
    for loc, cre, x, y in cursor.fetchall():
        inst_id = f"npc_inst:{loc}:{cre.upper()}:{x}:{y}"
        tmpl_id = f"npc_tmpl:{cre.upper()}"
        add_edge(inst_id, tmpl_id, "is_type")

    # 5. Предметы, Заклинания, Магазины
    cursor.execute("SELECT resref, price FROM items_stats")
    for item, price in cursor.fetchall(): add_node(f"item:{item.upper()}", "item", item.upper(), f"Цена: {price or '?'}")
    
    cursor.execute("SELECT resref FROM stores")
    for store, in cursor.fetchall(): add_node(f"store:{store.upper()}", "store", store.upper())

    # 6. Диалоги (привязываем к ШАБЛОНАМ)
    try:
        cursor.execute("SELECT dialogue_resref, state_text FROM dialogue_entries WHERE state_text LIKE 'Assigned to NPC: %'")
        for dlg, state in cursor.fetchall():
            cre = state.replace("Assigned to NPC: ", "").strip().upper()
            add_node(f"dlg:{dlg}", "dialog", dlg)
            add_edge(f"npc_tmpl:{cre}", f"dlg:{dlg}", "has_dialog")
    except Exception as e:
        print("Пропуск диалогов:", e)

    # 7. BCS Скрипты
    bcs_path = REPORTS_DIR / "bcs_full_report.json"
    if bcs_path.exists():
        with open(bcs_path, "r", encoding="utf-8") as f:
            bcs_data = json.load(f)
            for s_name in bcs_data.keys(): 
                add_node(f"bcs:{s_name.upper()}", "script", s_name.upper())

    # 8. Связи (переходы, магазины, скрипты)
    cursor.execute("SELECT DISTINCT location, target_area FROM are_regions WHERE target_area IS NOT NULL AND target_area != ''")
    for loc, tgt in cursor.fetchall(): add_edge(f"loc:{loc}", f"loc:{tgt.upper()}", "exits_to")
    
    cursor.execute("SELECT DISTINCT store_resref, item_resref FROM store_items")
    for store, item in cursor.fetchall(): add_edge(f"store:{store.upper()}", f"item:{item.upper()}", "sells_item")

    if bcs_path.exists():
        with open(bcs_path, "r", encoding="utf-8") as f:
            bcs_data = json.load(f)
            for s_name, data in bcs_data.items():
                src = f"bcs:{str(s_name).upper()}"
                for store in data.get("start_store", []) or data.get("StartStore", []):
                    if isinstance(store, str): add_edge(src, f"store:{store.upper()}", "start_store")
                for item in data.get("create_items", []) or data.get("CreateItem", []):
                    if isinstance(item, str): add_edge(src, f"item:{item.upper()}", "creates_item")
                for var in data.get("globals_set", []) or data.get("SetGlobal", []):
                    var_name = var.get("name", "") if isinstance(var, dict) else str(var).split("=")[0]
                    if var_name:
                        var_id = f"quest:{var_name.upper()}"
                        add_node(var_id, "quest", var_name.upper())
                        add_edge(src, var_id, "sets_global")

    # Запись в БД
    cursor.executemany("INSERT INTO graph_nodes (id, type, label, extra) VALUES (?, ?, ?, ?)", [(k, v[0], v[1], v[2]) for k, v in nodes.items()])
    cursor.executemany("INSERT OR IGNORE INTO graph_edges (source, target, type) VALUES (?, ?, ?)", list(edges))
    
    cursor.execute("UPDATE graph_nodes SET degree = (SELECT COUNT(*) FROM graph_edges WHERE source = graph_nodes.id OR target = graph_nodes.id)")
    conn.commit()

    print(f"✅ База обновлена: {len(nodes)} узлов, {len(edges)} связей.")
    
    with open(OUT_DIR / "Graph.md", "w", encoding="utf-8") as f:
        f.write(f"# Граф знаний\n\nУзлов: {len(nodes)}\nСвязей: {len(edges)}\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        traceback.print_exc()
    input("Нажмите Enter, чтобы закрыть...")