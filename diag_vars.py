# py diag_vars.py — показывает «двойники» имён переменных в исходных .D (repr, слой, строка)
import os, re
RAW = r'C:\Games\IWD2_Atlas_Raw'
CASES = {'12NOLAN': ['12Heard_Heal', '12Heard_Heal_2'], '20RIKI': ['SH_Purify_Pool'], '52SERSA': ['52Svaltid_Sersa'], '11DEIRD': ['31BugGut_Dead']}
for dlg, names in CASES.items():
    for root, _, fs in os.walk(RAW):
        for fn in fs:
            if fn.upper() != dlg + '.D':
                continue
            p = os.path.join(root, fn)
            b = open(p, 'rb').read()
            t = b.decode('cp1251', 'replace')
            src = re.search(r'^//\s*source\s*:\s*(.+)$', t[:1500], re.M)
            print(f"== {p}  [{src.group(1).strip() if src else '?'}]")
            for n in names:
                for ln, line in enumerate(t.split('\n'), 1):
                    for m in re.finditer(r'"([^"]*' + re.escape(n.split('_')[0]) + r'[^"]*)"', line, re.I):
                        v = m.group(1)
                        if re.sub(r'[\x00-\x1f\s]', '', v).lower().startswith(n.lower()[:len(n)]) and re.sub(r'[\x00-\x1f\s]', '', v).lower() == n.lower():
                            print(f"  {ln}: {v!r}")
