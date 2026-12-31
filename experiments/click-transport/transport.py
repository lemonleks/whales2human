"""T-5049. Rebuild row links, then match by two clocks. No downloads."""
import csv
import io
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

PINS = {
    's19a.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    's01.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'tools/coda_pairs.py': '035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494',
    'experiments/s19a-rows/mend.py': 'ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17',
    'experiments/direct-coverage/marks.py': 'f6db19c21ec9ac375b99c65eb696f63c6e78c9cc000e317669c4e2b2ca959fe4',
}
TAGS = ('sw090a', 'sw090b')
SEEDS = ((2092, 2377), (2173, 2460))


def check(root):
    assert __debug__, 'Assertions required'
    for name, digest in PINS.items():
        if sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)


def versions(root):
    """Reproduce the two official clocks. Keep an independent list of parent ordinals."""
    check(root)
    old = (root/'s19a.csv').read_text().splitlines()
    raw = list(csv.DictReader(old))
    cuts = {int(r['line']): list(map(int, r['clicks'].split()))
            for r in csv.DictReader((root/'experiments/s19a-rows/rows.csv').read_text().splitlines())
            if ' ' in r['clicks']}
    mend = run_path(str(root/'experiments/s19a-rows/mend.py'))['main']
    tables = {}
    with TemporaryDirectory() as tmp:
        for name, extra in [('clicks',dict(what='clicks')), ('sum',{}), ('s01',dict(s01=root/'s01.csv'))]:
            out = Path(tmp)/name
            with redirect_stdout(io.StringIO()):
                mend(root/'s19a.csv', out, **extra)
            tables[name] = out.read_text().splitlines()
    for name in ('original','2197','2459','clicks','2452','except2452','sum','s01','order','order01'):
        clock = 's01' if name in ('s01','order01') else 'sum'
        by_time = name.startswith('order')
        main, late, serial = [], [], len(old)
        for i, row in enumerate(raw, 2):
            repair = name not in ('original','2197','2459','2452') or name == str(i)
            split = i in cuts and (name in ('sum','s01','order','order01') or
                    (name=='2452' and i==2452) or (name=='except2452' and i!=2452))
            repair |= split
            items = [(tables[clock if split else 'clicks'] if repair else old)[i-1]]
            for _ in cuts.get(i,[])[1:]:
                if split:
                    items.append(tables[clock][serial])
                serial += 1
            use = [0]
            # Only the positive, printed prefix can enter a parent selection.
            for j in range(1,41):
                d = F(row[f'ICI{j}'] or '0')
                if not repair or d >= F(1,1000):
                    use.append(j)
            start = 0
            for k, item in enumerate(items):
                size = cuts[i][k] if split else len(use)
                (main if by_time or not k else late).append((item,i,use[start:start+size]))
                start += size
        lines = main + late
        data = '\n'.join([old[0]]+[x[0] for x in lines])+'\n'
        if name in tables:
            assert data.splitlines() == tables[name]
        yield name, data, {k:(i,js) for k,(_,i,js) in enumerate(lines,2)}


def choose(rows, links, seed):
    """Recount in exact ms, testing edge uniqueness separately from the neighbour veto."""
    marks = {}
    for k,r in rows.items():
        steps = []
        for i in range(1, int(r['nClicks'])):
            d = F(r.get(f'ICI{i}') or '0')
            if d <= 0:
                break
            steps.append(1000*d)
        marks[k] = list(accumulate(steps, initial=1000*F(r['TsTo'])))
    pool = [sorted((t,k,i) for k,m in marks.items() if rows[k]['Tag']==tag
                   for i,t in enumerate(m)) for tag in TAGS]
    def neighbors(z,seq):
        return seq[bisect_left(seq,(z-1,)):bisect_right(seq,(z+1,float("inf")))]
    def key(k):
        return tuple(rows[k][s] for s in ('Tag','REC','Bout'))
    degree = Counter(k for link in links for k in link)
    stats = Counter()
    out = []
    for a,b in links:
        if (key(a), key(b)) != tuple(map(key,seed)):
            continue
        if max(degree[a],degree[b])!=1:
            stats['shared'] += 1
            continue
        stats['links'] += 1
        x,y = marks[a], marks[b]
        edges = [(i,j) for i,s in enumerate(x) for j,t in enumerate(y)
                 if abs(s-t-x[0]+y[0])<=1]
        for i,j in edges:
            stats['candidates'] += 1
            if sum(u==i or v==j for u,v in edges)>1:
                stats['ambiguous'] += 1
            elif any(k!=line and abs(t-z)<=1 for line,z,seq in
                     ((a,x[i],pool[0]),(b,y[j],pool[1])) for t,k,_ in neighbors(z,seq)):
                stats['masked'] += 1
            else:
                out.append(((a,i,b,j),x[i],y[j]))
    return sorted(out),pool,stats


def transfer(old, new, width):
    index = sorted((c,j,d) for j,(_,c,d) in enumerate(new))
    edges = []
    for i,(_,a,b) in enumerate(old):
        lo = bisect_left(index,(a-width,))
        hi = bisect_right(index,(a+width,float('inf')))
        edges.extend((i,j) for c,j,d in index[lo:hi] if abs(b-d)<=width)
    l,r = [Counter(e[k] for e in edges) for k in (0,1)]
    return {i:j for i,j in edges if l[i]==r[j]==1}, sum(l[i]>1 or r[j]>1 for i,j in edges)


def lineage(selection, history):
    ids = []
    for (a,i,b,j), *_ in selection:
        u,v = history[a], history[b]
        ids.append((u[0],u[1][i],v[0],v[1][j]))
    assert len(ids)==len(set(ids))
    return ids


def replay(root, data, links, selections, where):
    """Original selector with four explicit substitutions in a private copy."""
    (where/'s19a.csv').write_text(data)
    with (where/'pairs.csv').open('w') as f:
        print('table,tag,line,other_tag,other_line',file=f)
        for a,b in links:
            print(f'S19A,sw090a,{a},sw090b,{b}',file=f)
    code = (root/'experiments/direct-coverage/marks.py').read_text()
    for name in ('s19a.csv','pairs.csv'):
        code = code.replace(PINS[name],sha256((where/name).read_bytes()).hexdigest())
    for seed,(m,_,_),size in zip(SEEDS,selections,[(34,156),(42,226)]):
        u,v = seed
        ln = {x[0][::2] for x in m}
        a,b = selections.seeds[seed]
        code = code.replace(f'({u}, {v}, {size})',f'({a}, {b}, ({len(ln)}, {len(m)}))')
    (where/'marks.py').write_text(code)
    for (m,p,s),(m2,p2,s2) in zip(selections,run_path(str(where/'marks.py'))['rebuild'](where),strict=True):
        assert m==m2 and p==p2 and s==Counter(s2,shared=s['shared'])


class Exchanges(list):
    pass


def panels(root, controls=True):
    catalogue = run_path(str(root/'tools/coda_pairs.py'))
    initial = [(int(r['line']),int(r['other_line'])) for r in csv.DictReader((root/'pairs.csv').open())
               if r['table']=='S19A' and (r['tag'],r['other_tag'])==TAGS]
    for name,data,hist in versions(root):
        if not controls and name not in ('original','clicks','sum','s01'):
            continue
        rows = {i:r for i,r in enumerate(csv.DictReader(io.StringIO(data)),2) if r['Tag'] in TAGS}
        def links_of(items):
            return [(a['line'],b['line']) for a,b,*_ in catalogue['pairs'](items)
                    if (a['tag'],b['tag'])==TAGS]
        links = links_of(r for r in catalogue['read'](data) if r['tag'] in TAGS)
        if controls:
            assert links==links_of(catalogue['read'](data))
        if name=='original':
            assert links==initial
        first = {i:k for k,(i,js) in hist.items() if js[0]==0}
        for mode,ll in [('rebuilt',links),('fixed',initial)]:
            if mode=='fixed' and (not controls or name.startswith('order') or name=='original'):
                continue
            sets = Exchanges()
            sets.seeds = {s:tuple(map(first.get,s)) for s in SEEDS}
            sets.extend(choose(rows,ll,seed) for seed in sets.seeds.values())
            with TemporaryDirectory() as tmp:
                replay(root,data,ll,sets,Path(tmp))
            yield name,mode,data,ll,rows,hist,sets


def main(root):
    edge = lambda a,b: ((),F(a),F(b))
    x = [edge(0,0)]
    assert transfer(x,[edge(1,-1)],1)==({0:0},0)
    assert transfer(x,[edge(0,2)],1)==({},0)
    assert transfer(x,x*2,1)==({},2) and transfer(x*2,x,1)==({},2)
    print('panel links exchange shared unique edges ambiguous veto kept focalA/B exact 10us 1ms collisions same_rank changed_key changed_time max_us')
    for name,mode,data,links,rows,hist,sets in panels(root):
        if name=='original':
            original,parents,raw = sets,hist,rows
        for j,(m,p,s) in enumerate(sets):
            old = original[j][0]
            ids = lineage(m,hist)
            true = {k:ids.index(h) for k,h in enumerate(lineage(old,parents)) if h in ids}
            maps = [transfer(old,m,w) for w in (0,F(1,100),1)]
            tr = maps[-1][0]
            assert true==tr and len(tr)==len(old)
            def focal(a,rr):
                return tuple(F(rr[a[0][i]]['Focal'])==1 for i in (0,2))
            assert all(focal(old[k],raw)==focal(m[l],rows) for k,l in tr.items())
            change = [max(abs(a-b) for a,b in zip(old[k][1:],m[l][1:])) for k,l in tr.items()]
            print(name,mode,j+1,*(s[k] for k in ('shared','links','candidates','ambiguous','masked')),
                  len(m),*(sum(focal(z,rows)[u] for z in m) for u in range(2)),
                  *(len(r) for r,c in maps),sum(c for r,c in maps),sum(k==l for k,l in tr.items()),
                  sum(old[k][0]!=m[l][0] for k,l in tr.items()),sum(d>0 for d in change),float(max(change)*1000))
            if mode=='rebuilt' and j==1 and name in ('sum','s01','clicks'):
                print('added',name,*sorted(set(range(len(m)))-set(tr.values())))
                print('shift starts',name,*[(k,l) for k,l in tr.items() if not k or tr[k-1]+1!=l])
                print('lineage digest',sha256(repr(ids).encode()).hexdigest())


if __name__=='__main__':
    main(Path(sys.argv[1]))
