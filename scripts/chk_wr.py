import os, re, sqlite3
R = r"C:\Games\IWD2_Atlas_Raw"
L = r"C:\Games\IWD2_Atlas_Tools\atlas_links.db"
names = """53CARYNA_DEAD CHUMBRA_DEAD ORC_CHIEF_DEAD GREASED_FLOOR FATIGUETIMER US_WISH_MINION IEEX_PICK_POCKET_FAILED
ME_WHIRLWIND_ATTACK MAKEVULNERABLE ME_FEINT ME_KNOCKDOWN SPELL_LIST_1_INDEX IM_SPEAKER COMMANDTIMER HUNGERTIMER ME_GRAPPLE
AR6051_KILL_INHATRI KILL_AR6051 AR5300_KILL_NEW AR6051_KILL_FIREANDACID AR6051_KILL_ASHRA AR5300_KILL_AR5300
AR6051_KILL_RITUAL AR6051_KILL_HEARTLESSDEAD AR6051_KILL_ARCHERS THIRDWAVE SECONDWAVE FIRSTWAVE AR6001_HIDE_CHULT_PORTAL
USIWGIVEXP US_THIS_PREVENTS_THE_EMMA_HEALING_EXPLOIT EX_GLOBEF1 IWD2_BONUS_PACK USTRUGCL US_PERSUASION_OPTIONS_INSTALLED
US_THIS_PREVENTS_THE_EMMA_HEALING_TRICK US_EGENIA_FULL LIMHALOWHP TARGOS_PHASE CHAPTER 53LAB_SA GOBLIN_ATTACK
SW_VILLAGERS_FREED AIRSHIP_LANDED VUNARG_LEAVING 41EMBRACINGRITUAL SH_FIRSTHALF_FINALBATTLE_OVER 52VEN_LEAVES
6051_OJAIHA_BUSY 41WESTERNPASSDONE 41FAKEALTARDESTROYED SHAENGARNE_VILLAGERS_DEAD""".split()
low = [n.lower() for n in names]
ext = (".d", ".baf", ".2da", ".tra", ".lua", ".tp2", ".tph", ".tpa", ".tpp", ".txt", ".ids", ".ini", ".csv")
hits = {n: [] for n in low}
for root, _, fs in os.walk(R):
    for f in fs:
        if not f.lower().endswith(ext): continue
        p = os.path.join(root, f)
        try:
            if os.path.getsize(p) > 8_000_000: continue
            lines = open(p, encoding="cp1251", errors="replace").read().splitlines()
        except Exception:
            continue
        for i, s in enumerate(lines):
            sl = s.lower()
            for n in low:
                if n in sl and len(hits[n]) < 5:
                    hits[n].append((os.path.relpath(p, R), i + 1, s.strip()[:140]))
for n in low:
    print("==", n.upper(), len(hits[n]))
    for h in hits[n]: print("  ", *h)
print("== link_cre death vars")
db = sqlite3.connect(L)
for r in db.execute("select resref,death1,death2,death3 from link_cre"):
    v = " ".join(x.lower() for x in r[1:] if x)
    for n in low:
        base = n[:-5] if n.endswith("_dead") else n
        if any(t in (n, base) for t in v.split()):
            print(r)