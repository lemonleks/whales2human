"""Two public releases. No models, recordings or event rows in the result files."""
from bisect import bisect_left
from collections import defaultdict, Counter
import csv
from dataclasses import dataclass
from functools import cached_property
import gzip
import hashlib
import math
from pathlib import Path
import warnings

import numpy as np
import rdata

PAIR = {'241':('241a','241b'), '245':('244a','245a'),
        '255':('255b','255c'), '259':('259a','259b')}
TAGS = sum(PAIR.values(), ())
M = 60_000
SOUND = 'experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz'
FIX = 'experiments/buzz-key/reference.csv'
PINS = {
    'mtab':'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
    SOUND:'68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d',
    FIX:'e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61',
    'osf':'22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9',
}


def check(p, key):
    with Path(p).open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != PINS[key]:
            raise ValueError('different input: ' + key)


def minutes(path):
    check(path, 'mtab')
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Missing constructor for R class "POSIX')
        raw = rdata.read_rda(path)
    tab = raw['mtab']
    assert len(tab) == 17710
    return tab, np.asarray(raw['fitBool_baseline'].fillna(False) if hasattr(
        raw['fitBool_baseline'], 'fillna') else np.ma.filled(raw['fitBool_baseline'], False), bool)


def regular_summary(intervals, end):
    """Exact prefix arithmetic. Endpoints outside the observation are not exposed."""
    lo = end - 3*M
    recent = set()
    until = lo
    length = 0
    for t, u in intervals:  # sorted by start
        if t >= end:
            break
        if t >= lo:
            recent.add(t)
        if u > t and u > until:
            stop = min(end, u)
            length += stop - max(until, t)
            until = stop
    return len(recent), (end - max(recent, default=lo))/1000, length/1000


def motion(z, k):
    a,b,c,d,e,f = z[k-5:k+1]
    delta = f-e
    return (f, math.log1p(max(0., f)), delta, abs(delta),
            f-a, abs(b-a)+abs(c-b)+abs(d-c)+abs(e-d)+abs(f-e))


@dataclass
class Tag:
    name: str
    t0: int
    ids: list
    z: list
    stroke: list
    marks: list  # -1 = no grade
    base: list
    buzz: list
    rc: list

    def start(self,i):
        return self.t0 + M*i

    def counts(self, begin, end):
        return bisect_left(self.buzz, end) - bisect_left(self.buzz, begin)

    def flags(self, end):
        return tuple(int(self.counts(end-(j+1)*M, end-j*M)>0) for j in range(4,-1,-1))

    def usable(self,i):
        return 0<=i<len(self.ids) and self.base[i] and self.marks[i]>=0

    @cached_property
    def movements(self):
        ans = {}
        for i in range(5,len(self.ids)):
            if not all(self.usable(j) for j in range(i-5,i)):
                continue
            z = self.z[i-5:i+1]
            stroke = self.stroke[i-5:i]
            if all(math.isfinite(v) for v in z+stroke):
                ans[i] = motion(self.z,i) + (stroke[-1],sum(stroke)/5)
        return ans


def load(mtab,root,version='filled'):
    assert version in ('filled','original','excluded')
    basepath = Path(root)
    for key in (SOUND,FIX):
        check(basepath/key,key)
    m,keep = minutes(mtab)
    fix = np.zeros(len(m),bool)
    with (basepath/FIX).open() as f:
        for row in csv.DictReader(f):
            if int(row['add_starts_per_row']):
                s = slice(int(row['first_row'])-1,int(row['last_row']))
                assert (m.ind.iloc[s]==row['deployment']).all()
                assert (m.BUZZ_pres.iloc[s]==0).all()
                fix[s]=True
    assert fix.sum()==257
    rc,buzz = defaultdict(list),defaultdict(set)
    with gzip.open(basepath/SOUND,'rt') as f:
        for row in csv.DictReader(f):
            tag = row['ind'].removeprefix('sw19_')
            if tag not in TAGS or row['ind']!='sw19_'+tag:
                continue
            t = round(float(row['GMTtime'])*1000)
            if row['label']=='BUZZ':
                buzz[tag].add(t)
            elif row['label']=='RC':
                size = float(row['duration'])
                rc[tag].append((t,t+max(0,round(size*1000)) if math.isfinite(size) else t))
    tags={}
    for name in TAGS:
        rows = np.flatnonzero(np.asarray(m.ind=='sw19_'+name))
        rows = rows[np.argsort(np.asarray(m.datetime.iloc[rows],float))]
        tab = m.iloc[rows]
        t = tab.datetime.to_numpy(float)
        tt = np.rint(10*t).astype('int64')*100
        assert max(abs(1000*t-tt)) < .01 and np.all(np.diff(tt)==M)
        ids = tab.index.to_numpy(int).tolist()
        mark = tab.BUZZ_pres.to_numpy(float,na_value=np.nan)
        mark = np.where(np.isfinite(mark),mark,-1).astype(int)
        assert set(mark)<=set([-1,0,1])
        z = tab.depth_first.to_numpy(float,na_value=np.nan)
        strokes = tab.fluken.to_numpy(float,na_value=np.nan)
        mask = keep[rows].copy()
        assert fix[rows].sum()=={'244a':140,'255b':117}.get(name,0)
        if version=='filled':
            mark[fix[rows]]=1
        if version=='excluded':
            bounds = np.flatnonzero(np.diff(np.r_[False,~(z<15),False]))
            for a,b in bounds.reshape(-1,2):
                if fix[rows][a:b].sum()>=5:
                    mask[a:b]=False
        tag = Tag(name,int(tt[0]),ids,z.tolist(),strokes.tolist(),
                  mark.tolist(),mask.tolist(),sorted(buzz[name]),sorted(rc[name]))
        tags[name] = tag
        if version=='filled':
            for k,v in enumerate(tag.marks):
                if v>=0:
                    assert v==int(tag.counts(tag.start(k),tag.start(k+1))>0),(name,k)
    return tags
