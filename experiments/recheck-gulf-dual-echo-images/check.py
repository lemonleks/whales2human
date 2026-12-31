"""Independent opportunity sweep and exact verification of published certificates."""
import itertools
import math
import re
import runpy
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCORER = runpy.run_path(str(HERE / "score.py"))
C = 1450
MILLION = 10**6


def qualifying(fit, height):
    if fit.slope < F(3,10):
        return False
    start, end = fit.lag-30*fit.slope+3, fit.lag+30*fit.slope-3
    if start <= 6 or end <= start or (end+6)*C >= 2000*height:
        return False
    with localcontext() as ctx:
        ctx.prec = 45
        exponent = (Decimal(120)*C/(C-2))/(2*height)
        ratio = end/start
        return Decimal(ratio.numerator)/ratio.denominator > exponent.exp()


def replay_opportunities(dates, bottom, fits):
    # Mirror the parent comparisons using centers with shift-adjusted cutoffs.
    offsets = [m for m in range(-2880,3241,180) if abs(m)>=900]
    state = {}
    for i in sorted(fits):
        for m in [0,*offsets]:
            prior = [f.slope for f in fits[i] if m-930 < f.t <= m-30]
            direction = sum(s >= F(3,10) for s in prior)-sum(s <= F(-3,10) for s in prior)
            state[i,m] = (F(direction,len(prior)+3),
                          F(sum(m-390 < f.t <= m-30 for f in fits[i])))
    scale = []
    for j in (0,1):
        reference = [state[i,m][j] for i in fits for m in offsets]
        n = len(reference)
        scale.append(sum(v*v for v in reference)/n-(sum(reference)/n)**2)

    groups = {i: i for i in dates}
    for first, second in itertools.combinations(sorted(dates), 2):
        if dates[first] & dates[second] and groups[first] != groups[second]:
            remove, keep = max(groups[first],groups[second]), min(groups[first],groups[second])
            groups = {i: keep if identifier == remove else identifier for i, identifier in groups.items()}

    all_pairs = {}
    pair_type = SCORER["Pair"]
    for i, rows in fits.items():
        def distance(m):
            return sum((x-y)**2/v for x, y, v in zip(state[i,0], state[i,m], scale) if v)
        controls = sorted(offsets, key=lambda m: (distance(m),m))[:3]
        admitted = sorted((f for f in rows if qualifying(f, bottom[i]-10)), key=lambda f: (f.t,f.row))
        for high_index, newer in enumerate(admitted):
            for earlier in reversed(admitted[:high_index]):
                if newer.t-earlier.t > 30:
                    break
                for m in [0,*controls]:
                    if not (m+360 < earlier.t <= newer.t <= m+1080):
                        continue
                    start = max(m+360,newer.t-30)
                    end = min(m+1080,earlier.t+30)
                    if end-start < 30:
                        continue
                    signed_start = earlier.at(start)-newer.at(start)
                    signed_end = earlier.at(end)-newer.at(end)
                    if min(signed_start,signed_end)>28:
                        low, high = newer,earlier
                    elif max(signed_start,signed_end)<-28:
                        low, high = earlier,newer
                    else:
                        continue
                    pair = pair_type(i,low,high,start,end)
                    all_pairs[i,m,low.row,high.row] = pair
    return all_pairs, groups


def sq(span):
    x,y = span
    return (0 if x<=0<=y else min(x*x,y*y), max(x*x,y*y))


def rects(lags, a, b, depth):
    """Independent interval inversion using signed corner extrema."""
    size = F(3*C,4000)
    lmin, hmin = [(lag-3)*F(C,1000) for lag in lags]
    if lmin > abs(a) or hmin > abs(b) or hmin-lmin-8*size > abs(b-a):
        return []
    rectangles = []
    for i,j in itertools.product(range(8),repeat=2):
        x,y = lmin+i*size,hmin+j*size
        xx,yy = x+size,y+size
        if x>abs(a) or y>abs(b) or y-xx>abs(b-a) or x-yy>abs(b-a):
            continue
        det = [b*p-a*q for p,q in itertools.product((x,xx),(y,yy))]
        bot,top = min(det),max(det)
        if bot<=0<=top:
            rectangles.append((None,None,10-depth,10))
            continue
        numer_d = []
        numer_u = []
        for p,q in itertools.product((x,xx),(y,yy)):
            k = (a*a-p*p)/2
            l = (b*b-q*q)/2
            numer_d.append(b*k-a*l)
        # Independent enclosure must not impose that a multiplier and the
        # other lag's square occur at the same interval corner.
        ka = [(a*a-p*p)/2 for p in (x,xx)]
        kb = [(b*b-q*q)/2 for q in (y,yy)]
        first = [p*k for p,k in itertools.product((x,xx),kb)]
        second = [q*k for q,k in itertools.product((y,yy),ka)]
        numer_u = [min(first)-max(second),max(first)-min(second)]
        dd = [n/k for n,k in itertools.product((min(numer_d),max(numer_d)),(bot,top))]
        uu = [n/k for n,k in itertools.product(numer_u,(bot,top))]
        dlo,dhi = max(0,min(dd)),max(dd)
        ulo,uhi = max(10-depth,min(uu)),min(10,max(uu))
        if dlo>dhi or ulo>uhi:
            continue
        u2min,u2max = sq((ulo,uhi))
        qlo,qhi = max(0,dlo*dlo-u2max),dhi*dhi-u2min
        if qhi < 0:
            continue
        roots = []
        for index,q in enumerate((qlo,qhi)):
            v = F(math.isqrt((q*MILLION*MILLION)//1),MILLION)
            roots.append(v+F(1,MILLION) if index and v*v!=q else v)
        rectangles.append((*roots,ulo,uhi))
    return rectangles


def axis_gap(lo, hi, left, right):
    if lo is None or left is None:
        return 0
    return max(lo-right,left-hi,0)


def check_exclusions(pair, depth, assignment_codes):
    images = [-2*(depth-10),20,-2*depth,2*depth]
    bound = F(2*C*pair.duration,C-2)**2
    for (a,b),code in zip(itertools.permutations(images,2),assignment_codes,strict=True):
        if code not in "EM":
            continue
        left = rects(pair.lags(pair.start),a,b,depth)
        right = rects(pair.lags(pair.end),a,b,depth)
        if not left or not right:
            continue
        if code == "E":
            raise ValueError("Independent inversion did not certify endpoint exclusion")
        for (r0,r1,z0,z1),(rr0,rr1,zz0,zz1) in itertools.product(left,right):
            if axis_gap(r0,r1,rr0,rr1)**2+axis_gap(z0,z1,zz0,zz1)**2 <= bound:
                raise ValueError("Independent inversion did not certify motion exclusion")


def as_decimal(f):
    return Decimal(f.numerator)/f.denominator


def verify_witness(pair, depth, images):
    # Solve the linear equations by eliminating u first, separately from the
    # scorer, then check the rounded witness via high-precision path lengths.
    a,b = images
    with localcontext() as ctx:
        ctx.prec = 60
        coords = []
        for t in (pair.start,pair.end):
            x,y = (v*F(C,1000) for v in pair.lags(t))
            q1,q2 = (a*a-x*x)/2,(b*b-y*y)/2
            d = (q2-b*q1/a)/(y-b*x/a)
            u = (q1-d*x)/a
            rsq = d*d-u*u
            if not (d>=0 and rsq>=0 and 10-depth<=u<=10):
                raise ValueError("Invalid central physical state")
            scaled = rsq * 10**6
            r = math.isqrt(scaled.numerator//scaled.denominator)
            coords.append((F(r,1000), F((1000*u)//1,1000)))
        (r0,u0),(r1,u1) = coords
        dr,du = r1-r0,u1-u0
        if dr*dr+du*du>F(2*C*pair.duration,C+2)**2:
            raise ValueError("Witness exceeds allowed speed")
        slots = 8*pair.duration
        for i in range(slots+1):
            r,u = (as_decimal(v+w*F(i,slots)) for v,w in ((r0,dr),(u0,du)))
            direct = (r*r+u*u).sqrt()
            t = pair.start+F(i,8)
            for image,fit in zip(images,(pair.low,pair.high)):
                delay = ((r*r+(u-image)**2).sqrt()-direct)*1000/C
                error = abs(delay-as_decimal(fit.at(t)))
                allowance = as_decimal(3-(F(4000,C)+abs(fit.slope))/16)
                # Conservative guard remains much larger than arithmetic error.
                if error+Decimal("1e-25") > allowance:
                    raise ValueError("Independent path witness exceeds tolerance")


def synthetic():
    fit,pair_type = (SCORER[k] for k in ("Fit","Pair"))
    def lag(r, u, image):
        return F(round(1000*(math.hypot(r,u-image)-math.hypot(r,u))/C,6))
    rows = []
    for i,image in enumerate((-1350,1370),1):
        first,last = lag(1000,-400,image),lag(950,-400,image)
        rows.append(fit(i,30,(first+last)/2,(last-first)/60))
    low,high = sorted(rows,key=lambda f:f.lag)
    pair = pair_type(0,low,high,0,60)
    if pair.duration < 30 or any(high.at(t)-low.at(t)<=28 for t in (0,60)):
        raise ValueError("Planted witness fails the gap and overlap rules")
    images = (-1350,1370) if low.row==1 else (1370,-1350)
    if not SCORER["witness"](pair,*images,685):
        raise ValueError("Planted image paths failed the scorer")
    verify_witness(pair,685,images)
    if rects(pair.lags(pair.start),-1350,-1370,685):
        raise ValueError("Impossible neighboring images passed the triangle screen")
    print("Synthetic common-source witness and incompatible neighboring images verified.")


def main():
    synthetic()
    dates,bottom,fits = SCORER["panel"](SCORER["read_inputs"]())
    pairs,groups = replay_opportunities(dates,bottom,fits)
    observed = set()
    classifications = Counter()
    verified = {}
    pattern = re.compile(r"pair (call|control) group=(\d+) id=(\d+) moment=(-?\d+) rows=(\d+),(\d+) "
                         r"overlap=(-?\d+),(-?\d+) ([a-z-]+) separate=([01]) ([EMW?]{12}) images=([-\d,]+)")
    for line in (HERE/"results.txt").read_text(encoding="utf-8").splitlines():
        if not line.startswith("pair "):
            continue
        match = pattern.fullmatch(line)
        if not match:
            raise ValueError(line)
        arm, group,i,m,low,high,start,end,label,separate,codes,images = match.groups()
        i,m,low,high,start,end = map(int,(i,m,low,high,start,end))
        key = i,m,low,high
        pair = pairs[key]
        if key in observed or int(group)!=groups[i] or (pair.start-m,pair.end-m)!=(start,end):
            raise ValueError(f"Incorrect opportunity {key}")
        if arm!=("control" if m else "call"):
            raise ValueError("Incorrect arm")
        observed.add(key)
        classifications[arm,label] += 1
        expected_label = ("witnessed" if "W" in codes else "endpoint-excluded" if set(codes)=={"E"}
                          else "motion-excluded" if set(codes)<={"E","M"} else "unresolved")
        if expected_label!=label:
            raise ValueError("Assignment certificates do not justify the pair classification")
        surface = all(0<=f.at(pair.start)<=f.at(pair.end)<=F(2000*(bottom[i]-10),C)
                      and max(0,f.at(pair.end)-f.at(pair.start)-6)*F(C,2000)
                          <= F(2*C*pair.duration,C-2) for f in (pair.low,pair.high))
        if surface!=bool(int(separate)):
            raise ValueError("Independent surface construction mismatch")
        if pair not in verified:
            if label=="witnessed":
                if tuple(map(int,images.split(","))) != tuple(itertools.permutations(
                        (-2*(bottom[i]-10),20,-2*bottom[i],2*bottom[i]),2))[codes.index("W")]:
                    raise ValueError("Incorrect witness image label")
                verify_witness(pair,bottom[i],tuple(map(int,images.split(","))))
            if label in ("endpoint-excluded","motion-excluded"):
                check_exclusions(pair,bottom[i],codes)
            verified[pair] = codes
        elif codes != verified[pair]:
            raise ValueError("Inconsistent repeat pair certificates")
    if set(pairs)!=observed or len(observed)!=473 or len(set(groups.values()))!=59:
        raise ValueError(f"Opportunity coverage mismatch: {len(observed)} vs {len(pairs)}")
    print(f"Independent sweep matched all {len(observed)} pair appearances across 59 date components.")
    print(f"Independently checked certificates for {len(verified)} distinct pair/overlap keys.")
    for (arm,label),count in sorted(classifications.items()):
        print(f"{arm} {label}: {count}")


if __name__=="__main__":
    main()
