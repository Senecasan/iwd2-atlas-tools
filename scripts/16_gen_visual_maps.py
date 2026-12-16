import sqlite3
import os
import traceback
from PIL import Image, ImageDraw, ImageFont

DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
OUT_DIR = r"C:\Games\IWD2_Atlas_Tools\Atlas_Cards\Maps"
BG_DIR  = r"C:\Games\IWD2_Atlas_Raw\Maps_BG"

os.makedirs(OUT_DIR, exist_ok=True)

MAX_CANVAS = 5000

# Принудительные размеры для известных карт (чтобы не ломались пропорции)
MANUAL_SIZES = {
    'AR1000': (3200, 2304),
}

# Ручное смещение точек (dx, dy), если они не попадают на фон
MANUAL_OFFSETS = {
    'AR1000': (0, 0), # Если точки на AR1000 съехали, попробуйте (-10, -10) или (10, 10)
}

COLORS = {
    'actors':     "red",
    'items':      "blue",
    'containers': "yellow",
    'regions':    "lime",
}

try:
    FONT = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 16)
except IOError:
    FONT = ImageFont.load_default()

def get_percentile(values, p):
    if not values: return 0
    s = sorted(values)
    idx = int(len(s) * p)
    return s[min(idx, len(s)-1)]

def fetch_points(cursor, area):
    points = []

    def add_point(x, y, color):
        if 0 < x < MAX_CANVAS and 0 < y < MAX_CANVAS:
            points.append((x, y, color))

    cursor.execute("SELECT x, y FROM are_actors WHERE location = ?", (area,))
    for x, y in cursor.fetchall(): add_point(x, y, COLORS['actors'])

    cursor.execute("SELECT x, y FROM are_ground_items WHERE location = ?", (area,))
    for x, y in cursor.fetchall(): add_point(x, y, COLORS['items'])

    cursor.execute("SELECT x, y FROM are_containers WHERE location = ?", (area,))
    for x, y in cursor.fetchall(): add_point(x, y, COLORS['containers'])

    cursor.execute(
        "SELECT x, y FROM are_regions "
        "WHERE location = ? "
        "  AND region_name != 'USCUSTOM' "
        "  AND region_name NOT LIKE '%TRAP%'",
        (area,)
    )
    for x, y in cursor.fetchall(): add_point(x, y, COLORS['regions'])

    return points

def generate_maps():
    print("Подключение к БД...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT area_code FROM locations")
    locations = [row[0] for row in cursor.fetchall()]

    print(f"Найдено локаций: {len(locations)}. Генерация карт...")
    maps_created = 0

    for idx, area in enumerate(locations):
        print(f"[{idx+1}/{len(locations)}] {area}...", end=" ")

        points = fetch_points(cursor, area)
        if not points:
            print("пропуск")
            continue

        bg_path_png = os.path.join(BG_DIR, f"{area}.png")
        if not os.path.exists(bg_path_png):
            print("нет фона")
            continue

        try:
            img = Image.open(bg_path_png).convert("RGB")

            # Если карта есть в ручном списке, используем ее жесткий размер
            if area in MANUAL_SIZES:
                target_w, target_h = MANUAL_SIZES[area]
            else:
                xs = [p[0] for p in points]
                ys = [p[1] for p in points]
                max_x = get_percentile(xs, 0.95)
                max_y = get_percentile(ys, 0.95)
                target_w = max(img.width, max_x + 50)
                target_h = max(img.height, max_y + 50)

            if target_w != img.width or target_h != img.height:
                img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

            draw = ImageDraw.Draw(img)
            dot_radius = max(8, int(img.width / 150))

            offset_x, offset_y = MANUAL_OFFSETS.get(area, (0, 0))

            for x, y, color in points:
                draw_x = x + offset_x
                draw_y = y + offset_y
                r = dot_radius
                draw.ellipse(
                    [(draw_x - r, draw_y - r), (draw_x + r, draw_y + r)],
                    fill=color, outline="black", width=2
                )

            # --- ЛЕГЕНДА ---
            legend_items = [
                ("red", "NPC"),
                ("yellow", "Сундуки"),
                ("blue", "Предметы"),
                ("lime", "Переходы")
            ]
            
            max_text_w = max(draw.textlength(label, font=FONT) for _, label in legend_items)
            item_w = max_text_w + 35 
            
            if item_w * 4 > img.width:
                legend_height = 75
                grid_w = item_w * 2
                start_x = (img.width - grid_w) / 2
                
                new_img = Image.new("RGB", (img.width, img.height + legend_height), color=(20, 20, 20))
                new_img.paste(img, (0, 0))
                draw_new = ImageDraw.Draw(new_img)
                
                for i, (color, label) in enumerate(legend_items):
                    row = i // 2
                    col = i % 2
                    x = start_x + col * item_w
                    y = img.height + 15 + row * 30
                    
                    draw_new.ellipse([(x, y+4), (x+12, y+16)], fill=color, outline="white")
                    draw_new.text((x + 18, y), label, fill="white", font=FONT)
            else:
                legend_height = 45
                grid_w = item_w * 4
                start_x = (img.width - grid_w) / 2
                
                new_img = Image.new("RGB", (img.width, img.height + legend_height), color=(20, 20, 20))
                new_img.paste(img, (0, 0))
                draw_new = ImageDraw.Draw(new_img)
                
                y = img.height + 12
                for i, (color, label) in enumerate(legend_items):
                    x = start_x + i * item_w
                    draw_new.ellipse([(x, y+4), (x+12, y+16)], fill=color, outline="white")
                    draw_new.text((x + 18, y), label, fill="white", font=FONT)

            out_path = os.path.join(OUT_DIR, f"{area}.png")
            new_img.save(out_path)
            maps_created += 1
            print("OK")
            
        except Exception as e:
            print(f"ОШИБКА: {e}")

    conn.close()
    print(f"\nГотово! Создано карт: {maps_created}")

if __name__ == "__main__":
    try:
        generate_maps()
    except Exception:
        print("\n--- КРИТИЧЕСКАЯ ОШИБКА ---")
        traceback.print_exc()

    input("\nНажмите Enter, чтобы закрыть...")