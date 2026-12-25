"""Read an R data file (.rda, XDR) as plain data. Nothing in the file is run:
functions, environments and language objects are walked over and dropped."""
import bz2, gzip, lzma, struct, numpy as np

class Reader:
    def __init__(s, f):
        s.f = f; s.refs = []
    def rd(s, n):
        b = s.f.read(n)
        if len(b) != n: raise EOFError
        return b
    def i(s): return struct.unpack('>i', s.rd(4))[0]
    def n(s):
        k = s.i()
        return k if k >= 0 else (s.i() << 32) + s.i()
    def chars(s):                       # one CHARSXP with its header
        h = s.i()
        if h & 255 == 254: return None
        k = s.i()
        return None if k == -1 else s.rd(k).decode('utf8', 'replace')
    def strings(s, k):                  # codes + levels
        lev = {}; out = np.empty(k, 'i4'); rd = s.f.read; up = struct.Struct('>ii').unpack
        for j in range(k):
            h, m = up(rd(8))
            if h & 255 == 254: raise ValueError('nil string')
            v = None if m == -1 else rd(m)
            c = lev.get(v)
            if c is None: c = lev[v] = len(lev)
            out[j] = c
        L = [None if v is None else v.decode('utf8', 'replace') for v in lev]
        return ('str', out, L)
    def item(s):
        h = s.i(); t = h & 255; obj = h & 256; att = h & 512; tag = h & 1024
        if t in (254, 253, 252, 251, 250, 242, 241, 247, 248): return None
        if t == 255:
            k = h >> 8
            return s.refs[(k or s.i()) - 1]
        if t == 1:
            v = s.chars(); s.refs.append(v); return v
        if t == 249 or t == 250:        # namespace / package reference
            s.i(); k = s.i(); v = [s.chars() for _ in range(k)]; s.refs.append(None); return None
        if t == 4:                      # environment, dropped
            s.i(); s.refs.append(None)
            for _ in range(4): s.item()
            return None
        if t in (2, 3, 5, 6, 239, 240):
            out = {}; first = True; j = 0
            a = s.item() if att else None
            g = s.item() if tag else None
            if t in (239, 240): raise ValueError('attrlang')
            car = s.item(); cdr = s.item()
            out[g if isinstance(g, str) else '_0'] = car
            if isinstance(cdr, dict):
                for k, v in cdr.items(): out[k if k not in out else k + "'"] = v
            return out
        if t == 238:                    # ALTREP
            info = s.item(); state = s.item(); attr = s.item(); return ('alt', info, state)
        if t == 9: s.f.seek(-4, 1); return s.chars()
        if t in (10, 13): v = np.frombuffer(s.rd(4 * (k := s.n())), '>i4').astype('i4')
        elif t == 14: v = np.frombuffer(s.rd(8 * s.n()), '>f8').astype('f8')
        elif t == 24: v = s.rd(s.n())
        elif t == 16: v = s.strings(s.n())
        elif t in (19, 20): v = [s.item() for _ in range(s.n())]
        elif t in (7, 8): return s.rd(s.i())
        elif t in (22, 23): s.refs.append(None); s.item(); s.item(); v = None
        elif t == 25: v = None
        else: raise ValueError('type %d' % t)
        if att:
            a = s.item() or {}
            nm = a.get('names')
            if isinstance(v, list) and nm: return {names(nm)[j] + ('' if names(nm).count(names(nm)[j]) == 1 else '#%d' % j): x for j, x in enumerate(v)}
            if 'levels' in a and not isinstance(v, (list, tuple)):
                L = names(a['levels']); return ('str', np.where(v < 0, len(L), v - 1), L + [None])
        return v

def names(x): return [x[2][c] for c in x[1]] if isinstance(x, tuple) and x[0] == 'str' else [str(q) for q in x]

def load(path):
    b = open(path, 'rb').read(6)
    f = {b'BZh': bz2, b'\x1f\x8b\x08': gzip, b'\xfd7z': lzma}.get(b[:3])
    f = f.open(path, 'rb') if f else open(path, 'rb')
    if f.read(5) not in (b'RDX2\n', b'RDX3\n') or f.read(2) != b'X\n': raise ValueError('not an XDR .rda')
    r = Reader(f); ver = r.i(); r.i(); r.i()
    if ver == 3: r.rd(r.i())
    return r.item()
