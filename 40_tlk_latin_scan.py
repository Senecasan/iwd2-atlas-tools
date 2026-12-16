# 40_tlk_latin_scan.py - read-only: list strrefs in dialog.tlk that look untranslated (mostly Latin letters) in a Russian TLK.
# usage: py 40_tlk_latin_scan.py "C:\Games\Icewind Dale 2 (ReBuild)\dialog.tlk" [MIN_LEN] [MIN_RATIO] > latin.txt
import struct, sys, re

def main():
    path = sys.argv[1]
    min_len = int(sys.argv[2]) if len(sys.argv) > 2 else 25
    min_ratio = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
    d = open(path, "rb").read()
    assert d[:4] == b"TLK ", "not a TLK"
    count, str_off = struct.unpack_from("<II", d, 10)
    n = 0
    for r in range(count):
        flags, snd, vol, pit, off, ln = struct.unpack_from("<H8sIIII", d, 18 + 26 * r)
        if ln < min_len:
            continue
        t = d[str_off + off: str_off + off + ln].decode("cp1251", errors="replace")
        letters = re.findall(r"[A-Za-z\u0400-\u04FF]", t)
        if not letters:
            continue
        lat = sum(1 for c in letters if c.isascii())
        if lat / len(letters) >= min_ratio:
            n += 1
            print("#%d [flags=%d, len=%d] %s" % (r, flags, ln, t.replace("\r", " ").replace("\n", " ")[:200]))
    print("\n%d string(s) with Latin ratio >= %.2f and len >= %d of %d" % (n, min_ratio, min_len, count))

if __name__ == "__main__":
    main()
