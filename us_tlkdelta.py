import os,re,sys,glob
g=sys.argv[1]; out=open(sys.argv[2],"w",encoding="utf8")
rows=[]
for d in sorted(glob.glob(os.path.join(g,"us_*"))):
    if not os.path.isdir(d): continue
    n=0; b=0; files=[]
    for root,_,fs in os.walk(d):
        for f in fs:
            if f.lower().endswith(".tra") and "russian" in root.lower():
                raw=open(os.path.join(root,f),"rb").read()
                try: t=raw.decode("utf-8")
                except: t=raw.decode("cp1251","replace")
                for m in re.finditer(r"@(\d+)\s*=\s*~(.*?)~",t,re.S):
                    n+=1; b+=len(m.group(2).encode("cp1251","replace"))
                files.append(f)
    rows.append((os.path.basename(d),n,b,26*n+b,",".join(files)))
tot=0
for name,n,b,s,fl in rows:
    out.write(f"{name}: строк {n}, текст {b} б (cp1251), строк*26+текст = {s}  [{fl}]\n"); tot+=s
out.write(f"\nС: {tot}\nцель (7773979-7769933): 4046\n")
print("готово")
