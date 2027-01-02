"""Age-matched same-name comparison on paired Mauritius queries only."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean, median
import sys

getcontext().prec = 70
source = Path(sys.argv[1])
assert sha256(source.read_bytes()).hexdigest() == 'd7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d'
expected = {('081356','scene3'):(145,127), ('081356','scene4'):(136,61),
            ('085452','scene8'):(113,49), ('085452','scene9'):(77,38)}
names = ('Ali','Daren')
rows = defaultdict(list)


def xy(row, prefix):
    return tuple(D(row[f'{prefix}_{k}_fov'] or 'NaN') for k in 'xy')


with source.open(encoding='utf-8-sig') as file:
    for r in csv.DictReader(file):
        scene = r['session_id'], r['scene_id']
        name = r['final_ID'].strip()
        if scene not in expected or name not in names:
            continue
        if not all(D(r[k] or 0) == 1 for k in ('focal','optical_subset')):
            continue
        time = D(r['T_H0_loc'])
        pos = xy(r,'ref_anat')
        if all(v.is_finite() for v in (time,*pos)):
            rows[scene].append((time,name,pos,xy(r,'acoustic')))

report, chosen = [], []
for scene, denominator in expected.items():
    times = Counter(r[0] for r in rows[scene])
    seq = sorted(r for r in rows[scene] if times[r[0]] == 1)
    last, trials = {}, defaultdict(list)
    for t, name, pos, sound in seq:
        if all(k in last and 0 < t-last[k][0] <= 1 for k in names) and all(v.is_finite() for v in sound):
            for k in names:
                u, ref = last[k]
                score = sum((x-y)**2 for x,y in zip(sound,ref))
                trials[k, k == name].append((t-u,t,u,score))
        last[name] = t,pos
    assert (len(seq),sum(map(len,trials.values()))//2) == denominator
    edges = []
    for k in names:
        for a,b in product(trials[k,True], trials[k,False]):
            delta = abs(a[0]-b[0])
            if delta <= D('.010'):
                edges.append((delta,min(a[1],b[1]),max(a[1],b[1]),k,a,b))
    used = set()
    eligible, selected = defaultdict(list), defaultdict(list)
    for delta,_,_,k,a,b in sorted(edges, key=lambda e:e[:4]):
        ids = {a[1],b[1],a[2],b[2]}
        if len(ids) != 4:
            continue
        eligible[k].append((a,b))
        if ids.isdisjoint(used):
            selected[k].append((a,b))
            used.update(ids)
            chosen.append((scene,k,a,b))
    assert len(used) == 4*sum(map(len,selected.values()))
    for k in names:
        right, wrong = len(trials[k,True]), len(trials[k,False])
        assert right + wrong == denominator[1]
        q = {x[1] for pair in eligible[k] for x in pair}
        report.append(dict(file=scene[0], scene=scene[1], retained=k, eligible=denominator[0],
                           paired=denominator[1], right=right, wrong=wrong,
                           within_10ms=sum(e[3]==k for e in edges),
                           exact_before_screen=sum(e[0]==0 and e[3]==k for e in edges),
                           exact_age=sum(a[0]==b[0] for a,b in eligible[k]),
                           four_click_pairs=len(eligible[k]), unique_targets=len(q),
                           disjoint=len(selected[k]), unpaired_trials=right+wrong-2*len(selected[k])))

with Path(__file__).with_name('id-bandcopy-solo-support.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=report[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(report)
print('Disjoint pairs', len(chosen), Counter(x[0] for x in chosen), Counter(x[1] for x in chosen))


assert len(chosen) >= 20 and len({x[0] for x in chosen}) >= 3 and {x[1] for x in chosen} == set(names)


def success(a,b,j):
    return int(a[j]<b[j]) + 0.5*int(a[j]==b[j])


def score(label, group):
    if not group:
        return dict(panel=label, pairs=0)
    by_scene = defaultdict(list)
    for scene,_,a,b in group:
        by_scene[scene].append((success(a,b,3),success(a,b,0)))
    row = dict(panel=label, pairs=len(group), scenes=len(by_scene),
               median_gap_ms=median(abs(a[0]-b[0])*1000 for _,_,a,b in group),
               max_gap_ms=max(abs(a[0]-b[0])*1000 for _,_,a,b in group))
    for j,key in ((3,'distance'),(0,'age')):
        row[key+'_wins'] = sum(a[j]<b[j] for _,_,a,b in group)
        row[key+'_ties'] = sum(a[j]==b[j] for _,_,a,b in group)
        row[key+'_pair_mean'] = mean(success(a,b,j) for _,_,a,b in group)
        row[key+'_scene_mean'] = mean(mean(v[int(j==0)] for v in group_scores)
                                      for group_scores in by_scene.values())
    return row


scores = [score('all',chosen)]
for scene in expected:
    scores.append(score(scene[1], [x for x in chosen if x[0]==scene]))
    scores.append(score('omit_'+scene[1], [x for x in chosen if x[0]!=scene]))
for k in names:
    scores.append(score(k, [x for x in chosen if x[1]==k]))
for relation in ('younger','older','same'):
    scores.append(score('correct_'+relation, [x for x in chosen if
                 ('younger' if x[2][0]<x[3][0] else 'older' if x[2][0]>x[3][0] else 'same')==relation]))
with Path(__file__).with_name('id-bandcopy-solo-ranking.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=scores[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(scores)
