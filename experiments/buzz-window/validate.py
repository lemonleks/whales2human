"""Small aggregate contract. Pass a fresh output folder for all numerical checks."""
import argparse
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def compact(root):
    def get(name):return read(root/(name+'.json'))
    p=get('primary')
    h=get('sensitivity')
    t=get('transport')
    d=get('diagnostics')
    c=get('clocks')
    a=get('grid-audit')
    s=get('subms')
    z=get('curve')
    assert a['max_error']<1e-8 and s['most_error']<1e-8 and z['checks']['max_difference']<1e-8
    a.pop('max_error')
    s.pop('most_error')
    z['checks'].pop('max_difference')
    z['checks'].pop('oracle_checked')
    total={}
    for key in ('native','aligned'):
        q=p[key]
        total[key]={v:q[v] for v in ('equal','pooled','folds','gates','interval','omit','counts',
                                   'roster_sha256','exclude259_refit','through_issue','without_rc')}
        total[key]['omitted_repairs']=p['omit_repaired'][key]['equal']
        total[key]['matched_full_training']=p['matched'][key]['shared']['equal']
        total[key]['matched_retraining']=p['matched'][key]['common_train_and_test']['equal']
        total[key]['oracle']=h[key]['envelope']
        total[key]['matched_oracle']=h['common_'+key]['envelope']
        total[key]['omit_one']=h[key]['omit_one']
    t2={k:{m:{i:v for i,v in t[k][m].items() if i in ('weight','equal','n','train','holdout')}
                for m in ('trained2019','trained_early','common','oracle2019','only2017')}
        for k in ('native','aligned','selected')}
    assert len(h['ages_curve'])==60 and len(h['advance259a'])==151
    return dict(policies=total,matched=dict(shared=p['matched']['shared'],changed=p['matched']['changed'],
                   union=p['matched']['union']),trajectory=h['ages'],fallback=h['diluted'],
                by_second=[int(k) for k,v in h['ages_curve'].items() if v['pass_parent']],
                grid=z,transfer=t2,consistency=t['early_matches'],audit=a,
                between=s,cues=get('placements'),jumps=d['jumps'],earlier_search=d['counts'],
                hidden_lag=d['scores'],hidden_common=d['hidden_common'],
                ping=c['pings'],sonar_checks={k:v['test']['fixed_2019_train']['equal']for k,v in c['sonar'].items()},
                clock_joint=get('clock-joint'),clocks=h['clocks'])


def validate_numbers(r):
    p=r['policies']
    n,a=p['native'],p['aligned']
    assert (n['pooled']['n'],n['pooled']['positive'],a['pooled']['n'],a['pooled']['positive'])==(392,60,397,57)
    assert n['roster_sha256']=='cab85a0f1ffbef5c60f4f590ec3af4a5283105777df430b2f1badd8386cba58f'
    assert sum(x['valid'] for x in r['consistency'].values())==4424
    assert sum(x['disagree']for x in r['consistency'].values())==0
    for policy in (n,a):
        for k in ('C','F','G','D','moved'):
            assert abs(sum(v[k]for v in policy['folds'].values())/4-policy['equal'][k])<1e-10
        assert abs(policy['equal']['G']-policy['equal']['C']+policy['equal']['F'])<1e-10
    assert n['equal']['pct']>1 and a['equal']['pct']<0 and a['oracle']['zero_slope']<0
    assert a['matched_retraining']['pct']<0 and n['matched_retraining']['pct']>1
    assert (r['matched']['shared'],r['matched']['changed'])==(372,77)
    g=r['grid']
    assert g['pct']['n']==g['checks']['all_gates']==590
    assert g['pct']['ranges']==g['checks']['passed_ranges']
    for name in ('pct','maxpct','oracle_robust','omit_fixed'):
        z=g[name]
        assert z['n']==sum(hi-lo+1 for lo,hi in z['ranges'])
    assert g['pct']['longest']==320 and g['maxpct']['longest']==720
    assert g['maxpct']['n']==1080 and g['oracle_robust']['high']<.928
    assert r['audit']['derivative_cases']==g['maxpct']['n']
    assert r['audit']['derivatives'][1]<0
    assert r['audit']['native_pass_ages']['forward_pct'][0]>1
    assert r['audit']['native_pass_ages']['reverse_pct'][1]<0
    assert r['audit']['three_shared']['best_pct']<.127
    assert r['between']['cells']==60000 and len(r['between']['isolated'])==5
    assert r['audit']['early_any_weight']['best_pct']<=r['between']['max_pct_bound']<.88
    assert r['between']['least_negative_slope_at_1']<0
    assert r['by_second']==[81] and r['hidden_lag']['early_oracle']['high']<1
    assert r['jumps']['80458:80459']['changed']==1
    for key in ('native','aligned','selected'):
        assert r['transfer'][key]['common']['n']==405
        assert r['transfer'][key]['common']['equal']['pct']<0


def compare(a,b):
    if type(a)==dict:
        assert type(b)==dict and a.keys()==b.keys()
        for k,v in a.items():compare(v,b[k])
    elif type(a)==list:
        assert type(b)==list and len(a)==len(b)
        for x,y in zip(a,b,strict=True):compare(x,y)
    elif type(a)==float:
        assert type(b) in (float,int) and math.isfinite(b) and math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-9),(a,b)
    else:
        assert type(a)==type(b) and a==b,(a,b)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('output',nargs='?',type=Path)
    p=cmd.parse_args()
    ref=HERE/'expected.json'
    assert hashlib.sha256(ref.read_bytes()).hexdigest()==(HERE/'expected.sha256').read_text().split()[0]
    d=read(ref)
    validate_numbers(d)
    print('Aggregate checks: 392/397 forecasts, 372 common, 590 fixed and 1080 optimized settings.')
    if p.output:
        fresh=compact(p.output)
        validate_numbers(fresh)
        compare(d,fresh)
        print('Fresh reports match, including all transfer, timing, and sensitivity checks.')
    else:
        print('No source data read. Run replay.py for a full check.')
