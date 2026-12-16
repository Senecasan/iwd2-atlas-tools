import os, json

RAW_DIR     = r"C:\Games\IWD2_Atlas_Raw"
REPORT_PATH = r"C:\Games\IWD2_Atlas_Tools\cre_scripts_report.json"

SCRIPT_BASE = 0x826
SLOT_NAMES  = ['override','class','race','general','default',
               'area','specific','team','combat']

def classify(raw8):
    t = raw8.rstrip(b'\x00')
    if not t: return 'empty'
    if len(t) > 8: return 'garbage'
    for c in t:
        if not ((0x61 <= c <= 0x7A) or (0x41 <= c <= 0x5A) or
                (0x30 <= c <= 0x39) or c == 0x5F):
            return 'garbage'
    return 'item'

def as_resref(raw8):
    return raw8.rstrip(b'\x00').decode('ascii', errors='replace').upper()

def main():
    data, samples = {}, []
    total = with_scripts = 0

    for fn in sorted(os.listdir(RAW_DIR)):
        if not fn.upper().endswith('.CRE'): continue
        total += 1
        name = fn[:-4].upper()
        try:
            with open(os.path.join(RAW_DIR, fn), 'rb') as f:
                d = f.read()
            if len(d) < SCRIPT_BASE + 9 * 8 or d[:4] != b'CRE ':
                continue
            scripts, valid = {}, 0
            for i, slot in enumerate(SLOT_NAMES):
                off = SCRIPT_BASE + i * 8
                raw = d[off:off+8]
                if classify(raw) == 'item':
                    scripts[slot] = as_resref(raw)
                    valid += 1
            if valid > 0:
                data[name] = scripts
                with_scripts += 1
                if len(samples) < 10:
                    samples.append((name, scripts))
        except Exception as e:
            print(f"  [!] {name}: {e}")

    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[+] Всего .CRE: {total}")
    print(f"[+] С непустыми CRE-скриптами: {with_scripts}")
    print(f"[+] Отчет: {REPORT_PATH}")
    print("Примеры:")
    for n, s in samples:
        print(f"  {n}: {s}")

if __name__ == "__main__":
    main()
    input("\nEnter...")