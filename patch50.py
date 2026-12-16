p = "50_build_links.py"
e = dict(encoding="utf-8", errors="surrogateescape", newline="")
s = open(p, **e).read()
anchor = 'print("link_dlg_journal:", dst.execute("select count(*) from link_dlg_journal").fetchone()[0])'
assert s.count(anchor) == 1, "anchor not unique"
nl = "\r\n" if "\r\n" in s else "\n"
lines = [
    "# 3b. AddJournalEntry from D actions [US tools fix 2026-12-06]",
    "import re as _re",
    "_aj = _re.compile(r'AddJournalEntry\\(\\s*#?(\\d+)', _re.I)",
    "n_aj = 0",
    "for _dlg, _st, _ix, _act in src.execute(\"select dlg,state,idx,action from dlg_transitions where action like '%AddJournalEntry%'\"):",
    "    for _m in _aj.finditer(_act or ''):",
    "        dst.execute('insert into link_dlg_journal values(?,?,?,?,?)', (_dlg, str(_st), str(_ix), 'ADDJOURNALENTRY', _m.group(1)))",
    "        n_aj += 1",
    "dst.commit()",
    "print('link_dlg_journal AddJournalEntry rows:', n_aj)",
]
open(p, "w", **e).write(s.replace(anchor, nl.join(lines) + nl + anchor))
print("patched")