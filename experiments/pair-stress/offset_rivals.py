"""T-5051. Check the all-partner ceiling without merging or querying row intervals."""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from offset_check import H, R, versions, marks, screen


def check(rows, parents):
    # Simultaneous event count, with a separate occupancy counter per row.
    a, b = screen(rows,parents,False)
    original = [(k,j,x) for k,row in enumerate(rows,2) if row['Tag']=='sw090a'
                for j,x in enumerate(marks(row))]
    target = list(marks(rows[2452-2]))
    unit = lcm(*(t.denominator for t in a+[z for _,_,z in original]+target+sum(b,[])))
    scale = unit*R.denominator*H.denominator
    def integer(q):
        q *= scale
        assert q.denominator==1
        return q.numerator
    def box(y):
        return integer(y),integer(H+R*abs(y-target[0]))
    events=[]
    xs=list(map(integer,a))
    # Start at 2*l and end at 2*r+1 to include ties at the same endpoint.
    for key,seq in enumerate(b,1):
        for y in seq:
            t,w=box(y)
            for x in xs:
                events.extend(((2*(x-t-w),key),(2*(x-t+w)+1,-key)))
    kinds=len(b)
    for j,y in enumerate(target):
        t,w=box(y)
        for k,i,x in original:
            z=integer(x)-t
            key=kinds+1+(j if (k,i)==(2164,j+1) else len(target))
            events.extend(((2*(z-w),key),(2*(z+w)+1,-key)))
    used=[0]*(kinds+len(target)+2)
    votes=shift=0
    oldbest=newbest=-1
    for tick,signed in sorted(events):
        key=abs(signed)
        change=1 if signed>0 else -1
        used[key]+=change
        transition=int(used[key]==1) if change==1 else -int(used[key]==0)
        if key<=kinds:
            votes+=transition
        elif key<kinds+1+len(target):
            shift+=transition
        if used[-1] and votes>oldbest:
            oldbest=votes
        if shift==len(target) and votes>newbest:
            newbest=votes
    assert not any(used)
    print('rows',kinds,'marks',len(a),sum(map(len,b)),'candidates',len(original)*len(target),
          'all intended',newbest,'one or more rivals',oldbest)
    assert (newbest,oldbest)==(43,38)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for name,rows,parents in versions(Path(sys.argv[1])):
        if name in ('sum','s01'):
            print(name)
            check(rows,parents)
