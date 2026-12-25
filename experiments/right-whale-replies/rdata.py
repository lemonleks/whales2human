"""Minimal reader of R's XDR save format: numbers, strings, lists, attributes. Evaluates nothing."""
import gzip, bz2, lzma, struct
import numpy as np
NAMES={253:None,254:None,242:None}
class R:
    def __init__(s,b): s.b=b; s.p=0; s.refs=[]
    def i(s): v=struct.unpack_from('>i',s.b,s.p)[0]; s.p+=4; return v
    def raw(s,n): v=s.b[s.p:s.p+n]; s.p+=n; return v
    def length(s):
        n=s.i()
        if n==-1: hi=s.i(); lo=s.i(); n=(hi<<32)+lo
        return n
    def attrs(s): return s.pairs()
    def pairs(s):
        x=s.item(); return x if isinstance(x,dict) else {}
    def item(s):
        f=s.i(); t=f&255; hasattr_=bool(f&512); hastag=bool(f&1024)
        if t in (254,242,241,251,252,253): return None
        if t==255:
            k=f>>8
            if k==0: k=s.i()
            return s.refs[k-1]
        if t==1: v=s.item(); s.refs.append(v); return v
        if t==9:
            n=s.i(); return None if n==-1 else s.raw(n).decode('utf8','replace')
        if t==2:
            out={}; k=0
            while True:
                if hasattr_: s.item()
                tag=s.item() if hastag else k
                out[tag]=s.item(); k+=1
                f=s.i(); t=f&255; hasattr_=bool(f&512); hastag=bool(f&1024)
                if t==254: return out
                if t!=2: raise ValueError('pairlist tail %d'%t)
        if t in (10,13): n=s.length(); v=np.frombuffer(s.raw(4*n),'>i4').astype(int)
        elif t==14: n=s.length(); v=np.frombuffer(s.raw(8*n),'>f8').astype(float)
        elif t in (16,): n=s.length(); v=[s.item() for _ in range(n)]
        elif t in (19,20): n=s.length(); v=[s.item() for _ in range(n)]
        elif t==22: s.refs.append('extptr'); s.item(); s.item(); v=None
        elif t==238:
            info=s.item(); state=s.item(); at=s.item()
            cls=info[0]
            if cls=='compact_intseq': n,a,d=state; return np.arange(int(n))*int(d)+int(a)
            if cls=='compact_realseq': n,a,d=state; return np.arange(int(n))*d+a
            if cls.startswith('wrap'): return state[0] if isinstance(state,(list,dict)) else state
            if cls=='deferred_string': return [repr(z) for z in state[0]]
            raise ValueError(cls)
        else: raise ValueError('type %d at %d'%(t,s.p))
        if hasattr_:
            a=s.attrs()
            if isinstance(v,list) and 'names' in a: v=dict(zip(a['names'],v)); 
            elif 'dim' in a: v=np.reshape(v,tuple(a['dim'])[::-1]).T
            elif 'levels' in a: v=[a['levels'][q-1] if q>0 else None for q in v]
        return v
def load(path):
    b=open(path,'rb').read()
    b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else bz2.decompress(b) if b[:3]==b'BZh' else lzma.decompress(b) if b[:6]==b'\xfd7zXZ\x00' else b
    assert b[:7] in (b'RDX2\nX\n',b'RDX3\nX\n'),b[:10]
    r=R(b[7:]); v=r.i(); r.i(); r.i()
    if v==3: r.raw(r.i())
    return r.item()
