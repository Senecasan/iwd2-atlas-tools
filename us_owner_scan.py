import os,sys,datetime,collections
g=sys.argv[1]; ov=os.path.join(g,"override"); out=open(sys.argv[2],"w",encoding="utf8")
rows=[]
for f in os.listdir(ov):
    p=os.path.join(ov,f)
    if os.path.isfile(p):
        rows.append((f,datetime.datetime.fromtimestamp(os.path.getmtime(p)),os.path.getsize(p)))
out.write(f"файлов в override: {len(rows)}\n\n== по дням (дата: файлов; примеры) ==\n")
d=collections.defaultdict(list)
for f,t,s in rows: d[t.date()].append(f)
for k in sorted(d):
    ex=" ".join(sorted(d[k])[:4])
    out.write(f"{k:%d.%m.%Y}: {len(d[k])}  [{ex}]\n")
out.write("\n== 19.07.2026 по часам:минутам (топ-20 минут) ==\n")
m=collections.Counter(t.strftime("%d.%m.%Y %H:%M") for f,t,s in rows if t.date()==datetime.date(2026,7,19))
for k,v in m.most_common(20): out.write(f"{k}: {v}\n")
base=[f for f,t,s in rows if t.date()==datetime.date(2026,7,19) and datetime.time(9,30)<=t.time()<=datetime.time(10,0)]
out.write(f"\nкластер 19.07.2026 09:30-10:00: {len(base)} файлов\n")
ext=collections.Counter(os.path.splitext(f)[1].upper() for f in base)
out.write("по расширениям: "+", ".join(f"{k or '-'}:{v}" for k,v in ext.most_common())+"\n")
rest=[(f,t) for f,t,s in rows if f not in set(base)]
out.write(f"вне кластера: {len(rest)}\n")
ext2=collections.Counter(os.path.splitext(f)[1].upper() for f,t in rest)
out.write("по расширениям: "+", ".join(f"{k or '-'}:{v}" for k,v in ext2.most_common())+"\n")
for n in ("chitin.key","dialog.tlk","dialogf.tlk","WeiDU.log"):
    p=os.path.join(g,n)
    if os.path.exists(p): out.write(f"{n}: {datetime.datetime.fromtimestamp(os.path.getmtime(p)):%d.%m.%Y %H:%M:%S} {os.path.getsize(p)}\n")
print("готово")
