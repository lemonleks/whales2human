"""Post-score opportunity audit. See pair-plan.md for chronology."""
from collections import Counter, defaultdict
from math import fsum, log, prod
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import verify


def change(model, day, pre, position):
    """Replace one likelihood factor, leaving the full-model support unchanged."""
    keys, markers, _, controls, dates, dist = model
    keep = set(keys)-markers-controls-set(pre)
    x = pre[position]
    pool = markers if x in markers else controls
    prior = score.context(day, dates)
    weights = {}
    for c, p in dist.items():
        joint = prod(p.get(k, p[k[0],""]) for k in pre)
        ratio = fsum(p[k] for k in pool if k[0] == x[0])/p[x]
        weights[c] = prior[c]*(joint*ratio)**(1/len(pre))
    values = {k: fsum(weights[c]*p[k] for c,p in dist.items()) for k in keep}
    norm = fsum(values.values())
    return {k:v/norm for k,v in values.items()}


def independent_pairs(pre, reference, mass):
    _, marks, diverse, controls, _, _ = reference
    found = set()
    for i, x in enumerate(pre):
        if x not in diverse:
            continue
        options = [k for k in controls if x[0] == k[0]]
        if len(options) < 2:
            continue
        for j, k in enumerate(pre):
            if k in options and mass[x]/2 <= mass[k] <= mass[x]*2:
                found.add((i,j))
    return found


def printed_omissions(data):
    """Use only the published date rows, printed to 12 decimal places."""
    table = Path(__file__).with_name("score.txt").read_text().splitlines()
    for section,expected in zip(("PRIMARY","SPECIFICITY"),score.summary(data),strict=True):
        lines = table[table.index(section)+2:table.index(section)+2+len(data)]
        by_year = defaultdict(list)
        region = {}
        for line in lines:
            day,area,*points = line.split()
            if points[-1] != "abstain":
                by_year[day[:4]].append(float(points[-1]))
                region[day[:4]] = area
        print(section,"omitted campaign and gain")
        for drop in sorted(by_year):
            areas = defaultdict(list)
            for y,vals in by_year.items():
                if y != drop:
                    areas[region[y]].append(fmean(vals))
            result = fmean(fmean(v) for v in areas.values())
            direct = score.group_mean([(region[y],y,v) for y,v in expected[2].items()
                                       if y != drop],0)
            assert abs(result-fmean(v[-1] for v in direct.values()))<1e-10
            print(drop,f"{result:+.12f}")


def main(source):
    raw, panels, areas, days, targets = score.inventory(source)
    db = verify.ingest(source)
    data = score.run(source)
    printed_omissions(data)
    total = Counter()
    gains = []
    print("date matched_pairs mean_gain")
    for (loc,y),by_day in sorted(targets.items(), key=lambda x:x[0][1]):
        freq = score.train(raw,panels,areas,days,loc,y,mass_only=True)
        other = verify.reference(db,loc,int(y))
        second = verify.reference(db,loc,int(y),mass_only=True)
        assert freq == second
        for day,(before,after) in by_day.items():
            _,_,_,_,_,nm,nc,scored,_,model = data[day]
            keys,marks,_,controls,_,_ = model
            pre = [score.token(raw[i]) for i in before]
            late = [score.token(raw[i]) for i in after]
            total.update(markers=nm,controls=nc,marker_days=int(nm>0),control_days=int(nc>0))
            total["post_marker"] += sum(k in marks for k in late)
            total["post_repeat"] += sum(k not in marks and k in pre for k in late)
            total["extra_control"] += len(scored[0])-len(scored[1])
            for j in (0,1):
                total["unseen_"+str(j)] += sum(score.token(raw[i]) not in freq for i in scored[j])
            if not scored[1]:
                continue
            total["both_on_scored_dates"] += int(bool(nm and nc))
            pairs = set()
            for n in range(3,11):
                m = {k for k in marks if k[0]==n}
                u = {k for k in controls if k[0]==n}
                if min(len(m),len(u))<2:
                    continue
                for i,x in enumerate(pre):
                    for j,k in enumerate(pre):
                        if x in m and k in u and max(freq[x],freq[k])<=2*min(freq[x],freq[k]):
                            pairs.add((i,j))
            assert pairs == independent_pairs(pre,other,second)
            if not pairs:
                continue
            losses = {}
            for i in sorted({p for pair in pairs for p in pair}):
                q = change(model,day,pre,i)
                h = marks if pre[i] in marks else controls
                again = verify.distribution(other,pre,day,True,h,only=i)
                verify.same(q,again)
                output = [score.token(raw[t]) for t in scored[1]]
                losses[i] = -fmean(log(q.get(k,q[k[0],""])) for k in output)
                verify_loss = -sum(log(again[k if k in freq else (k[0],"")])
                                   for k in output)/len(output)
                assert abs(losses[i]-verify_loss)<1e-10
            gain = fmean(losses[i]-losses[j] for i,j in pairs)
            print(day,len(pairs),f"{gain:+.12f}")
            gains.append((loc,y,gain))
    for label,value in sorted(total.items()):
        print(label,value)
    if not gains:
        print("No covered dates. Inconclusive.")
        return
    blocks = defaultdict(list)
    for loc,y,v in gains:
        blocks[loc,y].append(v)
    region = defaultdict(list)
    for (loc,y),values in blocks.items():
        region[loc].append(fmean(values))
        print("campaign",y,f"{fmean(values):+.12f}")
    results = [fmean(s) for s in region.values()]
    print("dates campaigns areas",len(gains),len(blocks),len(region))
    print("equal areas",f"{fmean(results):+.12f}")
    print("inconclusive" if len(region)<3 or len(blocks)<5 else
          "positive throughout" if min(results)>0 else "failed")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Pass S02 v2 with assertions enabled")
    main(Path(sys.argv[1]))
