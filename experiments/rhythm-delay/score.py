"""T-5118. Score restored conditions and retain all refusals. Run after study.py."""
from pathlib import Path
import csv
import sys
import numpy as np

I,J=np.triu_indices(4,1)
MS=(198,200,202)
LAGS=range(-1,11)
FAMILIES=('W2','P5')
HEADER='ms delay family drop plus minus both added lost near accurate paired only_plus only_minus wrong neither gained_pairs lost_pairs bg edges swaps'
CHECKS='coverage precision duration error unilateral imbalance drop1 drop2 drop3 drop4 drop5 swaps background edges'.split()


def signs(t):
    gaps=np.diff(t,axis=-1)
    return np.sign(gaps[...,I]-gaps[...,J])


def write(path,header,rows):
    with open(path,'w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)


def counted(x):
    return int(np.count_nonzero(x))


def transitions(old,new):
    a=old>=0
    b=new>=0
    return (counted(~a & b),counted(a & ~b),counted(a & b),
            counted(~a & ~b),counted(a & b & (old!=new)))


def contrast(label):
    # Rows 19,20 and 24,25 are P5 missing slot 4 or 5 in each direction.
    selected=label[:,2,:,[19,20,24,25]].transpose(1,2,0)
    at4=selected[:,5]
    at8=selected[:,9]
    rate=(selected>=0).mean(axis=2)
    diff=rate[:,5]-rate[:,9]
    n=len(diff)
    plus,minus,shared,neither,changed=transitions(at8,at4)
    assert round(diff.sum()*4)==plus-minus
    rng=np.random.Generator(np.random.PCG64(38571241))
    reps=sum(diff[s::2][rng.integers(0,n//2,size=(10000,n//2))].sum(axis=1)
             for s in (0,1))/n
    lo,hi=np.quantile(reps,[.025,.975],method='linear')
    leave=(diff.sum()-diff)/(n-1)
    verdict='held' if diff.mean()>=.02 and lo>0 else ('against' if hi<.02 else 'inconclusive')
    print('P5 at 202 ms, missing 4 or 5 per',4*n,'in each condition')
    print('Lag -1 (absent), 0..10:',*(selected>=0).sum(axis=(0,2)))
    print('8 to 4 ms added lost both neither changed_label_among_both:',plus,minus,shared,neither,changed)
    print('4 minus 8 in pp, interval, delete-one range:',*(round(v*100,6) for v in
          (diff.mean(),lo,hi,leave.min(),leave.max())),verdict)
    print('Backgrounds with more / equal / fewer at 4:',counted(diff>0),counted(diff==0),counted(diff<0))
    print('Difference histogram (-4..4):',*np.bincount((diff*4).astype(int)+4,minlength=9))
    print('By target level, low then high (4 / 8):',
          [(counted(at4[k::2]>=0),counted(at8[k::2]>=0)) for k in (0,1)])


def summarize(data,split):
    label,time,truth,span=(data[name] for name in ('label','time','truth','span'))
    n=len(label)
    assert n=={'dev':12,'test':500}[split]
    assert label.shape==(n,3,12,30) and time.shape==label.shape+(5,)
    assert truth.shape==(n,3,8,5) and np.all(np.isin(label,[-1,0,1,2,3]))
    assert np.all((span>=3072)&(span<=3328))
    assert np.all(time[label>=0][:,4]-time[label>=0][:,0]==span[label>=0])
    contrast(label)
    complete=[]
    omissions=[]
    changes=[]
    for d,ms in enumerate(MS):
        baseline={}
        for j,lag in enumerate(LAGS):
            lab=label[:,d,j]
            present=lab>=0
            bg,edges=present[:,:2].sum(axis=0).tolist()
            other=truth[:,d,0,0,None]+16*(lag+np.array([0,41,93,140,200]))
            for f,family in zip((0,2),FAMILIES):
                key=[ms,lag,family]
                rows=slice(2+f,4+f)
                issued=present[:,rows]
                correct_form=lab[:,rows]==[f,f+1]
                err=signs(time[:,d,j,rows])!=signs(truth[:,d,f:f+2])
                correct=correct_form & ~err.any(axis=-1)
                wrong=issued & ~correct
                both=correct.all(axis=1)
                if j==0:
                    baseline[f]=both
                status=[counted(both),counted(correct[:,0]&~issued[:,1]),
                        counted(correct[:,1]&~issued[:,0]),counted(wrong.any(axis=1)),
                        counted(~issued.any(axis=1))]
                assert sum(status)==n
                gain=counted(both & ~baseline[f])
                loss=counted(~both & baseline[f])
                assert status[0]==counted(baseline[f])+gain-loss
                swaps=counted(present[:,26+f:28+f])
                counts=status+[gain,loss,bg,edges,swaps]
                total=counted(issued)
                accurate=counted(issued & (np.abs(span[:,d,j,rows]-16*ms)<=8))
                unilateral=counted(issued[:,0]^issued[:,1])
                skew=counted(issued[:,0])-counted(issued[:,1])
                fails=[2*status[0]<n,total==0 or 100*counted(correct)<99*total,
                       total==0 or 100*accurate<95*total,100*status[3]>n,
                       100*unilateral>5*n,100*abs(skew)>2*n]
                for k in range(5):
                    ids=[6+5*f+k,11+5*f+k]
                    issued_drop=present[:,ids]
                    p,m=issued_drop.sum(axis=0).tolist()
                    fails.append(100*(p+m)>4*n)
                    before=label[:,d,0][:,ids]
                    after=lab[:,ids]
                    added,lost,*_=transitions(before,after)
                    assert p+m==counted(before>=0)+added-lost
                    stamp=time[:,d,j][:,ids,k,None]
                    remaining=np.delete(truth[:,d,f:f+2],k,axis=-1)
                    near=((np.abs(stamp-other[:,None,:])<=20).any(axis=-1) &
                          (np.abs(stamp-remaining)>20).all(axis=-1) & (lag>=0))
                    ok=np.abs(span[:,d,j][:,ids]-16*ms)<=8
                    metrics=[p,m,counted(issued_drop.all(axis=1)),added,lost,
                             counted(issued_drop & near),counted(issued_drop & ok)]
                    omissions.append(key+[k+1]+metrics+counts)
                    for origin in sorted({0,max(0,j-1),9 if j==5 else 0}):
                        old=label[:,d,origin][:,ids]
                        changes.append([ms,LAGS[origin],lag,family,k+1]+list(transitions(old,after)))
                fails.extend([100*swaps>4*n,100*bg>n,100*edges>n])
                assert len(fails)==len(CHECKS)
                # Cross-tabulation in the order refused, correct, wrong for each direction.
                state=correct.astype(int)+2*wrong
                joint=np.bincount(3*state[:,0]+state[:,1],minlength=9)
                failed='|'.join(c for c,bad in zip(CHECKS,fails) if bad)
                complete.append(key+counts+[total,counted(correct),accurate,unilateral,skew,
                                counted(issued & ~correct_form),counted(issued & err.any(axis=-1))]
                                +list((issued[:,:,None]&err).sum(axis=(0,1)))+list(joint)+[failed or 'pass'])
    assert len(omissions)==360 and len(complete)==72
    print('Cells meeting all pilot diagnostics:',sum(row[-1]=='pass' for row in complete),'of 72')
    print('Deletion violations:',sum(100*(r[4]+r[5])>4*n for r in omissions),'of 360')
    write(split+'-omissions.txt',HEADER,omissions)
    write(split+'-pairs.txt','ms delay family paired only_plus only_minus wrong neither gained_pairs lost_pairs bg edges swaps '
          'issued correct accurate unilateral skew form_errors order_errors e12 e13 e14 e23 e24 e34 RR RC RW CR CC CW WR WC WW diagnostic',complete)
    write(split+'-changes.txt','ms from_delay to_delay family drop added lost both neither switched',changes)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ('dev','test'):
        raise SystemExit('Specify dev or test and enable assertions.')
    split=sys.argv[1]
    with np.load(Path(split+'.npz'),allow_pickle=False) as data:
        summarize(data,split)
