"""Post hoc decimal recount and constructive timing witnesses for T01."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Input version mismatch for {path.name}')
    with path.open(newline='', encoding='utf-8-sig') as file:
        return list(DictReader(file))


def digest(pairs):
    return sha256(''.join(f'{a},{b}\n' for a,b in sorted(pairs)).encode()).hexdigest()


def recount(path, file):
    source = read(path, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    ledger = read(file, '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    tags = '106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b'.split()
    tag, t, fast, wearer, gaps = {}, {}, {}, set(), {}
    eligible = defaultdict(list)
    for n,r in enumerate(source,2):
        k = r['REC'][2:6]
        if k not in tags:
            continue
        tag[n] = k
        if r['Whale'] == '1':
            wearer.add(n)
        t[n] = [D(r['TsTo'])]
        for idx in range(1,int(r['nClicks'])):
            t[n].append(t[n][-1] + D(r['ICI'+str(idx)]))
        if len(t[n]) >= 5 and all(t[n][j] > t[n][j-1] for j in range(1,5)):
            eligible[k].append(n)
            gaps[n] = [t[n][j]-t[n][j-1] for j in range(1,5)]
            fast[n] = t[n][4] - t[n][0] < D('0.5')
    base = []
    eps = D('0.002')
    for u,v in combinations(tags,2):
        if u[:3] != v[:3]:
            continue
        bins = defaultdict(list)
        for a in eligible[u]:
            for b in eligible[v]:
                if max(abs(x-y) for x,y in zip(gaps[a],gaps[b])) < eps:
                    bins[round(t[b][0]-t[a][0])].append((a,b))
        top = max(map(len,bins.values()), default=0)
        peaks = [items for items in bins.values() if len(items) == top]
        if top >= 5 and len(peaks)==1:
            base.extend(peaks[0])
    other, flagged = [], set()
    for r in ledger:
        if r['table']!='dialogues':
            continue
        a,b = int(r['line']),int(r['other_line'])
        if tuple(sorted((tag.get(a,''),tag.get(b,'')))) not in (
                ('119a','119b'), ('078a','078c'), ('090a','090b')):
            continue
        other.append((a,b))
        if r['part']=='1' or r['click_twice'] not in ('','0'):
            flagged.add((a,b))
    def conflict(i):
        return any(abs(x-y)<eps for j in t if i!=j and tag[i]==tag[j]
                   for x in t[i][:5] for y in t[j])
    def screen(values, relaxed=False, exclude=()):
        count = Counter(idx for pair in values for idx in pair)
        keep = set()
        for i,j in values:
            if i not in fast or j not in fast or fast[i]!=fast[j] or (i,j) in exclude:
                continue
            if (i in wearer) == (j in wearer):
                continue
            if not relaxed and (count[i]!=1 or count[j]!=1 or conflict(i) or conflict(j)):
                continue
            a,b = (i,j) if i in wearer else (j,i)
            horizon = {'119a':33440,'119b':31580,'090a':36851,'090b':32480,
                       '078a':35570,'078c':16346}
            if min(t[a][0],t[b][0]) < D('15.4'):
                continue
            if t[a][0]<horizon[tag[a]] and t[b][4]+35<horizon[tag[b]]:
                keep.add((a,b))
        return keep
    base_set = screen(base)
    return (base_set, screen(other, exclude=flagged), base_set|screen(other, True)), tag, t, fast


def witnesses(panel, tag, t, fast, targets):
    def compatible(u,v):
        b,d = u[1],v[1]
        earlier,later = sorted((b,d),key=lambda n:(t[n][0], n))
        return t[later][4] - t[earlier][4] > 35 and set(u).isdisjoint(v)
    def search(edges, left):
        if not left:
            return []
        for j,(f,s) in enumerate(edges):
            remaining = [(x,y) for x,y in edges[j+1:]
                         if all(compatible(a,b) for a in (x,y) for b in (f,s))]
            result = search(remaining, left-1)
            if result is not None:
                return [(f,s)]+result
        return None
    directions = defaultdict(list)
    for a,b in sorted(panel):
        directions[tag[a],tag[b]].append((a,b))
    for k in sorted(directions):
        on = [p for p in directions[k] if fast[p[1]]]
        off = [p for p in directions[k] if not fast[p[1]]]
        options = [(f,s) for f in on for s in off if compatible(f,s)
                   and abs(t[f[1]][4]-t[s[1]][4]) <= 900]
        n = targets.get(k,0)
        if not n:
            assert not options
            continue
        # The separate fast and slow bounds need not be jointly attainable.
        for size in range(n,-1,-1):
            result = search(options,size)
            if result is not None:
                break
        if size < n:
            print(*k, 'no witness for', n, 'best', size)
        print(*k, 'witnesses',len(result),' '.join(f'{a}/{b} vs {c}/{d}' for (a,b),(c,d) in result))


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    data = Path(sys.argv[2]) if len(sys.argv)>2 else root/'tools/coda-pairs.csv'
    panels, tags, times, fast = recount(Path(sys.argv[1]), data)
    for idx, panel in enumerate(panels):
        print(('14','3074','union')[idx], len(panel), digest(panel))
        target = {('090a','090b'):4, ('090b','090a'):1}
        if idx==2:
            target['078a','078c']=1
        witnesses(panel,tags,times,fast,target)
