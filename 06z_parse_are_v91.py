#!/usr/bin/env python3
"""
06z_parse_are_v91.py — единый парсер ARE V9.1 (IWD2) вместо 06, 06a, 06b, 07.

Пишет JSON в тех же форматах, что и старые скрипты, поэтому 08_import_json_to_db.py
менять не нужно:
  are_properties.json, are_doors_report.json, are_ground_items_report.json,
  are_containers_report.json, regions_report.json
Новый файл: are_entrances_report.json (08 его пока не импортирует).

Смещения ARE V9.1 = смещения V1.0 для секций после 0x54, сдвинутые на +0x10
(проверено hex-дампом AR1004/AR2000). Структуры записей — по IESDP (ARE V1.0).
Запуск:  py 06z_parse_are_v91.py [RAW_DIR] [REPORTS_DIR]
Если слой override лежит отдельно, передайте его в RAW_DIR вторым путём через ';'
(override перекрывает BIF).
"""
import os, sys, re, json, struct, hashlib

RAW_DIR = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw"
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\reports"

# --- заголовок V9.1 ---
H_AREA_TYPE = 0x48   # word
H_REGIONS_CNT, H_REGIONS_OFF = 0x6A, 0x6C   # word, dword
H_ACTORS_OFF, H_ACTORS_CNT = 0x64, 0x68
H_ENTR_OFF, H_ENTR_CNT = 0x78, 0x7C          # dword, dword
H_CONT_OFF, H_CONT_CNT = 0x80, 0x84          # dword, word
H_ITEMS_CNT, H_ITEMS_OFF = 0x86, 0x88        # word, dword
H_DOOR_CNT, H_DOOR_OFF = 0xB4, 0xB8          # dword, dword
H_SCRIPT = 0xA4                              # resref[8]
H_VERT_OFF = 0x8C                            # dword (V1.0: 0x7C)

SZ_REGION, SZ_ENTR, SZ_CONT, SZ_ITEM, SZ_DOOR = 0xC4, 0x68, 0xC0, 0x14, 0xC8
CONT_PILE = 4  # IESDP: тип контейнера 4 = Pile (предметы на земле)

def cstr(b):
    return b.split(b"\0")[0].decode("latin1").strip()

def u16(d, o): return struct.unpack_from("<H", d, o)[0]
def u32(d, o): return struct.unpack_from("<I", d, o)[0]


def door_center(d, b):
    """Центр двери по вершинам полигона (закрытое состояние, затем открытое).
    Поля bbox в записи двери часто = 0xFFFF, поэтому берём вершины."""
    vo = u32(d, H_VERT_OFF)
    for first, cnt in ((u32(d, b + 0x34), u16(d, b + 0x32)), (u32(d, b + 0x2C), u16(d, b + 0x30))):
        pts = []
        for k in range(cnt):
            o = vo + (first + k) * 4
            if o + 4 > len(d): break
            pt = struct.unpack_from("<2H", d, o)
            if pt[0] < 10000 and pt[1] < 10000: pts.append(pt)   # 0xFFFF = нет геометрии
        if pts:
            return sum(p[0] for p in pts) // len(pts), sum(p[1] for p in pts) // len(pts)
    return 0, 0

def area_type(flags):
    names = [(1, "Открытая местность"), (2, "День/Ночь"), (4, "Погода"), (8, "Город"),
             (16, "Лес"), (32, "Подземелье"), (64, "Расширенная ночь")]
    parts = [n for bit, n in names if flags & bit]
    if not flags & 1:
        parts.insert(0, "Интерьер")           # раньше: «Неизвестно»
    return ", ".join(parts)

def parse_are(d):
    if len(d) < 0xC4 or d[:4] != b"AREA" or d[4:8] != b"V9.1":
        return None
    r = {}
    flags = u16(d, H_AREA_TYPE)
    script = cstr(d[H_SCRIPT:H_SCRIPT + 8])
    if not re.fullmatch(r"[A-Za-z0-9_]+", script or "") or script.upper() == "NONE":
        script = ""
    r["props"] = {
        "area_type": area_type(flags),
        "can_rest": bool(flags & 0x80) or bool(flags & 1),   # [H] семантика бита 7 для IWD2 — проверить
        "area_type_flags": flags,
        "rest_indoors_bit": bool(flags & 0x80),
        "area_script": script,
    }
    # входы
    eo, ec = u32(d, H_ENTR_OFF), u32(d, H_ENTR_CNT)
    r["entrances"] = []
    if 0 < eo < len(d) and ec < 1000:
        for i in range(ec):
            b = eo + i * SZ_ENTR
            if b + SZ_ENTR > len(d): break
            r["entrances"].append({"name": cstr(d[b:b+32]), "x": u16(d, b+0x20), "y": u16(d, b+0x22)})
    # двери
    do, dc = u32(d, H_DOOR_OFF), u32(d, H_DOOR_CNT)
    r["doors"] = []
    if 0 < do < len(d) and dc < 1000:
        for i in range(dc):
            b = do + i * SZ_DOOR
            if b + SZ_DOOR > len(d): break
            fl = u32(d, b + 0x28)
            x, y = door_center(d, b)
            lock = u32(d, b + 0x8C)
            r["doors"].append({
                "name": cstr(d[b:b+32]), "x": x, "y": y, "type": "Door",
                "door_id": cstr(d[b+0x20:b+0x28]),
                "is_locked": bool(fl & 0x02), "lock_diff": (lock if lock <= 100 else 0) if fl & 0x02 else 0,
                "has_trap": bool(u16(d, b + 0x70)), "flags": fl,
                "key": cstr(d[b+0x78:b+0x80]), "script": cstr(d[b+0x80:b+0x88]),
            })
    # регионы
    ro, rc = u32(d, H_REGIONS_OFF), u16(d, H_REGIONS_CNT)
    r["regions"] = []
    if 0 < ro < len(d):
        for i in range(rc):
            b = ro + i * SZ_REGION
            if b + SZ_REGION > len(d): break
            l, t, rt, bt = struct.unpack_from("<4H", d, b + 0x22)   # было 0x24 — ошибка на 2 байта
            r["regions"].append({
                "name": cstr(d[b:b+32]), "type": u16(d, b + 0x20),
                "target_area": cstr(d[b+0x38:b+0x40]).upper(),      # реальное поле, не regex по имени
                "target_entrance": cstr(d[b+0x40:b+0x60]),
                "x": (l + rt) // 2, "y": (t + bt) // 2,
            })
    # предметы (общий пул) и контейнеры
    io, ic = u32(d, H_ITEMS_OFF), u16(d, H_ITEMS_CNT)
    pool = []
    if 0 < io < len(d):
        for i in range(ic):
            b = io + i * SZ_ITEM
            if b + SZ_ITEM > len(d): break
            pool.append(cstr(d[b:b+8]).upper())
    co, cc = u32(d, H_CONT_OFF), u16(d, H_CONT_CNT)
    r["containers"], r["ground"] = [], []
    if 0 < co < len(d):
        for i in range(cc):
            b = co + i * SZ_CONT
            if b + SZ_CONT > len(d): break
            idx, cnt = u32(d, b + 0x40), u32(d, b + 0x44)
            inv = [x for x in pool[idx:idx + cnt] if x] if idx != 0xFFFFFFFF and cnt < 200 else []
            rec = {"idx": i, "name": cstr(d[b:b+32]), "x": u16(d, b+0x20), "y": u16(d, b+0x22),
                   "type": u16(d, b+0x24), "lock_diff": u16(d, b+0x26) if u32(d, b+0x28) & 1 else 0,
                   "is_locked": bool(u32(d, b+0x28) & 1), "has_trap": bool(u16(d, b+0x30)),
                   "inventory": inv}
            if rec["type"] == CONT_PILE:
                r["ground"] += [{"resref": x, "x": rec["x"], "y": rec["y"]} for x in inv]
                continue                      # куча на земле — не контейнер, иначе дубли в карточках
            r["containers"].append(rec)
    return r

def main():
    props, doors, ground, conts, regs, entr = {}, {}, {}, {}, {}, {}
    seen, dups = {}, []
    # порядок слоёв: сначала BIF-экспорт, затем override (последний перекрывает)
    for root_dir in RAW_DIR.split(";"):
        for root, _, files in os.walk(root_dir):
            for fn in sorted(files):
                if not fn.upper().endswith(".ARE"): continue
                code = fn[:-4].upper()
                path = os.path.join(root, fn)
                try:
                    with open(path, "rb") as f:
                        raw = f.read()
                    r = parse_are(raw)
                except Exception as e:
                    print("ERR", fn, e); continue
                if r is None:
                    print("SKIP (не V9.1):", fn); continue
                h = hashlib.md5(raw).hexdigest()
                if code in seen:
                    same = seen[code][1] == h
                    dups.append((code, seen[code][0], path, same))
                seen[code] = (path, h)
                props[code] = r["props"]; entr[code] = r["entrances"]
                for tgt, key in ((doors, "doors"), (ground, "ground"), (conts, "containers"), (regs, "regions")):
                    if r[key]: tgt[code] = r[key]
                    else: tgt.pop(code, None)
    diff = [x for x in dups if not x[3]]
    print(f"Дубли ARE: {len(dups)} (идентичных: {len(dups) - len(diff)}, РАЗНЫХ: {len(diff)}). Побеждает последний найденный.")
    for code, a, b, _ in diff[:30]:
        print(f"  {code}: {a}  ->  {b}")
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, data in (("are_properties", props), ("are_doors_report", doors),
                       ("are_ground_items_report", ground), ("are_containers_report", conts),
                       ("regions_report", regs), ("are_entrances_report", entr)):
        with open(os.path.join(OUT_DIR, name + ".json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"ARE: {len(props)} | двери: {sum(map(len, doors.values()))} | входы: {sum(map(len, entr.values()))} | "
          f"контейнеры: {sum(map(len, conts.values()))} | на земле: {sum(map(len, ground.values()))} | регионы: {sum(map(len, regs.values()))}")

if __name__ == "__main__":
    main()
