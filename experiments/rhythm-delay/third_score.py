"""T-5118. Direct contrasts on the same backgrounds, including loss and recovery."""
from pathlib import Path
import csv
import sys
import numpy as np
from near_score import MS, LAGS, signs, tally, pair_counts, diff, write

HEAD = ('ms lag family drop arm plus minus both cleared added kept neither swap_plus swap_minus '
        'swap_cleared swap_added paired only_plus only_minus wrong refused lost gained '
        'vs_solo_lost vs_solo_gained bg edges')
DIRECT = 'ms lag family drop omit_clear omit_add swap_clear swap_add pair_lost pair_gain'
DETAIL = ('ms lag family removed correct only_plus only_minus wrong refused lost gained '
          'vs_solo_lost vs_solo_gained issued accurate right unilateral skew bg edges swaps '
          'sign12 sign13 sign14 sign23 sign24 sign34 RR RC RW CR CC CW WR WC WW failures')
ARMS = ('solo','full','third','near')


def complete(key,first,y,t,span,truth):
    n = len(y)
    cols = slice(2+first,4+first)
    label = y[:,:,cols]
    issued = label>=0
    err = signs(t[:,:,cols])!=signs(truth[:,None,first:first+2])
    correct = (label==[first,first+1]) & ~err.any(-1)
    state = issued.astype(int)+(issued & ~correct)
    ok = (state==1).all(-1)
    swaps = y[:,:,14+first:16+first]>=0
    records = []
    for arm,removed in enumerate((-1,0,3,4,5)):
        a,b = issued[:,arm].T
        total = tally(a)+tally(b)
        accurate = tally(issued[:,arm] & (np.abs(span[:,arm,cols]-key[0]*16)<=8))
        right = tally(correct[:,arm])
        unilateral,skew = tally(a^b),tally(a)-tally(b)
        bg,edges = (y[:,arm,:2]>=0).sum(axis=0)
        swapped = tally(swaps[:,arm])
        counts = pair_counts(state[:,arm],ok[:,0],ok[:,1])
        failures = dict(coverage=2*counts[0]<n, precision=not total or 100*right<99*total,
                        duration=not total or 100*accurate<95*total, error=100*counts[3]>n,
                        unilateral=100*unilateral>5*n, imbalance=100*abs(skew)>2*n,
                        bg=100*bg>n, edges=100*edges>n, swaps=100*swapped>4*n)
        joint = np.bincount(state[:,arm]@[3,1],minlength=9)
        assert joint.sum()==n and joint[4]==counts[0] and joint[0]==counts[4]
        errors = (issued[:,arm,:,None] & err[:,arm]).sum(axis=(0,1))
        records.append(key+[removed]+counts+[total,accurate,right,unilateral,skew,bg,edges,swapped]+
                       list(errors)+list(joint)+['|'.join(k for k,v in failures.items() if v) or 'pass'])
    return records,ok,swaps


def bootstrap(delta):
    n = len(delta)
    # Columns are D(4), D(8) and the difference in differences, in percentage points.
    x = np.column_stack((delta,delta[:,0]-delta[:,1]))*25.
    random = np.random.default_rng(60524813)
    draws = np.zeros((10000,3))
    for parity in [0,1]:
        idx = random.integers(0,n//2,size=(10000,n//2))
        for col in range(3):
            draws[:,col] += x[parity::2,col][idx].sum(axis=1)/n
    lo,hi = np.quantile(draws,[.025,.975],axis=0,method='linear')
    leave = (x.sum(0)-x)/(n-1)
    bounds = np.stack((x.mean(0),lo,hi,leave.min(0),leave.max(0)),axis=1)
    print('Effect, lower, upper, leave-one minimum and maximum in pp:')
    for name,row in zip(('D4','D8','primary'),bounds):
        print(name,*row.round(6))
    print('Low and high target strata in pp:',*[x[j::2].mean(0) for j in (0,1)])
    print('Backgrounds with positive / zero / negative primary:',
          tally(x[:,2]>0),tally(x[:,2]==0),tally(x[:,2]<0))
    print('Primary prediction:', 'held' if bounds[2,0]>=2 and lo[2]>0 else
          'against' if hi[2]<2 else 'inconclusive')
    return bounds


def score(data,split):
    stem = 'third-'+split
    y,t,s,truth = (data[key] for key in ('label','time','span','truth'))
    n = len(y)
    assert n=={'dev':12,'test':500}[split]
    assert y.shape==(n,3,2,5,18) and t.shape==y.shape+(5,)
    assert np.array_equal(y[:,:,0,0],y[:,:,1,0]) and np.array_equal(t[:,:,0,0],t[:,:,1,0])
    assert np.all(t[y>=0][:,4]-t[y>=0][:,0]==s[y>=0])
    rows,direct,details = [],[],[]
    focus = np.zeros((n,2,4),int)
    costs = {'third':[], 'near':[]}
    for d,ms in enumerate(MS):
        for l,lag in enumerate(LAGS):
            lab = y[:,d,l]
            for first,family in [(0,'W2'),(2,'P5')]:
                key = [ms,lag,family]
                records,ok,swaps = complete(key,first,lab,t[:,d,l],s[:,d,l],truth[:,d])
                details.extend(records)
                for k,slot in enumerate((4,5)):
                    close = slot-1
                    omitted = lab[:,:,6+2*first+k:10+2*first+k:2]
                    assert (omitted[:,[0,1,2,close]]>=-1).all()
                    assert (omitted[:,7-close]==-2).all()
                    issued = omitted>=0
                    full = issued[:,1]
                    for pos,arm in enumerate((0,1,2,close)):
                        tag = ARMS[pos]
                        yes = issued[:,arm]
                        change = diff(full,yes)
                        keep = tally(full & yes)
                        neither = tally(~full & ~yes)
                        assert sum(change)+keep+neither==2*n
                        record = records[arm]
                        result = key+[slot,tag]+list(yes.sum(0))+[tally(yes.all(1))]+change+[keep,neither]
                        result += list(swaps[:,arm].sum(0))+diff(swaps[:,1],swaps[:,arm])
                        result += record[4:13]+record[18:20]
                        rows.append(result)
                        if ms==202 and family=='P5':
                            focus[:,l,pos] += yes.sum(1)
                            if arm>=2:
                                passed = (100*tally(yes)<=4*n and 100*tally(swaps[:,arm])<=4*n
                                          and 100*record[9]<=2*n)
                                costs[tag].append(passed)
                                print(lag,slot,tag,'omissions swaps correct pairs lost gained pass:',
                                      tally(yes),tally(swaps[:,arm]),record[4],record[9],record[10],passed)
                    direct.append(key+[slot]+diff(issued[:,2],issued[:,close])+
                                  diff(swaps[:,2],swaps[:,close])+diff(ok[:,2],ok[:,close]))
    assert len(rows)==96 and len(direct)==24 and len(details)==60
    write(stem+'-counts.txt',HEAD,rows)
    write(stem+'-direct.txt',DIRECT,direct)
    write(stem+'-pairs.txt',DETAIL,details)
    print('Costs passed of four per edit:',[(key,sum(v)) for key,v in costs.items()])
    print('P5 202 ms, false labels per lag (solo, full, third, near):',focus.sum(0).tolist())
    bounds = bootstrap(focus[:,:,2]-focus[:,:,3])
    def lines(suffix):
        return Path(stem+'-'+suffix+'.txt').read_text(encoding='utf-8-sig').splitlines()
    assert lines('counts')==lines('independent')
    print('All 96 rows of 27 fields agree with the scalar recount.')
    # An additional run of third_verify.py can be checked automatically by redirecting
    # its complete output to third-test-verify.txt (or third-dev-verify.txt).
    if Path(stem+'-verify.txt').exists():
        check = lines('verify')
        estimates = np.array([list(map(float,row.split()[1:])) for row in check[:3]])
        np.testing.assert_allclose(estimates,bounds,rtol=0,atol=1.e-10)
        assert check[3:]==lines('direct')
        print('Independent clocks, 24 direct transitions and three estimates with all limits agree.')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ('dev','test'):
        raise SystemExit('Specify dev or test. Supply the scalar recount first.')
    with np.load('third-'+sys.argv[1]+'.npz',allow_pickle=False) as data:
        score(data,sys.argv[1])
