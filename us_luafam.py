import os,re,sys
g=sys.argv[1]; ov=os.path.join(g,"override")
lua=open(os.path.join(ov,"IEex_WEIDU.LUA"),encoding="latin1").read().upper()
inlua=set(re.findall(r'"(US[A-Z0-9_]{2,6})"',lua))
fam={}
for f in os.listdir(ov):
    s,e=os.path.splitext(f)
    if e.upper()!=".SPL" or not s.upper().startswith("US"): continue
    k=re.sub(r"\d+$","",s.upper()); fam.setdefault(k,[]).append(s.upper())
out=[]
for k in sorted(fam):
    names=sorted(fam[k]); have=[n for n in names if n in inlua]; miss=[n for n in names if n not in inlua]
    if len(names)>=3 and have and miss:
        out.append(f"{k}: файлов {len(names)}, в Lua {len(have)}, нет {len(miss)}: {' '.join(miss)}")
    elif len(names)>=10 and not have:
        out.append(f"{k}: файлов {len(names)}, в Lua 0")
open(sys.argv[2],"w",encoding="utf8").write("\n".join(out)+"\n")
print(len(out),"семейств")
