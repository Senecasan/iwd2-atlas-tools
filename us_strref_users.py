import os,struct,sys,collections
g=sys.argv[1]; ov=os.path.join(g,"override"); out=open(sys.argv[2],"w",encoding="utf8")
want=set(range(47911,47938)); hits=collections.defaultdict(list)
for f in sorted(os.listdir(ov)):
    if not f.lower().endswith((".dlg",".itm",".spl",".cre",".bcs",".2da")): continue
    d=open(os.path.join(ov,f),"rb").read()
    for i in range(0,len(d)-3):
        v=struct.unpack_from("<I",d,i)[0]
        if v in want: hits[v].append(f"{f}@{i}")
for s in sorted(want):
    h=hits.get(s,[])
    out.write(f"{s}: {len(h)}  {' '.join(h[:6])}\n")
print("готово")
