# -*- coding: utf-8 -*-
"""
19_parse_dlg_deep.py — разбор .D (экспорт Near Infinity, формат WeiDU BEGIN) без регулярных «склеек».

Что делает (структура подтверждена образцами 41XHAAN.D и 60MADAE.D [F]):
  * токенизатор: строки ~...~ (многострочные), блок-комментарии /*...*/ (в них текст реплик и [ЗВУК]),
    строчные // (в них 'from:' у состояния), числа, #strref, слова;
  * состояние:  IF [WEIGHT #n [/*..*/]] ~триггер~ THEN BEGIN n // from: ...
                SAY #strref /* ~текст~ [ЗВУК] */
  * переход:    IF ~условие~ THEN [REPLY #strref /*..*/] [DO ~действия~]
                [JOURNAL|SOLVED_JOURNAL|UNSOLVED_JOURNAL #strref /*..*/]  GOTO n | EXTERN ~DLG~ n | EXIT
  * кодировка файла: строгий UTF-8, при ошибке cp1251 (в корпусе встречаются оба варианта [F]);
  * слой: из заголовка '// source :' (override/bif) [F: заголовок есть; правило определения слоя — H].

Выход (обратно совместим с 13/15/20):
  reports/dlg_deep_report.json   {RESREF: [ {state, npc_text, npc_strref, trigger, weight, from,
                                             replies:[{condition, player_text, reply_strref, action, goto,
                                                       target:{type,dlg,state}, journal:{kind,strref,text}|null}]} ]}
  reports/dlg_deep_meta.json     {RESREF: {layer, source, encoding, states, transitions, replies, journals,
                                           vars:{имя:{scope, reads:[...], writes:[...]}}, warnings:[...]}}

Контроль (ref_dialogues.md): состояний 6914, переходов 18862, реплик 16494, записей журнала 1959 [F].
Запуск:  py 19_parse_dlg_deep.py [RAW_DIR] [REPORTS_DIR]
"""
import os, re, sys, json, hashlib

RAW_DIR = sys.argv[1] if len(sys.argv) > 1 else r"C:\Games\IWD2_Atlas_Raw"
REPORTS = sys.argv[2] if len(sys.argv) > 2 else r"C:\Games\IWD2_Atlas_Tools\reports"
EXPECT = {"states": 6914, "transitions": 18862, "replies": 16494, "journals": 1959}

TOKEN = re.compile(r'''
  (?P<ws>\s+)
 |(?P<lc>//[^\n]*)
 |(?P<bc>/\*.*?\*/)
 |(?P<str>~[^~]*~|"[^"]*"|%[^%]*%)
 |(?P<ref>\#-?\d+)
 |(?P<num>-?\d+)
 |(?P<word>[A-Za-z_][A-Za-z_0-9]*)
 |(?P<other>.)
''', re.X | re.S)

# имена функций для классификации доступа к переменным (список функций — [H], имя функции сохраняется в данных)
WRITE_RE = re.compile(r'\b(SetGlobal|IncrementGlobal|IncrementGlobalOnce|SetGlobalTimer|SetGlobalTimerOnce|SetGlobalTimerRandom|SetGlobalRandom|BitGlobal|ChangeGlobal)\(\s*"([^"]*)"\s*,\s*"([^"]*)"', re.I)
READ_RE = re.compile(r'\b(Global|GlobalGT|GlobalLT|GlobalTimerExpired|GlobalTimerNotExpired|GlobalTimerExpired|BitCheck|BitCheckExact|GlobalAND|GlobalOR|GlobalBAND|GlobalBOR)\(\s*"([^"]*)"\s*,\s*"([^"]*)"', re.I)


class ParseError(Exception):
    pass


def read_text(path):
    b = open(path, 'rb').read()
    if b.startswith(b'\xef\xbb\xbf'):
        b = b[3:]
    try:
        return b.decode('utf-8'), 'utf-8'
    except UnicodeDecodeError:
        return b.decode('cp1251', errors='replace'), 'cp1251'


def tokenize(text):
    out = []
    for m in TOKEN.finditer(text):
        k = m.lastgroup
        if k == 'ws':
            continue
        out.append((k, m.group()))
    return out


def comment_text(bc):
    """/* ~текст~ [ЗВУК] */ -> (текст, звук)"""
    inner = bc[2:-2]
    m = re.search(r'~([^~]*)~', inner, re.S)
    snd = re.search(r'\[([A-Za-z0-9_]+)\]', inner[m.end():] if m else inner)
    return (m.group(1).strip() if m else inner.strip()), (snd.group(1) if snd else "")


def unq(s):
    return s[1:-1]


class P:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self, off=0):
        j = self.i + off
        return self.t[j] if j < len(self.t) else ('eof', '')

    def next(self):
        tok = self.peek()
        self.i += 1
        return tok

    def skip_comments(self):
        while self.peek()[0] in ('lc', 'bc'):
            self.i += 1

    def word(self, w):
        k, v = self.peek()
        return k == 'word' and v.upper() == w

    def expect_word(self, w):
        self.skip_comments()
        k, v = self.next()
        if not (k == 'word' and v.upper() == w):
            raise ParseError(f"ожидалось {w}, найдено {v!r} (токен {self.i})")

    def expect(self, kind):
        self.skip_comments()
        k, v = self.next()
        if k != kind:
            raise ParseError(f"ожидался {kind}, найдено {k}:{v!r} (токен {self.i})")
        return v

    def ref_with_text(self):
        """#strref [/* ~текст~ [ЗВУК] */] -> (strref:int, text, sound)"""
        v = self.expect('ref')
        txt, snd = "", ""
        if self.peek()[0] == 'bc':
            txt, snd = comment_text(self.next()[1])
        return int(v[1:]), txt, snd


def lines_of(s):
    # ВАЖНО: делим только по \n. str.splitlines() режет ещё и по \x0b/\x0c, а в именах переменных 12NOLAN.D есть \x0b [F]
    return "\n".join(l.strip(" \t\r") for l in s.strip().split("\n") if l.strip(" \t\r"))


def parse_transition(p):
    p.expect_word('IF')
    cond = lines_of(unq(p.expect('str')))
    p.expect_word('THEN')
    tr = {'condition': cond, 'player_text': "", 'reply_strref': None, 'action': "", 'goto': "",
          'target': None, 'journal': None}
    while True:
        p.skip_comments()
        k, v = p.peek()
        u = v.upper()
        if k != 'word':
            raise ParseError(f"неожиданный токен в переходе: {k}:{v!r}")
        if u == 'REPLY':
            p.next()
            tr['reply_strref'], tr['player_text'], _ = p.ref_with_text()
        elif u == 'DO':
            p.next()
            tr['action'] = lines_of(unq(p.expect('str')))
        elif u in ('JOURNAL', 'SOLVED_JOURNAL', 'UNSOLVED_JOURNAL'):
            p.next()
            sr, tx, _ = p.ref_with_text()
            tr['journal'] = {'kind': u, 'strref': sr, 'text': tx}
        elif u == 'FLAGS':
            p.next(); p.expect('num')
        elif u == 'GOTO':
            p.next()
            n = p.expect('num')
            tr['goto'] = n
            tr['target'] = {'type': 'goto', 'dlg': "", 'state': int(n)}
            return tr
        elif u == 'EXTERN':
            p.next()
            d = unq(p.expect('str')).strip().upper()
            n = p.expect('num')
            tr['target'] = {'type': 'extern', 'dlg': d, 'state': int(n)}
            return tr
        elif u == 'EXIT':
            p.next()
            tr['target'] = {'type': 'exit', 'dlg': "", 'state': None}
            return tr
        else:
            raise ParseError(f"неизвестное ключевое слово в переходе: {v}")


def parse_state(p):
    p.expect_word('IF')
    weight = None
    p.skip_comments()
    if p.word('WEIGHT'):
        p.next()
        weight = int(p.expect('ref')[1:])
    trig = lines_of(unq(p.expect('str')))
    p.expect_word('THEN')
    p.expect_word('BEGIN')
    sid = int(p.expect('num'))
    frm = ""
    if p.peek()[0] == 'lc':
        frm = p.next()[1][2:].strip()
        frm = re.sub(r'^from:\s*', '', frm)
    p.expect_word('SAY')
    say, say_text, sound = p.ref_with_text()
    while p.peek()[0] in ('ref', 'bc'):      # запасные SAY (женский вариант и т.п.), если встретятся
        p.next()
    st = {'state': str(sid), 'npc_text': say_text, 'npc_strref': say, 'sound': sound,
          'trigger': trig, 'weight': weight, 'from': frm, 'replies': []}
    while True:
        p.skip_comments()
        if p.word('END'):
            p.next()
            return st
        st['replies'].append(parse_transition(p))


def parse_dlg(text):
    p = P(tokenize(text))
    p.skip_comments()
    p.expect_word('BEGIN')
    name = unq(p.expect('str')).strip().upper()
    p.skip_comments()
    if p.peek()[0] == 'num':          # BEGIN ~NAME~ <flags> // non-zero flags may indicate non-pausing dialogue [F: 10CAT, 10FIRTHA ...]
        p.next()
    states = []
    while True:
        p.skip_comments()
        if p.peek()[0] == 'eof':
            break
        states.append(parse_state(p))
    return name, states


def collect_vars(states):
    v = {}
    def add(var, scope, kind, where, fn):
        d = v.setdefault(var, {'scope': scope, 'reads': [], 'writes': [], 'fn': []})
        d[kind].append(where)
        if fn not in d['fn']:
            d['fn'].append(fn)
    for st in states:
        s = st['state']
        for m in READ_RE.finditer(st['trigger']):
            add(m.group(2), m.group(3), 'reads', f"s{s}", m.group(1))
        for i, tr in enumerate(st['replies']):
            for m in READ_RE.finditer(tr['condition']):
                add(m.group(2), m.group(3), 'reads', f"s{s}.{i}", m.group(1))
            for m in WRITE_RE.finditer(tr['action']):
                add(m.group(2), m.group(3), 'writes', f"s{s}.{i}", m.group(1))
    return v


def layer_of(path):
    head = open(path, 'rb').read(1500).decode('latin-1')
    m = re.search(r'^//\s*source\s*:\s*(.+)$', head, re.M)
    if not m:
        return '?'
    return 'override' if 'override' in m.group(1).lower() else 'bif'


def main():
    # Несколько копий одного .D (корень RAW_DIR, spec_export, spec_export\2_logic ...):
    # приоритет слоя как в игре: override перекрывает BIF; внутри слоя побеждает последний найденный.
    cands = {}
    for root, _, fs in os.walk(RAW_DIR):
        for fn in fs:
            if not fn.upper().endswith('.D'):
                continue
            path = os.path.join(root, fn)
            h = hashlib.md5(open(path, 'rb').read()).hexdigest()
            cands.setdefault(fn[:-2].upper(), []).append((path, h, layer_of(path), os.path.getmtime(path)))
    files, n_dup, diff_list = {}, 0, []
    for key, lst in cands.items():
        n_dup += len(lst) - 1
        best = [x for x in lst if x[2] == 'override'] or lst
        chosen = max(enumerate(best), key=lambda t: (t[1][3], t[0]))[1]   # внутри слоя — новейший по mtime [H: свежий экспорт = актуальный]
        last = lst[-1]
        if len({x[1] for x in lst}) > 1:
            diff_list.append((key, lst, chosen, last))
        files[key] = (chosen[0], chosen[1], last[0])
    print(f"Файлов .D: {len(files)}; лишних копий: {n_dup}; ключей с РАЗНЫМ содержимым копий: {len(diff_list)}")
    for key, lst, chosen, last in diff_list:
        import time
        fmt = lambda t: time.strftime('%Y-%m-%d %H:%M', time.localtime(t))
        print(f"  {key}: выбрана [{chosen[2]}] {chosen[0]} ({fmt(chosen[3])})")
        for x in lst:
            if x[0] != chosen[0]:
                print(f"       не выбрана [{x[2]}] {x[0]} ({fmt(x[3])})")

    report, meta, fails = {}, {}, []
    tot = {"states": 0, "transitions": 0, "replies": 0, "journals": 0}
    for key, (path, _, _lf) in sorted(files.items()):
        try:
            text, enc = read_text(path)
            name, states = parse_dlg(text)
        except Exception as e:
            fails.append((key, str(e)))
            continue
        warn = []
        if name != key:
            warn.append(f"имя в BEGIN ({name}) != имени файла")
        srcm = re.search(r'^//\s*source\s*:\s*(.+)$', text, re.M)
        source = srcm.group(1).strip() if srcm else ""
        layer = 'override' if 'override' in source.lower() else ('bif' if source else '?')
        trs = sum(len(s['replies']) for s in states)
        reps = sum(1 for s in states for t in s['replies'] if t['reply_strref'] is not None)
        jn = sum(1 for s in states for t in s['replies'] if t['journal'])
        report[key] = states
        meta[key] = {'layer': layer, 'source': source, 'encoding': enc, 'states': len(states),
                     'transitions': trs, 'replies': reps, 'journals': jn,
                     'vars': collect_vars(states), 'warnings': warn}
        tot["states"] += len(states); tot["transitions"] += trs; tot["replies"] += reps; tot["journals"] += jn

    # контроль: пересчёт по старому правилу «последний найденный», чтобы сверка с ref_dialogues.md оставалась честной
    tot_old = dict(tot)
    for key, lst, chosen, last in diff_list:
        if chosen[0] == last[0] or key not in meta:
            continue
        try:
            _, st2 = parse_dlg(read_text(last[0])[0])
        except Exception:
            continue
        m = meta[key]
        for k, v in (("states", len(st2)), ("transitions", sum(len(x['replies']) for x in st2)),
                     ("replies", sum(1 for x in st2 for t in x['replies'] if t['reply_strref'] is not None)),
                     ("journals", sum(1 for x in st2 for t in x['replies'] if t['journal']))):
            tot_old[k] += v - m[k]
        meta[key]['warnings'].append(f"есть другая копия ({last[0]}); выбрана {chosen[0]} по приоритету слоя")

    os.makedirs(REPORTS, exist_ok=True)
    with open(os.path.join(REPORTS, 'dlg_deep_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    with open(os.path.join(REPORTS, 'dlg_deep_meta.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    print(f"Разобрано диалогов: {len(report)} из {len(files)}; ошибок разбора: {len(fails)}")
    for k, e in fails[:20]:
        print(f"  [!] {k}: {e}")
    enc = {}
    for m in meta.values():
        enc[m['encoding']] = enc.get(m['encoding'], 0) + 1
    lay = {}
    for m in meta.values():
        lay[m['layer']] = lay.get(m['layer'], 0) + 1
    print(f"Кодировки: {enc}; слои: {lay}")
    print("Сверка с контрольными цифрами ref_dialogues.md (пересчёт по старому правилу «последняя копия»):")
    for k in EXPECT:
        mark = "OK  " if tot_old[k] == EXPECT[k] else "РАСХОЖДЕНИЕ"
        print(f"  {mark} {k}: {tot_old[k]} (ожидалось {EXPECT[k]})")
    print("Итого по принятому правилу (override > BIF):  " + ", ".join(f"{k} {tot[k]}" for k in tot))
    nv = len({v for m in meta.values() for v in m['vars']})
    print(f"Уникальных переменных в условиях/действиях: {nv} (в ref_dialogues.md: 1313, но там считались и иные функции [H])")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
