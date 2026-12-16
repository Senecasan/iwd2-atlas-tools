import os,re,struct,sys,collections
g=sys.argv[1]; ov=os.path.join(g,"override"); out=open(sys.argv[2],"w",encoding="utf8")
COUNT=47938; LO=47911; HI=47937
out.write("== A. SPL/ITM: strref в полях имя/описание (@8,@12,@80,@84) ==\n")
ours=collections.defaultdict(list); inval=collections.Counter(); ex=[]
for f in sorted(os.listdir(ov)):
    e=f.lower().rsplit(".",1)[-1]
    if e not in ("spl","itm"): continue
    d=open(os.path.join(ov,f),"rb").read(96)
    if len(d)<88 or d[:4] not in (b"SPL ",b"ITM "): continue
    for off in (8,12,80,84):
        v=struct.unpack_from("<I",d,off)[0]
        if v==0xFFFFFFFF or v==0: continue
        if LO<=v<=HI: ours[v].append(f"{f}@{off}")
        elif v>=COUNT:
            inval[f[-3:].upper()]+=1
            if len(ex)<25: ex.append(f"{f}@{off}={v}")
for v in sorted(ours): out.write(f"{v}: {len(ours[v])}  {' '.join(ours[v][:8])}\n")
out.write(f"невалидные (>= {COUNT}): {dict(inval)}\n  примеры: {' '.join(ex)}\n")
out.write("\n== B. ASCII-десятичные ссылки 47911..47937 в DLG/BCS ==\n")
pat=re.compile(rb"(?<![0-9])(479(?:1[1-9]|2[0-9]|3[0-7]))(?![0-9])")
res=collections.defaultdict(collections.Counter)
for f in sorted(os.listdir(ov)):
    if not f.lower().endswith((".dlg",".bcs")): continue
    d=open(os.path.join(ov,f),"rb").read()
    for m in pat.finditer(d): res[int(m.group(1))][f]+=1
for v in range(LO,HI+1):
    c=res.get(v,{})
    out.write(f"{v}: {sum(c.values())}  {' '.join(f'{k}x{n}' for k,n in list(c.items())[:6])}\n")
print("готово")
