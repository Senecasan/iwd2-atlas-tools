import os
import struct
import json
import re
import traceback

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
OUT_PATH = r"C:\Games\IWD2_Atlas_Tools\reports\regions_report.json"

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

MIN_BBOX_COORD = 5


def main():
    print("Чтение переходов (с расчетом центра Bounding Box)...")
    report = {}
    duplicates = []  # (area_code, старый_path, новый_path, old_count, new_count)
    stats = {'total': 0, 'kept': 0, 'skipped_bbox': 0, 'skipped_dup': 0}
    seen_paths = {}  # area_code -> path первого вхождения

    for root, dirs, files in os.walk(RAW_DIR):
        for fn in files:
            if not fn.upper().endswith('.ARE'):
                continue
            area_code = fn[:-4].upper()
            path = os.path.join(root, fn)

            try:
                with open(path, 'rb') as f:
                    d = f.read()

                if len(d) < 0x9C or d[:4] != b'AREA':
                    continue

                reg_offset = struct.unpack('<I', d[0x6C:0x70])[0]
                reg_count  = struct.unpack('<H', d[0x6A:0x6C])[0]

                area_regs = []
                if reg_offset > 0 and reg_count > 0 and reg_offset < len(d):
                    for i in range(reg_count):
                        base = reg_offset + i * 0xC4
                        if base + 0xC4 > len(d):
                            break
                        stats['total'] += 1

                        raw_name = d[base:base + 32].split(b'\x00')[0]
                        name = raw_name.decode('cp1251', errors='replace').strip()

                        left   = struct.unpack('<H', d[base + 0x24:base + 0x26])[0]
                        top    = struct.unpack('<H', d[base + 0x26:base + 0x28])[0]
                        right  = struct.unpack('<H', d[base + 0x28:base + 0x2A])[0]
                        bottom = struct.unpack('<H', d[base + 0x2A:base + 0x2C])[0]

                        x = (left + right) // 2
                        y = (top + bottom) // 2

                        if x < MIN_BBOX_COORD and y < MIN_BBOX_COORD:
                            stats['skipped_bbox'] += 1
                            continue

                        target = ""
                        match = re.search(r'To(\d+)', name, re.IGNORECASE)
                        if match:
                            target = f"AR{match.group(1)}"

                        area_regs.append({
                            'name': name, 'target_area': target, 'x': x, 'y': y
                        })
                        stats['kept'] += 1

                if not area_regs:
                    continue

                # Детект дублей area_code (RAW vs Override)
                if area_code in report:
                    duplicates.append((
                        area_code, seen_paths[area_code], path,
                        len(report[area_code]), len(area_regs)
                    ))
                    stats['skipped_dup'] += len(area_regs)
                    # Оставляем первую копию (обычно базовую)
                    continue

                seen_paths[area_code] = path
                report[area_code] = area_regs

            except Exception:
                pass

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    total_in_report = sum(len(v) for v in report.values())

    print(f"Всего регионов (с дублями): {stats['total']}")
    print(f"Отсечено по bbox:          {stats['skipped_bbox']}")
    print(f"Прошло фильтр (до дедупа): {stats['kept']}")
    print(f"Отброшено как дубли ARE:   {stats['skipped_dup']}")
    print(f"---")
    print(f"Уникальных областей:       {len(report)}")
    print(f"Записей в JSON:            {total_in_report}")

    if duplicates:
        print(f"\n⚠️  Найдены дубликаты ARE-файлов ({len(duplicates)}):")
        for ac, p1, p2, n1, n2 in duplicates[:20]:
            print(f"  {ac}: было {n1} рег. из {p1}")
            print(f"           пропущено {n2} рег. из {p2}")
        if len(duplicates) > 20:
            print(f"  ... и ещё {len(duplicates) - 20}. Проверь RAW_DIR на дубли.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter...")