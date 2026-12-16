#!/usr/bin/env python3
import json
import sqlite3
import threading
import webbrowser
import traceback
import sys
from collections import defaultdict
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(r"C:\Games\IWD2_Atlas_Tools\atlas.db")
REPORTS_DIR = Path(r"C:\Games\IWD2_Atlas_Tools\reports")

HOST = "127.0.0.1"
PORT = 8765
MAX_SEARCH = 100
MAX_NEIGHBORS = 180
MAX_EDGES = 400

DIALOG_REPORT, DIALOG_DEEP, CRE_DIALOGS = {}, {}, {}

def _decode_text(b: bytes) -> str:
    try: 
        return b.decode("utf-8")
    except UnicodeDecodeError:
        try: 
            return b.decode("cp1251")
        except UnicodeDecodeError: 
            return b.decode("utf-8", errors="replace")

def load_optional_reports():
    global DIALOG_REPORT, DIALOG_DEEP, CRE_DIALOGS
    def load_json(name):
        path = REPORTS_DIR / name
        if not path.is_file(): 
            return {}
        try:
            with path.open("r", encoding="utf-8-sig") as f: 
                return json.load(f)
        except Exception: 
            return {}
    DIALOG_REPORT = load_json("dlg_report.json")
    DIALOG_DEEP   = load_json("dlg_deep_report.json")
    CRE_DIALOGS   = load_json("cre_names_dialogs_report.json")
    print(f"[info] reports: dlg={len(DIALOG_REPORT)} deep={len(DIALOG_DEEP)} cre={len(CRE_DIALOGS)}")

def db_connect():
    uri = f"file:{DB_PATH.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True, timeout=8.0, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.text_factory = _decode_text
    return con

def table_exists(con, name):
    try: 
        return con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1", (name,)).fetchone() is not None
    except Exception: 
        return False

def jdump(obj): 
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), default=str)

def node(node_id, kind, label, subtitle="", properties=None):
    return {"id": str(node_id), "type": kind, "label": str(label) if label is not None else str(node_id), "subtitle": str(subtitle) if subtitle is not None else "", "properties": properties or {}}

def edge(source, target, relation, label=""):
    return {"id": f"{source}|{target}|{relation}|{label}", "from": source, "to": target, "relation": relation, "label": label}

def safe_val(v):
    if v is None or isinstance(v, (int, float, str, bool)): 
        return v
    try: 
        return str(v)
    except Exception: 
        return "<?>"

def location_node(con, area):
    area = "" if area is None else str(area)
    try:
        r = con.execute("SELECT area_code, area_type, can_rest, area_script FROM locations WHERE area_code=?", (area,)).fetchone()
        if not r: 
            return node(f"loc:{area}", "location", area, "Локация", {"area_code": area})
        return node(f"loc:{r['area_code']}", "location", r["area_code"], "Локация", {"area_code": safe_val(r["area_code"]), "area_type": safe_val(r["area_type"]), "can_rest": safe_val(r["can_rest"]), "area_script": safe_val(r["area_script"])})
    except Exception as e: 
        return node(f"loc:{area}", "location", area, "Локация", {"error": str(e)})

def creature_node(con, resref):
    resref = "" if resref is None else str(resref)
    r = None
    try: 
        r = con.execute("SELECT resref, hp, ac, xp FROM creatures_stats WHERE resref=?", (resref,)).fetchone()
    except Exception: 
        pass
    meta = CRE_DIALOGS.get(resref, {}) if isinstance(CRE_DIALOGS, dict) else {}
    if not isinstance(meta, dict): 
        meta = {}
    name = meta.get("name", "") or ""
    dlg  = meta.get("dialog", "") or ""
    label = name or resref
    props = {"resref": resref, "name": name, "dialog_resref": dlg}
    if r is not None:
        try: 
            props.update(hp=safe_val(r["hp"]), ac=safe_val(r["ac"]), xp=safe_val(r["xp"]))
        except Exception: 
            pass
    return node(f"cre:{resref}", "creature", label, f"ШАБЛОН · {resref}", props)

def item_node(con, resref):
    resref = "" if resref is None else str(resref)
    try:
        r = con.execute("SELECT resref, name, item_type, weight, price, ac, damage, effects, enchantment FROM items_stats WHERE resref=?", (resref,)).fetchone()
        if r: 
            return node(f"item:{resref}", "item", r["name"] or r["resref"], resref, {k: safe_val(r[k]) for k in r.keys()})
    except Exception: 
        pass
    return node(f"item:{resref}", "item", resref, "Предмет", {"resref": resref})

def store_node(con, resref):
    resref = "" if resref is None else str(resref)
    try:
        r = con.execute("SELECT resref, name_strref, store_type, buy_markup, sell_markup FROM stores WHERE resref=?", (resref,)).fetchone()
        if r: 
            return node(f"store:{resref}", "store", resref, "Магазин", {k: safe_val(r[k]) for k in r.keys()})
    except Exception: 
        pass
    return node(f"store:{resref}", "store", resref, "Магазин", {"resref": resref})

def graph_locations(con):
    try:
        if not table_exists(con, "locations"): 
            return {"nodes": [], "edges": [], "error": "table 'locations' not found"}
        rows = con.execute("SELECT area_code FROM locations ORDER BY area_code").fetchall()
        nodes = [location_node(con, r["area_code"]) for r in rows]
        valid = {r["area_code"] for r in rows}
    except Exception as e: 
        return {"nodes": [], "edges": [], "error": f"locations: {e}"}

    edges = []
    try:
        if table_exists(con, "are_regions"):
            pairs = defaultdict(list)
            for r in con.execute("SELECT location, region_name, target_area FROM are_regions WHERE target_area IS NOT NULL AND target_area != ''"):
                if r["location"] in valid and r["target_area"] in valid and r["location"] != r["target_area"]:
                    pairs[(r["location"], r["target_area"])].append(r["region_name"] or "region")
            for (s, t), names in pairs.items():
                edges.append(edge(f"loc:{s}", f"loc:{t}", "transition", f"переходов: {len(names)}"))
    except Exception: 
        pass
    return {"nodes": nodes, "edges": edges, "mode": "locations"}

def graph_ego(con, node_id):
    nodes, edges, warnings = {}, [], []

    def put(n):
        if isinstance(n, dict) and "id" in n and n["id"] not in nodes and len(nodes) < MAX_NEIGHBORS: 
            nodes[n["id"]] = n
        return n["id"] if isinstance(n, dict) and "id" in n else None

    def link(a, b, rel, label=""):
        if a and b and a in nodes and b in nodes and len(edges) < MAX_EDGES: 
            edges.append(edge(a, b, rel, label))

    if not isinstance(node_id, str) or ":" not in node_id: 
        return {"nodes": [], "edges": [], "error": "Неверный ID узла"}
    
    kind, key = node_id.split(":", 1)
    center = None

    if kind == "loc":
        try: 
            center = put(location_node(con, key))
        except Exception as e: 
            return {"nodes": [], "edges": [], "error": f"loc center: {e}"}

        try:
            if table_exists(con, "are_regions"):
                for r in con.execute("SELECT target_area, region_name FROM are_regions WHERE location=? AND target_area IS NOT NULL AND target_area!='' LIMIT 100", (key,)):
                    link(center, put(location_node(con, r["target_area"])), "transition", r["region_name"] or "")
        except Exception as e: 
            warnings.append(f"transitions: {e}")

        try:
            if table_exists(con, "are_actors"):
                for r in con.execute("SELECT cre_ref, x, y FROM are_actors WHERE location=? LIMIT 100", (key,)):
                    cre, x, y = r["cre_ref"], r["x"], r["y"]
                    inst_id = f"inst:{key}:{cre}:{x}:{y}"
                    put(node(inst_id, "instance", f"{cre} [{x},{y}]", "Экземпляр NPC", {"resref": safe_val(cre), "x": safe_val(x), "y": safe_val(y)}))
                    link(center, inst_id, "contains_npc", "NPC")
                    try:
                        t = creature_node(con, cre)
                        put(t)
                        link(inst_id, t["id"], "is_type", "шаблон")
                        
                        # Подтягиваем диалоги для NPC
                        meta = CRE_DIALOGS.get(cre, {})
                        dlg = meta.get("dialog")
                        if dlg:
                            did = put(node(f"dlg:{dlg}", "dialogue", dlg, "Диалог"))
                            link(inst_id, did, "has_dialogue", "диалог")
                    except Exception: 
                        pass
        except Exception as e: 
            warnings.append(f"actors: {e}")

        try:
            if table_exists(con, "are_ground_items"):
                for r in con.execute("SELECT item_resref, x, y FROM are_ground_items WHERE location=? LIMIT 50", (key,)):
                    it, x, y = r["item_resref"], r["x"], r["y"]
                    inst_id = f"item_inst:{key}:{it}:{x}:{y}"
                    put(node(inst_id, "item", f"{it} [{x},{y}]", "На земле", {"resref": safe_val(it), "x": safe_val(x), "y": safe_val(y)}))
                    link(center, inst_id, "ground_item", "на земле")
                    try:
                        t = item_node(con, it)
                        put(t)
                        link(inst_id, t["id"], "is_type", "шаблон")
                    except Exception: 
                        pass
        except Exception as e: 
            warnings.append(f"ground_items: {e}")

        try:
            if table_exists(con, "are_doors"):
                for r in con.execute("SELECT door_name, x, y, entity_type, is_locked, lock_difficulty, has_trap FROM are_doors WHERE location=? LIMIT 50", (key,)):
                    d_name = r["door_name"] or "Door"
                    x, y = r["x"], r["y"]
                    did = f"door:{key}:{d_name}:{x}:{y}"
                    put(node(did, "door", d_name, "Дверь", {"door_name": safe_val(d_name), "x": safe_val(x), "y": safe_val(y), "entity_type": safe_val(r["entity_type"]), "is_locked": safe_val(r["is_locked"]), "lock_difficulty": safe_val(r["lock_difficulty"]), "has_trap": safe_val(r["has_trap"])}))
                    link(center, did, "has_door", "дверь")
        except Exception as e: 
            warnings.append(f"doors: {e}")

        try:
            if table_exists(con, "are_containers"):
                for r in con.execute("SELECT container_name, x, y FROM are_containers WHERE location=? LIMIT 50", (key,)):
                    c_name = r["container_name"] or "Container"
                    x, y = r["x"], r["y"]
                    cid = f"container:{key}:{c_name}:{x}:{y}"
                    put(node(cid, "container", c_name, "Контейнер", {"container_name": safe_val(c_name), "x": safe_val(x), "y": safe_val(y)}))
                    link(center, cid, "has_container", "контейнер")
        except Exception as e: 
            warnings.append(f"containers: {e}")

    elif kind == "container":
        try:
            parts = key.split(":")
            if len(parts) >= 4:
                loc, c_name, x, y = parts[0], parts[1], parts[2], parts[3]
                put(node(node_id, "container", c_name, "Контейнер", {"container_name": safe_val(c_name), "x": safe_val(x), "y": safe_val(y)}))
                center = node_id
                link(put(location_node(con, loc)), node_id, "has_container", "находится в")
                
                # Подтягиваем предметы из контейнера
                if table_exists(con, "are_container_items"):
                    row = con.execute("SELECT container_idx FROM are_containers WHERE location=? AND container_name=? AND x=? AND y=?", (loc, c_name, x, y)).fetchone()
                    cidx = row[0] if row else None
                    if cidx is not None:
                        q_items = con.execute("SELECT item_resref FROM are_container_items WHERE location=? AND container_idx=? LIMIT 50", (loc, cidx))
                    else:
                        q_items = con.execute("SELECT item_resref FROM are_container_items WHERE location=? AND container_name=? LIMIT 50", (loc, c_name))
                    for r in q_items:
                        it = item_node(con, r["item_resref"])
                        put(it)
                        link(node_id, it["id"], "contains_item", "внутри")
        except Exception as e: 
            warnings.append(f"container: {e}")

    elif kind == "door":
        try:
            parts = key.split(":")
            if len(parts) >= 4:
                loc, d_name, x, y = parts[0], parts[1], parts[2], parts[3]
                put(node(node_id, "door", d_name, "Дверь", {"door_name": safe_val(d_name), "x": safe_val(x), "y": safe_val(y)}))
                center = node_id
                link(put(location_node(con, loc)), node_id, "has_door", "находится в")
        except Exception as e: 
            warnings.append(f"door: {e}")

    elif kind == "dlg":
        # ИСПРАВЛЕНО: Обработка клика по диалогу
        try:
            dlg_node = node(f"dlg:{key}", "dialogue", key, "Диалог")
            put(dlg_node)
            center = dlg_node["id"]
            
            # Ищем NPC, которые используют этот диалог
            for cre, meta in CRE_DIALOGS.items():
                if isinstance(meta, dict) and meta.get("dialog") == key:
                    t = creature_node(con, cre)
                    put(t)
                    link(center, t["id"], "has_dialogue", "диалог")
                    
                    if table_exists(con, "are_actors"):
                        for r in con.execute("SELECT DISTINCT location FROM are_actors WHERE cre_ref=? LIMIT 10", (cre,)):
                            link(center, put(location_node(con, r[0])), "appears_in", "локация")
        except Exception as e: 
            warnings.append(f"dlg: {e}")

    elif kind == "cre":
        try:
            center = put(creature_node(con, key))
            if table_exists(con, "are_actors"):
                for r in con.execute("SELECT DISTINCT location FROM are_actors WHERE cre_ref=? LIMIT 50", (key,)):
                    link(put(location_node(con, r[0])), center, "contains_npc", "встречается")
            meta = CRE_DIALOGS.get(key, {}) if isinstance(CRE_DIALOGS, dict) else {}
            dlg  = meta.get("dialog") if isinstance(meta, dict) else None
            if dlg: 
                link(center, put(node(f"dlg:{dlg}", "dialogue", dlg, "Диалог")), "has_dialogue", "диалог")
        except Exception as e: 
            warnings.append(f"cre: {e}")

    elif kind == "item":
        try:
            center = put(item_node(con, key))
            if table_exists(con, "are_ground_items"):
                for r in con.execute("SELECT DISTINCT location FROM are_ground_items WHERE item_resref=? LIMIT 50", (key,)):
                    link(put(location_node(con, r[0])), center, "ground_item", "на земле")
            if table_exists(con, "store_items"):
                for r in con.execute("SELECT DISTINCT store_resref FROM store_items WHERE item_resref=? LIMIT 50", (key,)):
                    link(put(store_node(con, r["store_resref"])), center, "store_item", "продается")
            if table_exists(con, "are_container_items"):
                for r in con.execute("SELECT DISTINCT i.location, i.container_name, c.x, c.y FROM are_container_items i LEFT JOIN are_containers c ON c.location=i.location AND c.container_idx=i.container_idx WHERE i.item_resref=? LIMIT 50", (key,)):
                    cid = f"container:{r['location']}:{r['container_name']}:{r['x'] if r['x'] is not None else 0}:{r['y'] if r['y'] is not None else 0}"
                    link(put(node(cid, "container", r['container_name'], "Контейнер")), center, "contains_item", "внутри")
        except Exception as e: 
            warnings.append(f"item: {e}")

    elif kind == "store":
        try:
            center = put(store_node(con, key))
            if table_exists(con, "store_items"):
                for r in con.execute("SELECT DISTINCT item_resref FROM store_items WHERE store_resref=? LIMIT 100", (key,)):
                    link(center, put(item_node(con, r["item_resref"])), "store_item", "товар")
        except Exception as e: 
            warnings.append(f"store: {e}")

    elif kind == "inst":
        try:
            parts = key.split(":")
            if len(parts) >= 4:
                loc, cre, x, y = parts[:4]
                put(node(node_id, "instance", f"{cre} [{x},{y}]", "Экземпляр"))
                center = node_id
                link(put(location_node(con, loc)), node_id, "contains_npc", "находится в")
                t = creature_node(con, cre)
                put(t)
                link(node_id, t["id"], "is_type", "шаблон")
        except Exception as e: 
            warnings.append(f"inst: {e}")
    else:
        return {"nodes": [], "edges": [], "error": f"Неизвестный тип узла: {kind}"}

    if center and center not in nodes:
        nodes[center] = node(node_id, kind, key)

    out = {"nodes": list(nodes.values()), "edges": edges, "center": center, "mode": "ego"}
    if warnings: 
        out["warnings"] = warnings
    return out

def search_nodes(con, term, kind="all", limit=MAX_SEARCH):
    term = (term or "").strip()
    if len(term) < 2: 
        return []
    pattern = "%" + term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    results = []

    if kind in ("all", "location") and table_exists(con, "locations"):
        try:
            for r in con.execute("SELECT area_code FROM locations WHERE area_code LIKE ? ESCAPE '\\' ORDER BY area_code LIMIT ?", (pattern, limit)):
                results.append(location_node(con, r[0]))
        except Exception: 
            pass

    if kind in ("all", "creature") and table_exists(con, "creatures_stats"):
        try:
            refs = {r[0] for r in con.execute("SELECT resref FROM creatures_stats WHERE resref LIKE ? ESCAPE '\\' LIMIT ?", (pattern, limit))}
            for ref in sorted(refs): 
                results.append(creature_node(con, ref))
        except Exception: 
            pass

    if kind in ("all", "item") and table_exists(con, "items_stats"):
        try:
            refs = {r[0] for r in con.execute("SELECT resref FROM items_stats WHERE resref LIKE ? ESCAPE '\\' OR name LIKE ? ESCAPE '\\' LIMIT ?", (pattern, pattern, limit))}
            for ref in sorted(refs): 
                results.append(item_node(con, ref))
        except Exception: 
            pass

    return results[:limit]

def stats(con):
    counts = {}
    for table, key in [
        ("locations", "locations"), ("are_actors", "actor_placements"), ("creatures_stats", "creature_stats"),
        ("items_stats", "items"), ("spells_stats", "spells"), ("stores", "stores"),
        ("are_regions", "regions"), ("are_containers", "containers"), ("are_doors", "doors"),
        ("are_ground_items", "ground_items"), ("store_items", "store_entries")
    ]:
        try: 
            counts[key] = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] if table_exists(con, table) else 0
        except Exception: 
            counts[key] = 0
    counts["dialogues"] = len(CRE_DIALOGS) if hasattr(CRE_DIALOGS, "__len__") else 0
    return counts

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs): 
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)
        
    def log_message(self, fmt, *args): 
        print(f"[http] {fmt % args}", file=sys.stderr)

    def send_json(self, data, status=200):
        try:
            body = jdump(data).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            self.wfile.flush()
        except Exception:
            try:
                self.close_connection = True
            except Exception:
                pass

    def do_GET(self):
        try:
            parsed = urlparse(self.path)
            query  = parse_qs(parsed.query, keep_blank_values=True)
        except Exception as e: 
            return self.send_json({"error": f"bad request: {e}"}, 400)

        if not parsed.path.startswith("/api/"):
            if parsed.path == "/": 
                self.path = "/index.html"
            try: 
                return super().do_GET()
            except Exception: 
                return

        con = None
        try:
            con = db_connect()
            if parsed.path == "/api/stats": 
                return self.send_json({"counts": stats(con), "db": DB_PATH.name})
            if parsed.path == "/api/locations": 
                return self.send_json(graph_locations(con))
            if parsed.path == "/api/search": 
                return self.send_json({"nodes": search_nodes(con, query.get("q", [""])[0], query.get("type", ["all"])[0]), "edges": [], "mode": "search"})
            if parsed.path == "/api/ego":
                nid = query.get("id", [""])[0]
                if not nid: 
                    return self.send_json({"error": "Не указан id узла"}, 400)
                return self.send_json(graph_ego(con, nid))
            return self.send_json({"error": "Not found"}, 404)
        except BaseException as exc:
            traceback.print_exc()
            try:
                self.send_json({"error": f"{type(exc).__name__}: {exc}"}, 500)
            except Exception:
                try:
                    self.close_connection = True
                except Exception:
                    pass
        finally:
            if con is not None:
                try:
                    con.close()
                except Exception:
                    pass

def main():
    if not DB_PATH.is_file(): 
        print(f"ERROR: DB not found: {DB_PATH}")
        return
    load_optional_reports()
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as e: 
        print(f"ERROR: cannot bind {HOST}:{PORT}: {e}")
        return
    print(f"Сервер запущен: http://{HOST}:{PORT}/")
    threading.Timer(0.8, lambda: webbrowser.open(f"http://{HOST}:{PORT}/")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt: 
        print("\nСервер остановлен.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()