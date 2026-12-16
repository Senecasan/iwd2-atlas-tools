import csv
D = r"C:\Games\IWD2_Atlas_Tools\scripts"
def load(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return {(r["dlg"], r["kind"], r["state"], r["idx"]) for r in csv.DictReader(f, delimiter=";")}
for sub in ("val", "val_auto", "val_base"):
    old = load(D + r"\out_run_backup_20261206" + "\\" + sub + r"\val_dlg_findings.csv")
    new = load(D + r"\out_run" + "\\" + sub + r"\val_dlg_findings.csv")
    print("==", sub, "| было", len(old), "стало", len(new))
    print("исчезли:", sorted(old - new))
    print("появились:", sorted(new - old))