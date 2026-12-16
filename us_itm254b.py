import os,sys,struct
ov=r"C:\Games\Icewind Dale 2 (ReBuild)\override"
names=set(os.path.splitext(f)[0].upper() for f in os.listdir(ov))
out=open(sys.argv[1],"w",encoding="utf-8")
cnt=0
for f in sorted(os.listdir(ov)):
    if not f.lower().endswith(".itm"): continue
    d=open(os.path.join(ov,f),"rb").read()
    if len(d)<0x72 or d[:4]!=b"ITM ": continue
    eo=struct.unpack_from("<I",d,0x6A)[0]
    n=(len(d)-eo)//48 if eo<=len(d) else 0
    for i in range(n):
        p=eo+i*48
        if struct.unpack_from("<H",d,p)[0]==254:
            r=d[p+0x14:p+0x1C].split(b"\0")[0].decode("latin1").upper()
            if r and r not in names:
                cnt+=1; out.write("%s [%d] %s\n"%(f,i,r))
out.write("total missing: %d\n"%cnt)
out.close(); print("done")
