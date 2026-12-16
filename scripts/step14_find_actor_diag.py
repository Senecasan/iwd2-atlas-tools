import os

RAW_DIR    = r"C:\Games\IWD2_Atlas_Raw"
DEBUG_PATH = r"C:\Games\IWD2_Atlas_Tools\are_diag3.txt"

def classify(raw8):
    t = raw8.rstrip(b'\x00')
    if not t or len(t) > 8: return 'garbage'
    for c in t:
        if not ((0x61 <= c <= 0x7A) or (0x41 <= c <= 0x5A) or
                (0x30 <= c <= 0x39) or c == 0x5F):
            return 'garbage'
    return 'item'

def load_cre_names():
    names = set()
    for fn in os.listdir(RAW_DIR):
        if fn.upper().endswith('.CRE'):
            names.add(fn[:-4].upper().encode('ascii'))
    return names

def dump_block(dbg, d, lo, hi, marker_off=None, prefix='    '):
    lo, hi = max(0, lo), min(len(d), hi)
    for base in range(lo, hi, 0x10):
        chunk = d[base:base+0x10]
        if not chunk: break
        hexs = ' '.join(f'{b:02x}' for b in chunk)
        asci = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
        mark = '  <<<' if (marker_off is not None and
                           base <= marker_off < base + 0x10) else ''
        dbg.append(f"{prefix}{base:04x}: {hexs:<48}  {asci}{mark}")

def main():
    dbg = []
    cre_names = load_cre_names()
    dbg.append(f"Известных CRE-имён: {len(cre_names)}")

    are_files = sorted(f for f in os.listdir(RAW_DIR) if f.upper().endswith('.ARE'))
    dbg.append(f"ARE-файлов: {len(are_files)}")
    dbg.append("")

    # 1) Header dump двух эталонов
    for target in ('AR1004.ARE', 'AR2000.ARE'):
        path = os.path.join(RAW_DIR, target)
        if not os.path.exists(path): continue
        with open(path, 'rb') as f:
            d = f.read()
        dbg.append(f"=== Header dump {target} (size={len(d)}) ===")
        dump_block(dbg, d, 0x00, 0x100)
        dbg.append("")

    # 2) Поиск любых CRE-имён
    dbg.append("=== Поиск любых CRE-имён во всех ARE ===")
    total_hits = 0
    files_with_hits = 0
    for fn in are_files:
        path = os.path.join(RAW_DIR, fn)
        with open(path, 'rb') as f:
            d = f.read()
        if d[:4] != b'AREA':
            dbg.append(f"  {fn}: sig={d[:4]!r} (пропуск)")
            continue

        hits = []
        i = 0
        while i <= len(d) - 8:
            t = d[i:i+8].rstrip(b'\x00')
            if t in cre_names:
                hits.append((i, t.decode()))
                i += 8
            else:
                i += 1

        if not hits:
            continue
        files_with_hits += 1
        total_hits += len(hits)
        dbg.append(f"  {fn} ({len(hits)} hits, size={len(d)}):")
        for off, name in hits[:8]:
            dbg.append(f"    @0x{off:x}: '{name}'")
        if len(hits) > 8:
            dbg.append(f"    ... и ещё {len(hits)-8}")

        first_off = hits[0][0]
        lo, hi = first_off - 0x40, first_off + 0x100
        dbg.append(f"    --- Dump вокруг 0x{first_off:x} ---")
        dump_block(dbg, d, lo, hi, marker_off=first_off)

        # Валидные RESREF рядом (это и есть скрипты)
        dbg.append(f"    --- Валидные 8-byte RESREF в радиусе ±0x100 ---")
        lo2, hi2 = max(0, first_off - 0x100), min(len(d), first_off + 0x100)
        for off in range(lo2, hi2 - 8):
            raw = d[off:off+8]
            if classify(raw) == 'item':
                t = raw.rstrip(b'\x00').decode('ascii')
                if len(t) >= 3:
                    delta = off - first_off
                    dbg.append(f"      0x{off:x} (CRE{delta:+d}): '{t}'")
        dbg.append("")

    dbg.append(f"Файлов с hits: {files_with_hits} / {len(are_files)}")
    dbg.append(f"Всего hits: {total_hits}")

    with open(DEBUG_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(dbg))
    print(f"[+] Wrote: {DEBUG_PATH}")

if __name__ == "__main__":
    main()
    input("\nEnter...")