import os,sys,struct
ov=r"C:\Games\Icewind Dale 2 (ReBuild)\override"
out=open(sys.argv[1],"w",encoding="utf-8")
names=set(os.path.splitext(f)[0].upper() for f in os.listdir(ov))
tot=0; with254=0; own=[]; noown=[]; badfmt=0; resmiss=0; resall=0
for f in sorted(os.listdir(ov)):
    if not f.lower().endswith(".itm"): continue
    tot+=1
    d=open(os.path.join(ov,f),"rb").read()
    if len(d)<0x72 or d[:4]!=b"ITM ": badfmt+=1; continue
    eo=struct.unpack_from("<I",d,0x6A)[0]
    n=(len(d)-eo)//48 if eo<=len(d) else 0
    res=[]
    for i in range(n):
        p=eo+i*48
        op=struct.unpack_from("<H",d,p)[0]
        if op==254:
            r=d[p+0x14:p+0x1C].split(b"\0")[0].decode("latin1").upper()
            res.append((i,r))
    if not res: continue
    with254+=1
    base=os.path.splitext(f)[0].upper()
    for i,r in res:
        resall+=1
        if r and r not in names: resmiss+=1
    if any(r==base for i,r in res): own.append(f)
    else: noown.append((f,res))
out.write("ITM total: %d, bad format: %d\n"%(tot,badfmt))
out.write("ITM with opcode 254: %d\n"%with254)
out.write("  with own-name tag: %d\n"%len(own))
out.write("  WITHOUT own-name tag: %d\n"%len(noown))
out.write("254 resources total: %d, of them no file in override with that name: %d\n"%(resall,resmiss))
out.write("\n== WITHOUT own-name tag (all) ==\n")
for f,res in noown:
    out.write("%s : %s\n"%(f," ".join("[%d]%s"%(i,r) for i,r in res)))
out.close()
print("done")
