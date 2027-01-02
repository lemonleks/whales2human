"""Recount derived tables and exercise paired scoring. No network or audio needed."""
from collections import Counter
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import median
import csv
from paired import compare, load

base = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('assertions must be enabled')


def rows(name, keys):
    with (base / (name + '.csv')).open() as file:
        data = list(csv.DictReader(file))
    assert len({tuple(r[k] for k in keys.split()) for r in data}) == len(data)
    return data


assert sha256((base/'PLAN.md').read_bytes()).hexdigest() == (base/'PLAN.sha256').read_text().split()[0]
campaigns = rows('campaigns', 'site campaign')
assert Counter(r['site'] for r in campaigns) == {'SAGA':2, 'MYGI':33, 'TOS2':31}
for r in campaigns:
    assert int(r['total']) == sum(int(r[k]) for k in ('test','calibration','flagged','invalid'))
    assert 3 <= int(r['calibration']) <= int(r['total'])//4
    assert all(.95 <= float(r[k+'_factor']) <= 1.05 for k in ('profile','constant'))
assert sum(int(r['test']) for r in campaigns) == 228774
before, after = 'profile_p50_ms', 'profile_fit_p50_ms'
wins = sum(float(r[after]) < float(r[before]) for r in campaigns)
sites = 0
for site in ['MYGI','TOS2','SAGA','all']:
    group = [r for r in campaigns if site=='all' or r['site']==site]
    a,b = [median(float(r[k]) for r in group) for k in (before,after)]
    sites += site!='all' and b<a
    print(site, len(group), 'campaigns, median ms', a,b)
assert sites >= 2 and wins > len(campaigns)/2 and wins == 49
reg = rows('regional', 'site campaign station triple')
keys = ['fixed_m','fitted_m','profile_m','profile_fit_m']
common = [r for r in reg if all(r[k] for k in keys)]
assert (len(reg),len(common)) == (1435,1340)
print('regional paired medians', [median(float(r[k]) for r in common) for k in keys])

for name in ['development','field','simulated']:
    group = rows(name, 'id')
    for r in group:
        assert int(r['usable']) <= int(r['selected'])
        if int(r['usable']) < 12:
            assert r['decision']=='too-few'
            continue
        gap = float(r['ensemble_ms'])
        match = lambda k: abs(float(r[k+'_ms'])-gap) <= .15001
        reason = ('envelope' if not match('envelope') else
                  'unstable' if not (match('odd') and match('even')) else
                  'control' if match('before') or match('after') else 'candidate')
        assert reason == r['decision']
    yes = [r for r in group if r['decision']=='candidate']
    print(name,Counter(r['decision'] for r in group))
    if name=='field':
        assert len(group)==20 and not yes
    elif name=='development':
        prior = [r for r in yes if r['prior_ms']]
        print('shared',len(prior),'agree',sum(abs(float(r['ensemble_ms'])-float(r['prior_ms']))<=.15 for r in prior))
        assert len(group)==26 and len(yes)==12
    else:
        assert len(group)==400 and sum(float(r['known_ms'])==0 for r in group)==200
        hits = sum(abs(float(r['known_ms'])-float(r['ensemble_ms']))<=.15 for r in yes)
        false = sum(float(r['known_ms'])==0 for r in yes)
        assert hits>=160 and false<=10 and (hits,false)==(187,1)

def fixture(data):
    return load(StringIO('event,track,east_m,north_m\n'+data),True)

ref = fixture('a,t,0,0\nb,t,0,0\nc,u,0,0')
pred = dict(ref, a=('t',(200,0)), b=('t',None))
score = compare(ref,pred,ref)
assert score['paired']==2 and score['Echo']['track_mean_success']==.5
assert score['Echo']['paired_median_m']==100
try:
    compare(ref,{},ref)
except ValueError:
    pass
else:
    raise AssertionError('missing events accepted')
print('Recount and scoring checks passed')
