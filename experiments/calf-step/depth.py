"""Takes what calf.py needs out of the 4.1 GB archive over the net, by ranges: the lunge files, the tag-on files, the dive tables and the logs of the two tags as they are,
and of the two big movement files (115 MB) only the depth.   python3 depth.py FOLDER   (stores 3 MB; needs numpy)"""
import numpy as np
import os, re, struct, sys, time, urllib.request, zlib
def rng(u,a,b):
    r=urllib.request.Request(u,headers={'User-Agent':'research-client','Range':f'bytes={a}-{b}'})
    with urllib.request.urlopen(r,timeout=90) as f:
        if f.status!=206: raise SystemExit('no range support %s'%f.status)
        return f.read()
def listing(u,size):
    t=rng(u,max(0,size-70000),size-1); i=t.rfind(b'PK\x05\x06')
    n,cs,co=struct.unpack('<HII',t[i+10:i+20]); j=t.rfind(b'PK\x06\x06')
    if j>=0: n,cs,co=struct.unpack('<QQQ',t[j+32:j+56])
    c=rng(u,co,co+cs-1); p=0; out=[]
    while p<len(c) and c[p:p+4]==b'PK\x01\x02':
        m,=struct.unpack('<H',c[p+10:p+12]); csz,usz,nl,el,cl=struct.unpack('<IIHHH',c[p+20:p+34]); off,=struct.unpack('<I',c[p+42:p+46])
        name=c[p+46:p+46+nl].decode('utf8','replace'); e=c[p+46+nl:p+46+nl+el]; q=0
        while q+4<=len(e):
            a,b=struct.unpack('<HH',e[q:q+4])
            if a==1:
                v=list(struct.unpack('<%dQ'%(b//8),e[q+4:q+4+b//8*8]))
                if usz==0xffffffff: usz=v.pop(0)
                if csz==0xffffffff: csz=v.pop(0)
                if off==0xffffffff: off=v.pop(0)
            q+=4+b
        out.append((name,m,csz,usz,off)); p+=46+nl+el+cl
    return out
def grab(u,e,out,want=('p',)):
    h=rng(u,e[4],e[4]+29); nl,el=struct.unpack('<HH',h[26:30]); a=e[4]+30+nl+el
    r=urllib.request.Request(u,headers={'User-Agent':'research-client','Range':f'bytes={a}-{a+e[2]-1}'})
    f=urllib.request.urlopen(r,timeout=120); z=zlib.decompressobj(-15); buf=bytearray(); got={}
    def need(n):
        while len(buf)<n:
            c=f.read(1<<20)
            if not c: return False
            buf.extend(z.decompress(c))
        return True
    need(128); del buf[:128]
    while need(8) and len(got)<len(want):
        t,n=struct.unpack('<II',bytes(buf[:8])); del buf[:8]
        assert t==15,(t,n)
        need(min(n,600)); head=zlib.decompressobj().decompress(bytes(buf[:min(n,600)]),200)
        l=struct.unpack('<HH',head[40:44])
        name=head[44:44+l[1]].decode() if l[1] else head[48:48+struct.unpack('<I',head[44:48])[0]].decode('latin1')
        if name in want:
            need(n); x=zlib.decompress(bytes(buf[:n])); m,k=struct.unpack('<ii',x[32:40])
            q=48 if l[1] else 48+-(-struct.unpack('<I',x[44:48])[0]//8)*8
            ty,nb=struct.unpack('<II',x[q:q+8]); dt={9:'<f8',7:'<f4'}[ty]
            got[name]=np.frombuffer(x[q+8:q+8+nb],dt).copy(); assert len(got[name])==m*k
            del buf[:n]
        else:
            left=n
            while left:
                need(1); c=min(left,len(buf)); del buf[:c]; left-=c
    f.close(); np.savez_compressed(out,p=got['p'].astype('f4'),fs=5)
    print(e[0],len(got['p']),got.get('fs'),flush=True)
def member(u,e):
    h=rng(u,e[4],e[4]+29); nl,el=struct.unpack('<HH',h[26:30]); a=e[4]+30+nl+el; d=rng(u,a,a+e[2]-1)
    return zlib.decompress(d,-15) if e[1]==8 else d
if __name__=='__main__':
    u,size,out='https://zenodo.org/api/records/7947104/files/raw_friedlaender_whales.zip/content',4108643772,sys.argv[1]
    os.makedirs(os.path.join(out,'depth'),exist_ok=True)
    for e in listing(u,size):
        b=os.path.basename(e[0]); big=re.search(r'whales/mn10_139[ab]/mn10_139[ab]prh.mat$',e[0])
        small=re.search(r'whales/mn[^/]*/mn.._...[a-z]_(lunges|tagon).mat$|whales/annotations/DiveInfo-mn.*csv$|whales/mn10_139[ab]/mn139[ab]log.txt$',e[0])
        o=os.path.join(out,'depth',b[:9]+'.npz') if big else os.path.join(out,b)
        for k in range(8):
            if not (big or small) or os.path.exists(o): break
            time.sleep(1+20*k)  # the archive answers 'too many requests' when asked fast
            try: grab(u,e,o) if big else open(o,'wb').write(member(u,e))
            except Exception as x: print('again',b,repr(x)[:120],flush=True)
