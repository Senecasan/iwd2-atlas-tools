
import struct
import sys
from pathlib import Path

ENTRY_SIZE = 26
HEADER_SIZE = 18
TARGET_STRREF = 38690

def extract_tlk(filename, target=TARGET_STRREF, encoding="cp1251"):
    path = Path(filename)
    data = path.read_bytes()

    if len(data) < HEADER_SIZE:
        raise ValueError("Файл слишком короткий для TLK.")

    signature = data[0:4]
    version = data[4:8]

    if signature != b"TLK " or version != b"V1  ":
        raise ValueError(
            f"Неизвестный формат: signature={signature!r}, "
            f"version={version!r}"
        )

    language_id = struct.unpack_from("<H", data, 8)[0]
    count = struct.unpack_from("<I", data, 10)[0]
    strings_offset = struct.unpack_from("<I", data, 14)[0]

    entries_end = HEADER_SIZE + count * ENTRY_SIZE

    if entries_end > len(data):
        raise ValueError("Таблица записей выходит за границы файла.")

    if strings_offset < entries_end or strings_offset > len(data):
        raise ValueError("Некорректный offset секции строк.")

    print(f"Файл: {path}")
    print(f"Версия: {version.decode('ascii')}")
    print(f"Language ID: {language_id}")
    print(f"Количество строк: {count}")
    print(f"Offset строк: 0x{strings_offset:X}")

    if target >= count:
        raise IndexError(
            f"Strref {target} отсутствует. Последний индекс: {count - 1}"
        )

    def get_string(strref):
        pos = HEADER_SIZE + strref * ENTRY_SIZE

        flags = struct.unpack_from("<H", data, pos)[0]
        offset, length = struct.unpack_from("<II", data, pos + 18)

        if not (flags & 1):
            return flags, ""

        start = strings_offset + offset
        end = start + length

        if start < strings_offset or end > len(data):
            raise ValueError(f"Некорректные границы строки {strref}")

        raw = data[start:end]

        try:
            text = raw.decode(encoding)
        except UnicodeDecodeError:
            text = raw.decode(encoding, errors="replace")

        return flags, text.rstrip("\x00")

    print("\n=== ЦЕЛЕВАЯ СТРОКА ===")
    flags, text = get_string(target)
    print(f"Strref: {target}")
    print(f"Flags: 0x{flags:04X}")
    print(f"Текст: {text!r}")

    print("\n=== СОСЕДНИЕ СТРОКИ ===")
    results = []

    for ref in range(max(0, target - 3), min(count, target + 4)):
        flags, value = get_string(ref)
        line = f"{ref}: {value}"
        print(line)
        results.append(line)

    output = path.with_name(f"strref_{target}.txt")
    output.write_text(
        f"File: {path}\n"
        f"Language ID: {language_id}\n"
        f"Encoding: {encoding}\n\n"
        f"Strref {target}:\n{text}\n\n"
        + "\n".join(results),
        encoding="utf-8"
    )

    print(f"\nРезультат сохранён: {output}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Использование: python extract_tlk.py "путь\\dialog.tlk"')
        sys.exit(1)

    filename = sys.argv[1]
    target = int(sys.argv[2]) if len(sys.argv) > 2 else TARGET_STRREF
    encoding = sys.argv[3] if len(sys.argv) > 3 else "cp1251"

    extract_tlk(filename, target, encoding)
