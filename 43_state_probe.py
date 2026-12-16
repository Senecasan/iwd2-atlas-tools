"""Диагностика состояний диалога в atlas.db (только чтение).
py 43_state_probe.py ..\\atlas.db 10GOHAR:15 10GUTHE:21
Печатает строку dlg_states, входящие переходы (любой тип) и исходящие переходы."""
import sqlite3, sys

def main():
    con = sqlite3.connect("file:%s?mode=ro" % sys.argv[1], uri=True)
    for arg in sys.argv[2:]:
        dlg, st = arg.split(":")
        print("=" * 70); print("%s s%s" % (dlg, st))
        for r in con.execute("select weight,trigger,from_refs,say_strref,substr(text,1,120) from dlg_states where upper(dlg)=upper(?) and cast(state as text)=?", (dlg, st)):
            print("  state: weight=%r trigger=%r from_refs=%r strref=%s text=%s" % r)
        print("  incoming:")
        n = 0
        for r in con.execute("select dlg,state,idx,target_type,target_dlg,substr(cond,1,80) from dlg_transitions where cast(target_state as text)=? and upper(coalesce(nullif(target_dlg,''),dlg))=upper(?)", (st, dlg)):
            print("    from %s s%s.%s type=%s target_dlg=%r cond=%r" % r); n += 1
        if not n: print("    (нет)")
        print("  outgoing:")
        for r in con.execute("select idx,target_type,target_dlg,target_state,substr(cond,1,60),substr(action,1,60) from dlg_transitions where upper(dlg)=upper(?) and cast(state as text)=? order by cast(idx as int)", (dlg, st)):
            print("    .%s -> %s %s s%s cond=%r action=%r" % r)

if __name__ == "__main__":
    main()
