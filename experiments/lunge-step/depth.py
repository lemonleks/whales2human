"""Reads the 6 GB archive of tag records over the net, keeps only depth (p) and the start of the clock, writes one small file per tag.
python3 depth.py FOLDER   (FOLDER/depth is made; nothing else of the archive is stored; needs numpy)"""
import numpy as np
import os, re, struct, sys, urllib.request, zlib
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
def grab(u,e,out,want=('p','DN')):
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
    f.close(); np.savez_compressed(out,p=got['p'].astype('f4'),t0=got['DN'][0],dn_end=got['DN'][-1],maxstep=np.max(np.diff(got['DN']))*86400,n=len(got['DN']))
    print(e[0],len(got['p']),'step max s %.2f'%(np.max(np.diff(got['DN']))*86400),flush=True)
if __name__=='__main__':
    u,size,pat,out='https://stacks.stanford.edu/file/druid:pm378wm1385/Antarcticprhfiles.zip',6053778632,'bb(1803|1902|1903)',os.path.join(sys.argv[1],'depth'); os.makedirs(out,exist_ok=True)
    for e in listing(u,size):
        if re.search(pat,e[0]) and e[0].endswith('.mat'):
            o=os.path.join(out,os.path.basename(e[0]).split(' ')[0]+'.npz')
            if not os.path.exists(o):
                try: grab(u,e,o)
                except Exception as x: print('ERR',e[0],repr(x)[:200],flush=True)
