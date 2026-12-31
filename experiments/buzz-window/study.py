"""Compare a fixed buffer before B with A's earlier whole minute."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))

from inputs import load, PAIR
from forecast import build, evaluate, summarize, means


def signature(p):
    ids=sorted((r.a_id,r.key) for r in p.rows)
    return hashlib.sha256(''.join(f'{a},{b}\n' for a,b in ids).encode()).hexdigest()


def baseline(tags):
    p=build(tags)
    assert signature(p)=='cab85a0f1ffbef5c60f4f590ec3af4a5283105777df430b2f1badd8386cba58f'
    assert [p.stats[k] for k in ('runs','mixed','rejected')]==[113,52,46]
    out=summarize(evaluate(p),True)
    assert (out['pooled']['n'],out['pooled']['positive'])==(392,60)
    for k,v in [('C',.349431955),('F',.342934840),('moved',.003069378)]:
        assert abs(out['equal'][k]-v)<1e-8,(k,out['equal'])
    q=build(tags,rc_end='none')
    old=summarize(evaluate(q),True)
    # Use #5063's output.txt precision, beyond the rounded article table.
    for k,v in [('C',.3798494882),('F',.3746918595),('moved',.0019251820)]:
        assert abs(old['equal'][k]-v)<1e-8,(k,old['equal'])
    return p,out,old


def report(p):
    scores=evaluate(p)
    out=summarize(scores,True)
    out['counts']=p.stats
    out['candidates']=len(p.candidates)
    out['exclude259_refit']=summarize(evaluate(p,exclude=('259',),rotation=False))['equal']
    out['directions']={a:means(v for v in scores.values() if v['a']==a)
                       for a in sorted(set(r.a for r in p.rows))}
    out['roster_sha256']=signature(p)
    return out


def risk_change(n,r):
    a,b=map(evaluate,(n,r))
    keys=set(a)&set(b)
    assert all(a[k]['y']==b[k]['y'] for k in keys)
    out=dict(shared=len(keys),changed=sum(a[k]['x']!=b[k]['x'] for k in keys))
    ab=[evaluate(p,subset=keys,rotation=False) for p in (n,r)]
    for lab,t,q in [('native',a,ab[0]),('aligned',b,ab[1])]:
        shared=summarize({k:v for k,v in t.items() if k in keys})
        only=means(v for k,v in t.items() if k not in keys)
        out[lab]=dict(shared=shared,common_train_and_test=summarize(q),only=only)
    table={}
    for g in PAIR:
        aa={k for k in a if a[k]['pair']==g}
        bb={k for k in b if b[k]['pair']==g}
        ids=aa&bb
        assert ids
        # Same denominator for each policy and zero net benefit on abstentions.
        counts={s.key for p in (n,r) for s in p.rows if s.pair==g}
        def total(x,sel):
            return sum(x[k]['G'] for k in sorted(sel))/len(counts)
        table[g]=dict(common=len(ids),x_changed=sum(a[k]['x']!=b[k]['x'] for k in ids),
                      left_only=len(aa-bb),right_only=len(bb-aa),union=len(counts),
                      n_gain=total(a,aa),r_gain=total(b,bb),
                      common_change=total(b,ids)-total(a,ids),
                      roster_change=total(b,bb-aa)-total(a,aa-bb))
    out['union']=table
    return out


def run(root,path):
    tags=load(path,root)
    p,n,old=baseline(tags)
    r=build(tags,30000)
    out={'native':report(p),'aligned':report(r),'matched':risk_change(p,r)}
    out['native']['without_rc']=old['equal']
    out['aligned']['without_rc']=summarize(evaluate(build(tags,30000,rc_end='none')),True)['equal']
    for name,u in [('native',None),('aligned',30000)]:
        out[name]['through_issue']=summarize(evaluate(build(tags,u,rc_end='issue')),True)['equal']
        out[name]['no_partial_screen']=report(build(tags,u,cover=False))['equal']
    original=load(path,root,'original')
    drop=load(path,root,'excluded')
    out['archive']=report(build(original))
    out['omit_repaired']={'native':report(build(drop)),'aligned':report(build(drop,30000))}
    return out


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root',type=Path)
    ap.add_argument('file',type=Path)
    args=ap.parse_args()
    print(json.dumps(run(args.root,args.file),indent=1,sort_keys=True,allow_nan=False))
