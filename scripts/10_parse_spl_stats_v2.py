import os
import json
import struct
import sqlite3
import traceback
from collections import Counter

# IWD2EE Atlas — SPL parser v2
# Reads .SPL V2.0, TLK V1 names, the feature-block table,
# and links normal/casting effects to their source headers.
# It does not modify game files and does not delete existing spells_stats rows.

RAW_DIR = r"C:\Games\IWD2_Atlas_Raw"
DB_PATH = r"C:\Games\IWD2_Atlas_Tools\atlas.db"
TLK_PATH = os.path.join(RAW_DIR, "dialog.tlk")
FEMALE_TLK_PATH = os.path.join(RAW_DIR, "dialogf.tlk")

HEADER_SIZE = 0x82
EXT_HEADER_SIZE = 40
FEATURE_BLOCK_SIZE = 48

# Existing project mapping; these labels are only summaries, not a complete opcode spec.
STANDARD_EFFECT_LABELS = {
    0: "Бонус к AC",
    1: "Бонус к атаке",
    2: "Бонус к урону",
    12: "Доп. урон",
    15: "Бонус к характеристике",
    16: "Бонус к характеристике",
    17: "Бонус к характеристике",
    18: "Бонус к характеристике",
    19: "Бонус к характеристике",
    20: "Бонус к характеристике",
    39: "Лечение",
    44: "Сопротивление магии",
    45: "Установка характеристики",
    101: "Защита от заклинаний",
    206: "Защита от магии",
}


def u8(data, offset):
    return data[offset]


def u16(data, offset):
    return struct.unpack_from("<H", data, offset)[0]


def u32(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def decode_resref(raw):
    return raw.split(b"\x00", 1)[0].decode("ascii", errors="replace").strip()


def load_tlk(path):
    """Load TLK V1 string entries. Returns None if the file is absent/invalid."""
    if not os.path.isfile(path):
        print(f"[WARN] TLK отсутствует: {path}")
        return None

    with open(path, "rb") as f:
        data = f.read()

    if len(data) < 0x12 or data[:8] != b"TLK V1  ":
        print(f"[WARN] Неверная сигнатура/заголовок TLK: {path}")
        return None

    count = u32(data, 0x0A)
    strings_offset = u32(data, 0x0E)
    entries_start = 0x12
    entry_size = 26

    if entries_start + count * entry_size > len(data):
        print(f"[WARN] Таблица записей TLK выходит за границы файла: {path}")
        return None
    if strings_offset > len(data):
        print(f"[WARN] Strings offset выходит за границы TLK: {path}")
        return None

    strings = []
    for strref in range(count):
        entry = entries_start + strref * entry_size
        relative_offset = u32(data, entry + 0x12)
        length = u32(data, entry + 0x16)
        start = strings_offset + relative_offset
        end = start + length

        if length == 0:
            strings.append("")
            continue
        if start < strings_offset or end > len(data):
            strings.append("")
            continue

        raw = data[start:end]
        # Для русской локализации IWD2 используем Windows-1251.
        # Если конкретная сборка использует другую кодировку, сверить с Near Infinity.
        text = raw.decode("cp1251", errors="replace").replace("\x00", "").strip()
        strings.append(text)

    print(f"[INFO] TLK загружен: {os.path.basename(path)}; "
          f"header_count={count}; parsed_entries={len(strings)}")
    return strings


def get_tlk_text(strref, tlk_primary, tlk_female):
    if strref is None or strref == 0xFFFFFFFF:
        return ""
    for tlk in (tlk_primary, tlk_female):
        if tlk is not None and 0 <= strref < len(tlk):
            text = tlk[strref]
            if text:
                return text
    return ""


def parse_feature_block(data, offset, block_index):
    if offset < 0 or offset + FEATURE_BLOCK_SIZE > len(data):
        raise ValueError(f"Feature Block #{block_index} вне файла: offset=0x{offset:X}")

    raw = data[offset:offset + FEATURE_BLOCK_SIZE]
    return {
        "block_index": block_index,
        "file_offset": offset,
        "opcode": u16(raw, 0x00),
        "target_type": u8(raw, 0x02),
        "power": u8(raw, 0x03),
        "parameter1": u32(raw, 0x04),
        "parameter2": u32(raw, 0x08),
        "timing_mode": u8(raw, 0x0C),
        "resistance": u8(raw, 0x0D),
        "duration": u32(raw, 0x0E),
        "probability1": u8(raw, 0x12),
        "probability2": u8(raw, 0x13),
        "resource": decode_resref(raw[0x14:0x1C]),
        "dice_thrown": u32(raw, 0x1C),
        "dice_sides": u32(raw, 0x20),
        "saving_throw_type": u32(raw, 0x24),
        "saving_throw_bonus": u32(raw, 0x28),
        "special": u32(raw, 0x2C),
        "raw_hex": raw.hex(),
    }


def parse_spl(path):
    with open(path, "rb") as f:
        data = f.read()

    if len(data) < HEADER_SIZE or data[:4] != b"SPL " or data[4:8] != b"V2.0":
        raise ValueError("Не SPL V2.0 или файл короче заголовка")

    resref = os.path.splitext(os.path.basename(path))[0].upper()
    name_strref = u32(data, 0x08)
    description_strref = u32(data, 0x50)
    spell_type = u16(data, 0x1C)
    casting_graphics = u16(data, 0x22)
    min_level = u8(data, 0x24)
    school = u8(data, 0x25)
    secondary_type = u8(data, 0x27)
    spell_level = u32(data, 0x34)

    ext_offset = u32(data, 0x64)
    ext_count = u16(data, 0x68)
    feature_offset = u32(data, 0x6A)
    casting_feature_offset = u16(data, 0x6E)
    casting_feature_count = u16(data, 0x70)

    if ext_count and (ext_offset < HEADER_SIZE or ext_offset + ext_count * EXT_HEADER_SIZE > len(data)):
        raise ValueError(
            f"Extended Headers вне файла: offset=0x{ext_offset:X}, count={ext_count}"
        )
    if feature_offset < HEADER_SIZE or feature_offset > len(data):
        raise ValueError(f"Feature Block Table offset вне файла: 0x{feature_offset:X}")

    remaining = len(data) - feature_offset
    if remaining % FEATURE_BLOCK_SIZE != 0:
        raise ValueError(
            f"Область Feature Blocks не кратна {FEATURE_BLOCK_SIZE}: "
            f"offset=0x{feature_offset:X}, remaining={remaining}"
        )
    feature_count = remaining // FEATURE_BLOCK_SIZE

    blocks = [
        parse_feature_block(data, feature_offset + i * FEATURE_BLOCK_SIZE, i)
        for i in range(feature_count)
    ]

    extended_headers = []
    links = []

    for header_index in range(ext_count):
        off = ext_offset + header_index * EXT_HEADER_SIZE
        count = u16(data, off + 0x1E)
        first_index = u16(data, off + 0x20)

        # IESDP SPL V2.0: this is an index/window into the shared feature-block
        # table, not a byte offset into the file. Confirmed on SPWI304.SPL:
        # offsets 2,5,8,... and counts 3 address the 20-block table.
        if first_index + count > feature_count:
            raise ValueError(
                f"{resref}: EH #{header_index} references blocks "
                f"{first_index}..{first_index + count - 1}, table has {feature_count}"
            )

        extended_headers.append({
            "header_index": header_index,
            "file_offset": off,
            "spell_form": u8(data, off + 0x00),
            "location": u16(data, off + 0x02),
            "memorized_icon": decode_resref(data[off + 0x04:off + 0x0C]),
            "target": u8(data, off + 0x0C),
            "target_count": u8(data, off + 0x0D),
            "range": u16(data, off + 0x0E),
            "level_required": u16(data, off + 0x10),
            "casting_time": u16(data, off + 0x12),
            "times_per_day": u16(data, off + 0x14),
            "dice_sides_unused": u16(data, off + 0x16),
            "dice_thrown_unused": u16(data, off + 0x18),
            "enchanted_unused": u16(data, off + 0x1A),
            "damage_type_unused": u16(data, off + 0x1C),
            "feature_count": count,
            "feature_first_index": first_index,
            "charges_unused": u16(data, off + 0x22),
            "charge_depletion_unused": u16(data, off + 0x24),
            "projectile": u16(data, off + 0x26),
        })

        for sequence_index in range(count):
            links.append({
                "group_type": "extended_header",
                "header_index": header_index,
                "sequence_index": sequence_index,
                "block_index": first_index + sequence_index,
            })

    if casting_feature_offset + casting_feature_count > feature_count:
        raise ValueError(
            f"{resref}: casting feature range {casting_feature_offset}.."
            f"{casting_feature_offset + casting_feature_count - 1} "
            f"outside table ({feature_count} blocks)"
        )

    for sequence_index in range(casting_feature_count):
        links.append({
            "group_type": "casting",
            "header_index": None,
            "sequence_index": sequence_index,
            "block_index": casting_feature_offset + sequence_index,
        })

    return {
        "resref": resref,
        "file_size": len(data),
        "name_strref": name_strref,
        "description_strref": description_strref,
        "spell_type": spell_type,
        "casting_graphics": casting_graphics,
        "min_level": min_level,
        "school": school,
        "secondary_type": secondary_type,
        "spell_level": spell_level,
        "extended_header_offset": ext_offset,
        "extended_header_count": ext_count,
        "feature_block_offset": feature_offset,
        "feature_block_count": feature_count,
        "casting_feature_offset": casting_feature_offset,
        "casting_feature_count": casting_feature_count,
        "blocks": blocks,
        "extended_headers": extended_headers,
        "links": links,
    }


def ensure_column(cursor, table, column, declaration):
    columns = {row[1] for row in cursor.execute(f"PRAGMA table_info({table})")}
    if column not in columns:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")


def create_tables(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS spells_stats (
            resref TEXT PRIMARY KEY,
            name TEXT,
            spell_level INTEGER,
            school INTEGER,
            spell_type INTEGER
        )
    """)

    for column, declaration in [
        ("name_strref", "INTEGER"),
        ("description_strref", "INTEGER"),
        ("description", "TEXT"),
        ("casting_graphics", "INTEGER"),
        ("min_level", "INTEGER"),
        ("secondary_type", "INTEGER"),
        ("extended_header_offset", "INTEGER"),
        ("extended_header_count", "INTEGER"),
        ("feature_block_offset", "INTEGER"),
        ("feature_block_count", "INTEGER"),
        ("casting_feature_offset", "INTEGER"),
        ("casting_feature_count", "INTEGER"),
        ("effects", "TEXT"),
        ("effects_raw", "TEXT"),
        ("parse_status", "TEXT"),
    ]:
        ensure_column(cursor, "spells_stats", column, declaration)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS spl_feature_blocks (
            resref TEXT NOT NULL,
            block_index INTEGER NOT NULL,
            file_offset INTEGER NOT NULL,
            opcode INTEGER NOT NULL,
            target_type INTEGER NOT NULL,
            power INTEGER NOT NULL,
            parameter1 INTEGER NOT NULL,
            parameter2 INTEGER NOT NULL,
            timing_mode INTEGER NOT NULL,
            resistance INTEGER NOT NULL,
            duration INTEGER NOT NULL,
            probability1 INTEGER NOT NULL,
            probability2 INTEGER NOT NULL,
            resource TEXT NOT NULL,
            dice_thrown INTEGER NOT NULL,
            dice_sides INTEGER NOT NULL,
            saving_throw_type INTEGER NOT NULL,
            saving_throw_bonus INTEGER NOT NULL,
            special INTEGER NOT NULL,
            raw_hex TEXT NOT NULL,
            PRIMARY KEY (resref, block_index)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS spl_effect_links (
            resref TEXT NOT NULL,
            group_type TEXT NOT NULL,
            header_index INTEGER,
            sequence_index INTEGER NOT NULL,
            block_index INTEGER NOT NULL,
            PRIMARY KEY (resref, group_type, header_index, sequence_index)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS spl_extended_headers (
            resref TEXT NOT NULL,
            header_index INTEGER NOT NULL,
            file_offset INTEGER NOT NULL,
            spell_form INTEGER,
            location INTEGER,
            memorized_icon TEXT,
            target INTEGER,
            target_count INTEGER,
            range INTEGER,
            level_required INTEGER,
            casting_time INTEGER,
            times_per_day INTEGER,
            dice_sides_unused INTEGER,
            dice_thrown_unused INTEGER,
            enchanted_unused INTEGER,
            damage_type_unused INTEGER,
            feature_count INTEGER,
            feature_first_index INTEGER,
            charges_unused INTEGER,
            charge_depletion_unused INTEGER,
            projectile INTEGER,
            PRIMARY KEY (resref, header_index)
        )
    """)


def main():
    if not os.path.isdir(RAW_DIR):
        raise FileNotFoundError(f"RAW_DIR не найден: {RAW_DIR}")
    if not os.path.isfile(DB_PATH):
        raise FileNotFoundError(
            f"База не найдена: {DB_PATH}. Скрипт не создаёт новую БД автоматически."
        )

    tlk_primary = load_tlk(TLK_PATH)
    tlk_female = load_tlk(FEMALE_TLK_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    parsed = 0
    errors = []
    effect_opcodes = Counter()
    standard_count = 0
    custom_500_count = 0
    named_count = 0

    try:
        create_tables(cursor)
        conn.commit()

        # One transaction for the current pass. Existing spells_stats rows are
        # upserted, not globally deleted. Per-resref detail rows are refreshed.
        conn.execute("BEGIN")

        for root, _dirs, files in os.walk(RAW_DIR):
            for filename in files:
                if not filename.upper().endswith(".SPL"):
                    continue

                path = os.path.join(root, filename)
                try:
                    spl = parse_spl(path)
                    resref = spl["resref"]
                    name = get_tlk_text(spl["name_strref"], tlk_primary, tlk_female)
                    description = get_tlk_text(
                        spl["description_strref"], tlk_primary, tlk_female
                    )
                    if name:
                        named_count += 1

                    linked_effects = []
                    for link in spl["links"]:
                        block = spl["blocks"][link["block_index"]]
                        effect_opcodes[block["opcode"]] += 1
                        if block["opcode"] in STANDARD_EFFECT_LABELS:
                            standard_count += 1
                        if block["opcode"] == 500:
                            custom_500_count += 1

                        linked_effects.append({
                            **link,
                            **block,
                            "label": STANDARD_EFFECT_LABELS.get(
                                block["opcode"],
                                "IWD2EE opcode 500 / не аудировано"
                                if block["opcode"] == 500 else
                                "Не распознано"
                            ),
                        })

                    standard_effects = [
                        e for e in linked_effects
                        if e["opcode"] in STANDARD_EFFECT_LABELS
                    ]

                    cursor.execute("""
                        INSERT INTO spells_stats (
                            resref, name, spell_level, school, spell_type,
                            name_strref, description_strref, description,
                            casting_graphics, min_level, secondary_type,
                            extended_header_offset, extended_header_count,
                            feature_block_offset, feature_block_count,
                            casting_feature_offset, casting_feature_count,
                            effects, effects_raw, parse_status
                        ) VALUES (
                            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                        )
                        ON CONFLICT(resref) DO UPDATE SET
                            name=excluded.name,
                            spell_level=excluded.spell_level,
                            school=excluded.school,
                            spell_type=excluded.spell_type,
                            name_strref=excluded.name_strref,
                            description_strref=excluded.description_strref,
                            description=excluded.description,
                            casting_graphics=excluded.casting_graphics,
                            min_level=excluded.min_level,
                            secondary_type=excluded.secondary_type,
                            extended_header_offset=excluded.extended_header_offset,
                            extended_header_count=excluded.extended_header_count,
                            feature_block_offset=excluded.feature_block_offset,
                            feature_block_count=excluded.feature_block_count,
                            casting_feature_offset=excluded.casting_feature_offset,
                            casting_feature_count=excluded.casting_feature_count,
                            effects=excluded.effects,
                            effects_raw=excluded.effects_raw,
                            parse_status=excluded.parse_status
                    """, (
                        resref, name, spl["spell_level"], spl["school"], spl["spell_type"],
                        spl["name_strref"], spl["description_strref"], description,
                        spl["casting_graphics"], spl["min_level"], spl["secondary_type"],
                        spl["extended_header_offset"], spl["extended_header_count"],
                        spl["feature_block_offset"], spl["feature_block_count"],
                        spl["casting_feature_offset"], spl["casting_feature_count"],
                        json.dumps(standard_effects, ensure_ascii=False),
                        json.dumps(linked_effects, ensure_ascii=False),
                        "ok",
                    ))

                    cursor.execute("DELETE FROM spl_feature_blocks WHERE resref=?", (resref,))
                    cursor.execute("DELETE FROM spl_effect_links WHERE resref=?", (resref,))
                    cursor.execute("DELETE FROM spl_extended_headers WHERE resref=?", (resref,))

                    cursor.executemany("""
                        INSERT INTO spl_feature_blocks (
                            resref, block_index, file_offset, opcode, target_type, power,
                            parameter1, parameter2, timing_mode, resistance, duration,
                            probability1, probability2, resource, dice_thrown, dice_sides,
                            saving_throw_type, saving_throw_bonus, special, raw_hex
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, [
                        (
                            resref, b["block_index"], b["file_offset"], b["opcode"],
                            b["target_type"], b["power"], b["parameter1"], b["parameter2"],
                            b["timing_mode"], b["resistance"], b["duration"],
                            b["probability1"], b["probability2"], b["resource"],
                            b["dice_thrown"], b["dice_sides"], b["saving_throw_type"],
                            b["saving_throw_bonus"], b["special"], b["raw_hex"],
                        )
                        for b in spl["blocks"]
                    ])

                    cursor.executemany("""
                        INSERT INTO spl_effect_links (
                            resref, group_type, header_index, sequence_index, block_index
                        ) VALUES (?, ?, ?, ?, ?)
                    """, [
                        (
                            resref, link["group_type"], link["header_index"],
                            link["sequence_index"], link["block_index"],
                        )
                        for link in spl["links"]
                    ])

                    cursor.executemany("""
                        INSERT INTO spl_extended_headers (
                            resref, header_index, file_offset, spell_form, location,
                            memorized_icon, target, target_count, range, level_required,
                            casting_time, times_per_day, dice_sides_unused,
                            dice_thrown_unused, enchanted_unused, damage_type_unused,
                            feature_count, feature_first_index, charges_unused,
                            charge_depletion_unused, projectile
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, [
                        (
                            resref, h["header_index"], h["file_offset"], h["spell_form"],
                            h["location"], h["memorized_icon"], h["target"], h["target_count"],
                            h["range"], h["level_required"], h["casting_time"],
                            h["times_per_day"], h["dice_sides_unused"],
                            h["dice_thrown_unused"], h["enchanted_unused"],
                            h["damage_type_unused"], h["feature_count"],
                            h["feature_first_index"], h["charges_unused"],
                            h["charge_depletion_unused"], h["projectile"],
                        )
                        for h in spl["extended_headers"]
                    ])

                    parsed += 1

                except Exception as exc:
                    errors.append((path, str(exc)))
                    print(f"[ERROR] {path}: {exc}")

        conn.commit()

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print("\n=== SPL parse summary ===")
    print(f"Обработано SPL: {parsed}")
    print(f"С валидным непустым именем TLK: {named_count}")
    print(f"Распознанных стандартных эффектов (с учётом ссылок): {standard_count}")
    print(f"Ссылок на opcode 500: {custom_500_count}")
    print(f"Ошибок разбора: {len(errors)}")
    print("Частые opcode (по ссылкам из EH и casting):")
    for opcode, count in effect_opcodes.most_common(20):
        print(f"  {opcode}: {count}")

    if errors:
        error_path = os.path.join(os.path.dirname(DB_PATH), "spl_parse_errors.tsv")
        with open(error_path, "w", encoding="utf-8") as f:
            f.write("path\terror\n")
            for path, error in errors:
                f.write(path.replace("\t", " ") + "\t" + error.replace("\t", " ") + "\n")
        print(f"Список ошибок: {error_path}")

    print("\nПримечание: таблицы spells_stats обновляются через UPSERT; глобального DELETE нет.")
    print("Подробные поля: spl_feature_blocks; связи с EH/casting: spl_effect_links.")
    print("EH: spl_extended_headers.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter...")
