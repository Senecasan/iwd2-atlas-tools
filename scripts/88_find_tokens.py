# -*- coding: utf-8 -*-
"""88: в каких файлах игры встречаются строки (без учёта регистра), включая BIF. Ничего не меняет.
py 88_find_tokens.py "C:\\Games\\Icewind Dale 2 (ReBuild)" out_run 10Swift SR_Dereth SR_Sabrina 41FakeAltarDestroyed 41WesternPassDone Emma_Healing
Выход: out_run\\tokens.txt (токен -> список файлов), пропускает медиа и weidu_external."""
import os, sys
SKIP = {".wav", ".mus", ".acm", ".bik", ".mve", ".bam", ".bmp", ".mos", ".tis", ".png", ".jpg", ".ttf", ".dll", ".exe", ".pvrz", ".wbm", ".ogg"}
def main():
    if len(sys.argv) < 4: print(__doc__); return
    game, out = sys.argv[1:3]; toks = [t.lower().encode("latin1") for t in sys.argv[3:]]; res = {t: [] for t in toks}
    keep = max(len(t) for t in toks)
    for dp, dn, fn in os.walk(game):
        dn[:] = [d for d in dn if d.lower() not in ("weidu_external", "music", "movies", "cache")]
        for f in fn:
            if os.path.splitext(f)[1].lower() in SKIP: continue
            p = os.path.join(dp, f); found = set(); tail = b""
            try:
                with open(p, "rb") as fh:
                    while True:
                        c = fh.read(8 << 20)
                        if not c: break
                        b = (tail + c).lower()
                        for t in toks:
                            if t not in found and t in b: found.add(t)
                        tail = b[-keep:]
            except OSError: continue
            for t in found: res[t].append(os.path.relpath(p, game))
    os.makedirs(out, exist_ok=True)
    txt = "\n".join("%s:\n  %s" % (t.decode(), "\n  ".join(v) or "(нет)") for t, v in res.items())
    open(os.path.join(out, "tokens.txt"), "w", encoding="utf-8").write(txt); print(txt)
if __name__ == "__main__": main()
