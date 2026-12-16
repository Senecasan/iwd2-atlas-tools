import struct,sys
p=sys.argv[1]; out=open(sys.argv[2],"w",encoding="utf8")
d=open(p,"rb").read()
sig,ver,lang,cnt,off=struct.unpack_from("<4s4sHII",d,0)
out.write(f"sig={sig} ver={ver} lang={lang} count={cnt} data_off={off} size={len(d)}\n")
out.write(f"ожидаемый размер заголовка+индекса: {18+26*cnt}; данные: {len(d)-off}\n\n")
def ent(i):
    fl,snd,vol,pit,o,l=struct.unpack_from("<H8sIIII",d,18+26*i)
    return fl,o,l
tot=0
rows=[]
for i in range(max(0,cnt-150),cnt):
    fl,o,l=ent(i)
    t=d[off+o:off+o+l]
    try: s=t.decode("cp1251")
    except: s=t.decode("latin1")
    rows.append((i,l,s.replace("\n"," ")[:90]))
for i,l,s in rows: out.write(f"{i}\t{l}\t{s}\n")
print("готово")
