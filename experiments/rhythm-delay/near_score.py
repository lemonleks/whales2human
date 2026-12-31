"""T-5118. Paired changes for one missing target pulse and one removed competitor."""
from pathlib import Path
import csv
import sys
import numpy as np

LAGS = (4,8)
MS = (198,200,202)
HEAD = ('ms lag family drop order pulse1 pulse2 pulse3 pulse4 pulse5 solo before after '
        'cleared added kept neither pairs_solo pairs_before pairs_after lost gained '
        'after_vs_solo_lost after_vs_solo_gained only_plus only_minus wrong refused')
PAIR = ('ms lag family removed correct only_plus only_minus wrong refused lost gained '
        'vs_solo_lost vs_solo_gained issued accurate right unilateral skew bg edges swaps '
        'sign12 sign13 sign14 sign23 sign24 sign34 RR RC RW CR CC CW WR WC WW failures')
LEFT,RIGHT = np.triu_indices(4,1)


def signs(t):
    x = np.diff(t,axis=-1)
    return np.sign(x[...,LEFT]-x[...,RIGHT])


def write(path,header,rows):
    with open(path,'w',encoding='utf-8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            assert len(row)==len(header.split())
            writer.writerow(row)


def tally(x):
    return int(np.count_nonzero(x))


def diff(old,new):
    return [tally(old & ~new),tally(new & ~old)]


def pair_counts(state,solo,before):
    # State 0 refusal, 1 correct report, 2 erroneous report.
    both = (state==1).all(-1)
    first,second = state.T
    result = [tally(both),tally((first==1)&(second==0)),tally((first==0)&(second==1)),
              tally((state==2).any(-1)),tally((state==0).all(-1))]
    assert sum(result)==len(state)
    return result+diff(before,both)+diff(solo,both)


def full_table(key,first,y,t,span,truth):
    n = len(y)
    positions = slice(2+first,4+first)
    forms = y[:,:,positions]
    issued = forms>=0
    err = signs(t[:,:,positions])!=signs(truth[:,None,first:first+2])
    exact = (forms==[first,first+1]) & ~err.any(-1)
    state = issued.astype(int)+(issued & ~exact)
    success = (state==1).all(-1)
    solo,old = success[:,:2].T
    table = []
    for arm in range(7):
        a,b = issued[:,arm].T
        total = tally(a)+tally(b)
        accurate = tally(issued[:,arm] & (np.abs(span[:,arm,positions]-key[0]*16)<=8))
        right = tally(exact[:,arm])
        unilateral = tally(a^b)
        skew = tally(a)-tally(b)
        bg,edges = (y[:,arm,:2]>=0).sum(axis=0)
        swaps = tally(y[:,arm,26+first:28+first]>=0)
        counts = pair_counts(state[:,arm],solo,old)
        failures = dict(coverage=2*counts[0]<n, precision=not total or 100*right<99*total,
                        duration=not total or 100*accurate<95*total, error=100*counts[3]>n,
                        unilateral=100*unilateral>5*n, imbalance=100*abs(skew)>2*n,
                        bg=100*bg>n, edges=100*edges>n, swaps=100*swaps>4*n)
        joint = np.bincount(state[:,arm]@[3,1],minlength=9)
        sign_errors = (issued[:,arm,:,None] & err[:,arm]).sum(axis=(0,1))
        table.append(key+[arm-1]+counts+[total,accurate,right,unilateral,skew,bg,edges,swaps]+
                     list(sign_errors)+list(joint)+['|'.join(k for k,v in failures.items() if v) or 'pass'])
    return table,state,solo,old


def summarize(data,split):
    y,t,span,truth = (data[k] for k in ('label','time','span','truth'))
    n = len(y)
    assert n=={'dev':12,'test':500}[split]
    assert y.shape==(n,3,2,7,30) and t.shape==y.shape+(5,)
    assert np.array_equal(y[:,:,0,0],y[:,:,1,0])
    assert np.array_equal(t[:,:,0,0],t[:,:,1,0])
    assert np.all(t[y>=0][:,4]-t[y>=0][:,0]==span[y>=0])
    ids = np.arange(n)
    focus = np.zeros((n,2,3),int)
    deletion,paired = [],[]
    breached = []
    for d,ms in enumerate(MS):
        for l,lag in enumerate(LAGS):
            lab = y[:,d,l]
            for first,family in [(0,'W2'),(2,'P5')]:
                key = [ms,lag,family]
                table,state,solo,before = full_table(key,first,lab,t[:,d,l],span[:,d,l],truth[:,d])
                paired.extend(table)
                for k in range(5):
                    block = []
                    for j,order in enumerate(('+','-')):
                        row = 6+5*(first+j)+k
                        arm = lab[:,2:,row]!=-2
                        assert (arm.sum(axis=1)==1).all()
                        cut = arm.argmax(axis=1)+2
                        base = lab[:,0,row]>=0
                        old = lab[:,1,row]>=0
                        new = lab[ids,cut,row]>=0
                        post = pair_counts(state[ids,cut],solo,before)
                        line = key+[k+1,order]+list(arm.sum(0))+[tally(base),tally(old),tally(new)]
                        line += diff(old,new)+[tally(old&new),tally(~old&~new)]
                        line += [tally(solo),tally(before),post[0]]+post[5:]+post[1:5]
                        deletion.append(line)
                        block.append(line)
                        if d==2 and first==2 and k>=3:
                            assert np.all(cut==k+2)
                            focus[:,l] += np.column_stack((base,old,new))
                    remaining = sum(x[12] for x in block)
                    if 100*remaining>4*n:
                        breached.append((ms,lag,family,k+1))
                    if d==2 and first==2 and k>=3:
                        assert block[0][17:]==block[1][17:]
                        print('lag,slot, before,after, cleared,added,kept, pairs before,after,lost,gained, trade-off:',
                              lag,k+1,*(sum(x[col] for x in block) for col in range(11,16)),
                              *block[0][18:22],
                              'pass' if 100*remaining<=4*n and 100*block[0][20]<=2*n else 'fail')
    assert len(deletion)==120 and len(paired)==84
    stem = 'near-'+split
    write(stem+'-counts.txt',HEAD,deletion)
    write(stem+'-pairs.txt',PAIR,paired)
    print('Residual deletion budget violations',len(breached),'of 60')
    print('Counts by lag, columns solo/full/removed',focus.sum(0).tolist())
    print('False reports per lag, before and after across all omissions',
          [[sum(r[i] for r in deletion if r[1]==lag) for i in (11,12)] for lag in LAGS])
    reductions = (focus[:,:,1]-focus[:,:,2])/4
    a,b = reductions.T
    values = np.column_stack((a,b,a-b,(focus[:,0,2]-focus[:,1,2])/4))
    rng = np.random.Generator(np.random.PCG64(47480613))
    boot = np.zeros((10000,4))
    for group in (0,1):
        idx = rng.integers(0,n//2,size=(10000,n//2))
        for col in range(4):
            boot[:,col] += values[group::2,col][idx].sum(axis=1)/n
    lo,hi = np.quantile(boot,[.025,.975],axis=0,method='linear')
    leave = (values.sum(0)-values)/(n-1)
    out = np.vstack((values.mean(0),lo,hi,leave.min(0),leave.max(0))).T*100
    print('Percentage points, percentile interval, leave-one range')
    for s,r in zip(('R4','R8','primary','residual'),out):
        print(s,*r.round(6))
    print('Primary prediction:', 'held' if out[2,0]>=2 and lo[2]>0 else
          'against' if hi[2]<.02 else 'inconclusive')
    print('Positive, tied, negative background differences:',
          tally(a>b),tally(a==b),tally(a<b))
    print('By target level, low then high in pp:',*[values[h::2].mean(0)*100 for h in (0,1)])
    with Path(stem+'-independent.txt').open(encoding='utf-8-sig',newline='') as independent:
        with Path(stem+'-counts.txt').open(encoding='utf-8',newline='') as main:
            assert list(csv.reader(main))==list(csv.reader(independent))
    print('All 120 rows of 28 fields match the separate scalar recount.')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ('dev','test'):
        raise SystemExit('Specify dev or test. Run near_check.py first.')
    name = sys.argv[1]
    with np.load('near-'+name+'.npz',allow_pickle=False) as data:
        summarize(data,name)
