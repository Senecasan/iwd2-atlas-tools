# 05_parse_are_actors.py
import os
import struct
import json
import traceback

RAW_DIR     = r"C:\Games\IWD2_Atlas_Raw"
REPORT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\are_actors_report.json"

os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)

ACTOR_SIZE       = 0x110
NAME_OFFSET      = 0x00
COORDS_OFFSET    = 0x20
SCRIPT_OFFSETS   = [0x58, 0x60, 0x68, 0x70, 0x78]
SCRIPT_LABELS    = ['override', 'class', 'race', 'general', 'default']
CRE_REF_OFFSET   = 0x80


def classify(raw8):
    t = raw8.rstrip(b'\x00')
    if not t or len(t) > 8:
        return False
    for c in t:
        if not ((0x61 <= c <= 0x7A) or (0x41 <= c <= 0x5A) or
                (0x30 <= c <= 0x39) or c == 0x5F):
            return False
    return True


def as_str(raw8):
    return raw8.rstrip(b'\x00').decode('ascii', errors='replace')


def load_cre_names():
    return {fn[:-4].upper() for fn in os.listdir(RAW_DIR) if fn.upper().endswith('.CRE')}


def parse_are(path, cre_names):
    with open(path, 'rb') as f:
        d = f.read()
    if d[:4] != b'AREA' or len(d) < 0x70:
        return None
    size = len(d)
    actors_offset = struct.unpack('<I', d[0x64:0x68])[0]
    actors_count  = struct.unpack('<H', d[0x68:0x6a])[0]
    if not (0 < actors_offset < size) or actors_count == 0:
        return None

    actors = []
    for i in range(actors_count):
        base = actors_offset + i * ACTOR_SIZE
        if base + ACTOR_SIZE > size:
            break
        cre_name = as_str(d[base + CRE_REF_OFFSET:base + CRE_REF_OFFSET + 8]).upper()
        if cre_name not in cre_names:
            continue
        name = d[base + NAME_OFFSET:base + NAME_OFFSET + 32] \
            .split(b'\x00')[0].decode('cp1251', errors='replace').strip()
        x = struct.unpack('<H', d[base + COORDS_OFFSET:base + COORDS_OFFSET + 2])[0]
        y = struct.unpack('<H', d[base + COORDS_OFFSET + 2:base + COORDS_OFFSET + 4])[0]
        scripts = {}
        for label, off in zip(SCRIPT_LABELS, SCRIPT_OFFSETS):
            raw = d[base + off:base + off + 8]
            if classify(raw):
                scripts[label] = as_str(raw).upper()
        actors.append({
            'cre_ref': cre_name, 'name': name,
            'x': x, 'y': y, 'scripts': scripts
        })
    return actors


def main():
    cre_names = load_cre_names()
    print(f"Loaded {len(cre_names)} CRE names")

    report = {}
    seen_paths = {}
    duplicates = []
    total = 0
    files_ok = 0

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in sorted(files):
            if not fn.upper().endswith('.ARE'):
                continue
            area_code = fn[:-4].upper()
            path = os.path.join(root, fn)

            actors = parse_are(path, cre_names)
            if not actors:
                continue

            if area_code in report:
                duplicates.append((area_code, seen_paths[area_code], path,
                                   len(report[area_code]), len(actors)))
                continue

            seen_paths[area_code] = path
            report[area_code] = actors
            total += len(actors)
            files_ok += 1

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Областей с NPC: {files_ok}")
    print(f"Всего NPC в JSON: {total}")
    if duplicates:
        print(f"\n⚠️  Пропущено дубликатов ARE-файлов: {len(duplicates)}")
        for ac, p1, p2, n1, n2 in duplicates[:20]:
            print(f"  {ac}: оставлена {p1} ({n1} акт.), пропущена {p2} ({n2} акт.)")
        if len(duplicates) > 20:
            print(f"  ... и ещё {len(duplicates) - 20}.")
    print(f"Отчёт: {REPORT_PATH}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter...")