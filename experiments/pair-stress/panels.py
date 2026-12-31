"""T-5051 input adapter. Place the pinned T-5049 transport.py in the private input directory."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy

DIGEST = 'f14d788b23b0e2856c5020dc9c7b3a7f82fa0acc495e55fed3a2c89038af64eb'


def get(root):
    script = Path(root)/'transport.py'
    if sha256(script.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('T-5049 selector differs')
    selector = runpy.run_path(str(script))
    for name,mode,_,_,rows,hist,sets in selector['panels'](Path(root),controls=False):
        first,second = sets
        if name=='original':
            reference,base = first[0],second[0]
            assert len(reference)==156 and len(base)==226
            origin = selector['lineage'](base,hist)
            yield 'first', reference,first[1],{k[0] for k,_,_ in reference if Fraction(rows[k[0]]['Focal'])==1}
        assert mode=='rebuilt' and first[0]==reference
        m,pool,_ = second
        here = selector['lineage'](m,hist)
        matched,collisions = selector['transfer'](base,m,1)
        assert not collisions and len(matched)==226
        assert all(here[j]==origin[i] for i,j in matched.items())
        if name=='clicks':
            clicks,identities = m,here
            assert len(m)==228
        if name in ('sum','s01'):
            tr,c = selector['transfer'](clicks,m,1)
            assert not c and len(m)==237 and len(tr)==228
            assert set(range(237))-set(tr.values())==set(range(13,22))
            assert all(here[j]==identities[i] for i,j in tr.items())
        focal = {a for (a,i,b,j),_,_ in m if Fraction(rows[a]['Focal'])==1}
        assert sum(k[0] in focal for k,_,_ in m)==(70 if name=='original' else 71)
        assert not any(Fraction(rows[k[2]]['Focal'])==1 for k,_,_ in m)
        yield name,m,pool,focal
