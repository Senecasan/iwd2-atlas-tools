import struct, sys

def read_tlk(path, refs, enc="cp1251"):
    with open(path, "rb") as f:
        d = f.read()
    assert d[:4] == b"TLK ", "не TLK"
    count, str_off = struct.unpack_from("<II", d, 10)
    for r in refs:
        if not 0 <= r < count:
            print(f"#{r}: вне диапазона (всего {count})")
            continue
        flags, snd, vol, pit, off, ln = struct.unpack_from("<H8sIIII", d, 18 + 26 * r)
        txt = d[str_off + off: str_off + off + ln].decode(enc, errors="replace")
        print(f"#{r} [flags={flags}, len={ln}] {txt}\n")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print('Использование: py tlk_get.py "путь\\dialog.tlk" 46085 46147 [диапазон 100-105]')
        sys.exit(1)
    path = sys.argv[1]
    refs = []
    for a in sys.argv[2:]:
        if "-" in a:
            x, y = a.split("-")
            refs += range(int(x), int(y) + 1)
        else:
            refs.append(int(a))
    read_tlk(path, refs)
