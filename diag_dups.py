import difflib, os
R = r'C:\Games\IWD2_Atlas_Raw'
def rd(p):
    b = open(p, 'rb').read()
    try: return b.decode('utf-8').splitlines()
    except UnicodeDecodeError: return b.decode('cp1251', 'replace').splitlines()
pairs = [('10REIG', R+r'\10REIG.D', R+r'\spec_export\10REIG.D')] + [
        (n, R+rf'\{n}.D', R+rf'\spec_export\2_logic\{n}.D') for n in ('10CAT','10FIRTHA','10GOHAR','10HEDRON','10MAGDR')]
for n, a, b in pairs:
    A, B = rd(a), rd(b)
    d = list(difflib.unified_diff(A, B, 'корень', 'spec_export', n=0, lineterm=''))
    print(f"=== {n}: строк {len(A)} / {len(B)}, различающихся строк в diff: {len(d)}")
    for l in d[:14]: print("   ", l[:160])
