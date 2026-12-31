"""Search both sides of T-5223, and run the same search on linked tag clips."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from join import make
from match import TICKS, Trace, describe, search

PRIMARY = {2163:12, 2451:12, 2166:0, 2453:0}
S19 = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
REPAIRS = 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('unexpected input '+path.name)
    with path.open(encoding='utf-8-sig',newline='') as f:
        return dict(enumerate(csv.DictReader(f),2))


def template(row):
    t = F(0)
    ticks = [0]
    for j in range(1,int(row['nClicks'])):
        gap = F(row[f'ICI{j}'] or '0')
        if gap<=0:
            raise ValueError('nonpositive gap')
        t += gap
        ticks.append(round(t*TICKS))
    assert abs(t-F(row['Duration']))<F(1,10**6)
    return ticks


def data(table, repairs):
    rows = read(table,S19)
    flagged = {int(r['line']) for r in read(repairs,REPAIRS).values()}
    assert not set(PRIMARY)&flagged
    assert [len(template(rows[k])) for k in PRIMARY]==[14,14,15,15]
    assert [rows[k]['REC'] for k in PRIMARY]==['sw090a004_29065','sw090b004_27614']*2
    return rows,flagged


def mapping(rows, files):
    first = {}
    for i in range(2,220):
        assert rows[i]['Tag']=='sw061b'
        first.setdefault(rows[i]['REC'],i)
    order = sorted(range(2,220),key=lambda i:(first[rows[i]['REC']],int(rows[i]['Whale']),i))
    ids = [i for i in range(1204,1423) if i!=1390]
    links = dict(zip(order,ids,strict=True))
    for i,j in links.items():
        a = files[j]
        assert a.hz==120000 and a.channels==2
        assert abs((1+F(rows[i]['Duration']))*a.hz-a.frames)<=2
    return links


def rms(x,hz):
    # T-5235 clips.py, independently per channel.
    f = np.fft.rfftfreq(len(x),1/hz)
    gain = np.interp(f,[1500,2000,18000,20000],[0,1,1,0])
    y = np.fft.irfft(np.fft.rfft(x-x.mean())*gain,len(x))
    n = 2*round(hz*.0001)+1
    return np.sqrt(np.convolve(y*y,np.ones(n)/n,mode='same'))


def pick(y,hz,soft=False):
    cut = max(np.median(y)*(3 if soft else 6), y.max()*(.02 if soft else .05))
    mask = (y[1:-1]>y[:-2]) & (y[1:-1]>=y[2:]) & (y[1:-1]>cut)
    idx = np.flatnonzero(mask)+1
    keep = []
    suppressed = np.zeros(len(y),dtype=bool)
    radius = hz//250
    for i in idx[np.argsort(-y[idx],kind='stable')]:
        if not suppressed[i]:
            keep.append(i)
            suppressed[max(0,i-radius):i+radius+1] = True
    return np.array(sorted(keep),dtype=np.int64)


def detect(bank, also_soft):
    traces = defaultdict(list)
    limits = Counter()
    for key,a in bank.items():
        for channel,x in enumerate(a.array().T,1):
            at_limit = int(np.count_nonzero((x==-32768)|(x==32767)))
            limits['channels with limit'] += int(at_limit>0)
            limits['samples at limit'] += at_limit
            envelope = rms(x.astype(float),a.hz)
            for b in ([False,True] if also_soft else [False]):
                peaks = pick(envelope,a.hz,b)
                traces[b].append(Trace(key,channel,a.hz,a.frames,peaks))
    for b,records in traces.items():
        print('soft',b,'channels',len(records),'peaks',sum(len(t.peaks) for t in records),
              'at integer limit channels / samples',limits['channels with limit'],limits['samples at limit'])
        # Put dense lists first for a useful lower bound. All ties retained by component.
        records.sort(key=lambda t:(-len(t.peaks), t.component,t.channel))
    return traces


def variants(times,mark):
    gaps = [b-a for a,b in zip(times,times[1:])]
    yield 'reverse',[times[-1]-t for t in times[::-1]],len(times)-1-mark
    for j in range(1,len(gaps)):
        t = [0]
        for d in gaps[j:]+gaps[:j]:
            t.append(t[-1]+d)
        yield 'rotate'+str(j),t,mark


def targets(traces,rows,controls):
    leads = {}
    for i,mark in PRIMARY.items():
        t = template(rows[i])
        score,winners = search(traces,t,mark)
        print('line score tied keys',i,score,len(winners),*sorted(winners))
        print('key ch rate_ppm start_frame required_peak matched_ordinals')
        for k in sorted(winners):
            print(*describe(winners[k],t,mark))
        if controls:
            null = [search(traces,u,m)[0] for _,u,m in variants(t,mark)]
            print('reverse then nonzero rotations',i,*null)
            # Any non-winning component might still reach the lead rule.
            threshold = max(12,max(null)+2)
            qualified = set()
            if score>=threshold:
                by_id = defaultdict(list)
                for z in traces:
                    by_id[z.component].append(z)
                qualified = {k for k,v in by_id.items() if search(v,t,mark)[0]>=threshold}
            leads[i] = qualified
            print('threshold, qualifying groups',threshold,sorted(qualified))
    if controls:
        print('both views early',sorted(leads[2163]&leads[2451]))
        print('both views late',sorted(leads[2166]&leads[2453]))


def calibration(traces,rows,flagged,links,groups):
    group = {i:k for k,positions in groups.items() for i in positions}
    cases = defaultdict(list)
    print('line clip group marks anchor own best_other n_other_ties success known_omission')
    for i,clip in sorted(links.items()):
        if int(rows[i]['nClicks'])<14 or i in flagged:
            continue
        t = template(rows[i])
        k = group[clip]
        known = i in (52,129)
        for size,m in [(14,12),(15,0)]:
            if size>len(t):
                continue
            own = search([v for v in traces if v.component==k],t[:size],m)[0]
            other,ties = search([v for v in traces if v.component!=k],t[:size],m)
            passed = own>=12 and own>other
            print(i,clip,k,size,m+1,own,other,len(ties),int(passed),int(known))
            cases[known,k].append(passed)
    for known in (False,True):
        values = [all(v) for (bad,k),v in cases.items() if bad==known]
        print('known omission',known,'component wins/total',sum(values),len(values))
        if not known and len(values)>=5:
            loo = [mean(values[:i]+values[i+1:]) for i in range(len(values))]
            print('rate and deletion range',*(f'{x:.6f}' for x in [mean(values),min(loo),max(loo)]))
            print('calibration',mean(values)>=.80 and min(loo)>=.70)
        elif not known:
            print('calibration insufficient groups')


def span(rows,joined):
    longest = max(F(a.frames,a.hz) for a in joined.values())
    for early,late in ((2163,2166),(2451,2453)):
        gap = F(rows[late]['TsTo'])-F(rows[early]['TsTo'])-F(template(rows[early])[12],TICKS)
        needed = gap*F(249,250)-F(4,1000)
        print('gap min_seconds longest can_span',early,late,
              *(f'{float(s):.8f}' for s in (gap,needed,longest)),longest>=needed)


def run(table, repairs, *directories):
    rows,flagged = data(table,repairs)
    files,_,groups,joined = make(directories)
    span(rows,joined)
    links = mapping(rows,files)
    print('Joined primary')
    detected = detect(joined,True)
    targets(detected[False],rows,True)
    print('Calibration')
    calibration(detected[False],rows,flagged,links,groups)
    print('Joined soft')
    targets(detected[True],rows,False)
    print('Unjoined primary')
    targets(detect(files,False)[False],rows,False)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Leave assertions enabled')
    run(*map(Path,sys.argv[1:]))
