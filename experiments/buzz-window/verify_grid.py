"""Falsify the sweeps with a raw-archive reader, clipped endpoints and SVD IRLS."""
import argparse,csv,json,sys
from pathlib import Path

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rawcheck import archives, prep, OLD, NEW, panel, measure, predictions


def load(root,name):
    v=np.genfromtxt(root/(name+'.csv'),names=True,delimiter=',')
    if name in ('deletion2','deletion3'):
        assert np.array_equal(v['d'],np.arange(80459,81179))
    else:
        assert np.array_equal(v['d'],np.arange(30000,90000))
    return v


def qualify(values,key):
    mask=values>=1
    trans=np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)
    return dict(name=key,best_pct=float(np.max(values)),best_ms=30000+int(np.argmax(values)),
                worst_pct=float(np.min(values)),passing=int(mask.sum()),
                longest=int(max([b-a for a,b in trans],default=0)))


def audit(late,early,osf,root):
    grid,cross,single,second,both=[load(root,x)for x in ('grid','cross','deletion','deletion2','deletion3')]
    assert np.max(abs(grid['pct']-cross['cv_pct']))<1e-9
    assert np.max(abs(grid['maxpct']-cross['cv_oracle']))<1e-9
    both_fixed=np.minimum(cross['early_pct'],cross['late_pct'])
    both_oracle=np.minimum(cross['early_oracle'],cross['late_oracle'])
    results={}
    series=dict(early=cross['early_pct'],early_any_weight=cross['early_oracle'],
                late=cross['late_pct'],late_any_weight=cross['late_oracle'],
                both_fixed=both_fixed,both_free=both_oracle,both_shared=cross['shared2'],
                three_fixed=np.minimum(both_fixed,grid['pct']),
                three_free=np.minimum(both_oracle,grid['maxpct']),
                three_shared=cross['shared3'],removed44140=single['pct'],
                removed44140_oracle=single['oracle'])
    for k,x in series.items():
        results[k]=qualify(x,k)
    def extrema(x):
        return [float(min(x)),float(max(x))]
    valid=grid['pct']>=1
    flexible=grid['maxpct']>=1
    assert np.all(cross['early_oracle'][flexible]==0)
    assert np.all(cross['early_w'][flexible]==0)
    assert np.all(cross['early_pct'][flexible]<0)
    results['native_pass_ages']=dict(
        n=int(valid.sum()),reverse_pct=extrema(cross['early_pct'][valid]),
        forward_pct=extrema(cross['late_pct'][valid]),
        only2017=extrema(cross['only2017'][valid]),
        all_optimizers=int(flexible.sum()),flex_reverse_pct=extrema(cross['early_pct'][flexible]),
        flex_forward_pct=extrema(cross['late_pct'][flexible]),
        no44140=extrema(single['pct'][valid]),no44022=extrema(second['pct'][valid[50459:51179]]),
        neither=extrema(both['pct'][valid[50459:51179]]),
        no44140_opt=extrema(single['oracle'][valid]),
        no44022_opt=extrema(second['oracle'][valid[50459:51179]]),
        neither_opt=extrema(both['oracle'][valid[50459:51179]]))
    keep=set(range(30000,90000,1000))|{30001,89999,80488,80458,81178,81179,61900,63668,81459}
    for vals in series.values():
        for edge in (np.argmin(vals),np.argmax(vals)):
            for pos in (-1,0,1):
                if 0<=edge+pos<60000:keep.add(int(30000+edge+pos))
    for mask in (valid,flexible):
        for edge in np.flatnonzero(np.diff(mask)):
            keep.update(int(30000+edge+i)for i in (0,1))
    keep.update([int(p) for p in json.loads((root/'curve.json').read_text())['checks']['oracle_checked']])
    table=archives(late,early,osf)
    src,old=prep(table,NEW),prep(table,OLD)
    assert (len(src),len(old))==(964,2112)
    err=[];derivatives=[];retrained={str(k):[]for k in range(4)}
    def near(a,b):
        error=float(abs(a-b))
        if not error<1.e-8:raise ValueError((d,a,b,error))
        err.append(error)
    no_d={}
    for d in [None,30000]:
        a=panel(src,d)
        b=panel(old,d)
        print(d,'row count',len(a),len(b),file=sys.stderr)
        no_d[str(d)]={}
        for k in range(4):
            part=a[a[:,0]!=k]
            no_d[str(d)][str(k)]=measure(part,*predictions(part))[0]
    for d in sorted(keep | set(map(int,grid['d'][flexible]))):
        j=d-30000
        a=panel(src,d);b=panel(old,d)
        assert (int(cross['early_n'][j]),int(cross['late_n'][j]))==(len(b),len(a))
        assert (int(cross['early_y'][j]),int(cross['late_y'][j]))==(sum(b[:,3]),sum(a[:,3]))
        reverse=measure(b,*predictions(b,a))
        near(reverse[0],cross['early_pct'][j])
        near(reverse[1],cross['early_oracle'][j])
        if flexible[j]:
            derivatives.append(reverse[2])
            assert reverse[2]<0
        if d in keep or valid[j]:
            z,q=predictions(a)
            late_score=measure(a,z,q)
            near(late_score[0],grid['pct'][j])
            near(late_score[1],grid['maxpct'][j])
            forward=measure(a,*predictions(a,b))
            near(forward[0],cross['late_pct'][j])
            near(forward[1],cross['late_oracle'][j])
            if d in keep:
                for i,k in enumerate(('241','245','255','259')):
                    near(measure(a,z,q,i)[1],grid['drop'+k][j])
            rem=a[a[:,1]!=44140]
            near(measure(rem,*predictions(rem))[0],single['pct'][j])
        if valid[j]:
            for i in range(4):
                sub=a[a[:,0]!=i]
                retrained[str(i)].append(measure(sub,*predictions(sub))[0])
            for ex,src2 in [([44022],second),([44022,44140],both)]:
                subset=a[~np.isin(a[:,1],ex)]
                near(measure(subset,*predictions(subset))[0],src2['pct'][d-80459])
    results.update(retrained_omit={k:extrema(v)for k,v in retrained.items()},retrained_omit_reference=no_d,
                   checks=len(err),max_error=max(err),derivatives=extrema(derivatives),
                   derivative_cases=len(derivatives),anchor_cases=len(keep))
    return results


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    arg=argparse.ArgumentParser()
    for k in ('late','early','osf','root'):arg.add_argument(k,type=Path)
    a=arg.parse_args()
    print(json.dumps(audit(a.late,a.early,a.osf,a.root),indent=1,allow_nan=False))
