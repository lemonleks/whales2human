"""T-5051. Refit the free direct example on the 251-pair sensitivity."""
from copy import copy
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json
import sys


def panels(root, adapters):
    sys.path.insert(0,str(adapters))
    sys.path.insert(0,str(root/'experiments/focal-radius'))
    import cap, sample
    cap.B,cap.Q = sample.B,sample.Q
    base,old = sample.selected(root)
    for name,m,pool,focal in cap.get(root):
        if name not in ('sum','s01'):
            continue
        pairs = cap.alternative(root,name,m,pool)
        assert len(pairs)==251 and len(focal)==16 and old==focal
        assert sum(k[0] in focal for k,x,y in pairs)==71
        assert sum(k[::2]==(2164,2452) for k,x,y in pairs)==15
        p = copy(base)
        p.marks = [((x,a,i),(y,b,j)) for (a,i,b,j),x,y in pairs]
        for k in (0,1):
            assert all(op(m[k][0] for m in base.marks)==op(m[k][0] for m in p.marks)
                       for op in (min,max))
        yield name,p,focal


def main(root,adapters,archive,refit=False):
    items = list(panels(root,adapters))
    assert [s for s,p,f in items]==['sum','s01']
    import verify
    if refit:
        import search
        _,p,focal = items[0]
        w = search.propose(p,focal,echo=False,h=250,tcut=29132,delta=499)
        with archive.open('x') as file:
            file.write(json.dumps(w,separators=(',',':'))+'\n')
    w = json.loads(archive.read_text())
    print('controls sha256',sha256(archive.read_bytes()).hexdigest())
    assert w['echo'] is False
    for name,p,focal in items:
        print(name)
        radius = verify.verify(p,focal,w)
        print('radius m at most 3.128591',radius<=F('3128.591'))
        if not refit:
            assert radius<=F('3128.591')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(*(Path(x) for x in sys.argv[1:4]),refit=sys.argv[4:]==['--refit'])
