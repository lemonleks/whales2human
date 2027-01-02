"""Pacific prefix forecast, T-1334. Standard library only, no row output."""
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction
from hashlib import sha256
from math import exp, fsum, log
from pathlib import Path
from statistics import fmean
import calendar
import csv
import sys

CLOCK = Path(__file__).resolve().parents[1] / "pacific-clock/times.csv"
SOURCE_HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLOCK_HASH = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
CLANS = set("FP PALI PO REG RI SH SI".split())
OTHER = {(n, "") for n in range(3, 11)}


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check release and line endings for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return [{k: v.strip() for k, v in row.items()} for row in csv.DictReader(src)]


def known(s):
    return s.upper() not in ("", "NA", "#N/A", "NAN")


def valid(r):
    try:
        d = date.fromisoformat(r["date"])
        return d.isoformat() == r["date"] and d.year == int(r["year"])
    except ValueError:
        return False


def token(r):
    n = int(r["nclicks"])
    if 3 <= n <= 10 and known(r["coda_type"]):
        return n, r["coda_type"]


def inventory(source):
    raw = read(Path(source), SOURCE_HASH)
    clock = read(CLOCK, CLOCK_HASH)
    assert len(raw) == 24237 and len(clock) == len({x["row"] for x in clock}) == 16219
    panels, areas, days, years = (defaultdict(set) for _ in range(4))
    bad = set()
    for i, r in enumerate(raw):
        g, d = r["grpvar"], r["date"]
        if valid(r) and known(g):
            panels[d, g].add(i)
            areas[r["loc"]].add(g)
            days[d].add(g)
            years[g].add(d[:4])
    assert all(len(s) == 1 for s in years.values())
    for (d, g), ids in panels.items():
        if len({raw[i]["coda_number"] for i in ids}) < len(ids):
            bad.add(d)
    timed = defaultdict(list)
    for z in clock:
        i = int(z["row"])-1
        assert 0 <= i < len(raw)
        r = raw[i]
        assert z["coda_number"] == r["coda_number"]
        d = r["date"]
        if (z["step_s"] != "1" or z["gaps"] != "same" or z["note"] or z["time"][:10] != d
                or d[:4] in ("2013", "2014") or "1992-06" <= d[:7] <= "1993-04"):
            bad.add(d)
        if valid(r) and known(r["loc"]) and known(r["grpvar"]) and token(r):
            timed[d].append((datetime.fromisoformat(z["time"]), i))
    targets = defaultdict(dict)
    eligible = []
    for d, events in sorted(timed.items()):
        group = {(raw[i]["loc"], raw[i]["grpvar"]) for _, i in events}
        if d in bad or len(group) != 1:
            continue
        eligible.append(len(events))
        if len(events) < 10:
            continue
        events.sort()
        cutoff = events[9][0]
        pre = [i for t, i in events if t <= cutoff]
        post = [i for t, i in events if (t-cutoff).total_seconds() > 300]
        if len(post) >= 10:
            loc, _ = group.pop()
            targets[loc, d[:4]][d] = (pre, post)
    assert (len(eligible), sum(n >= 10 for n in eligible)) == (73, 67)
    assert sum(map(len, targets.values())) == 51 and len(targets) == 7
    return raw, panels, areas, days, targets


def train(raw, panels, areas, days, loc, year, *, mass_only=False):
    units = defaultdict(lambda: defaultdict(list))
    for (d, g), ids in sorted(panels.items()):
        if d[:4] == year or not days[d].isdisjoint(areas[loc]):
            continue
        # The target area and every day carrying one of its repertoires are out.
        rows = [raw[i] for i in sorted(ids)]
        labels = {(r["loc"], r["clan_name"]) for r in rows}
        if len(labels) != 1:
            continue
        a, c = labels.pop()
        assert a != loc
        numbers = {r["coda_number"] for r in rows}
        h = [token(r) for r in rows if token(r)]
        if (known(a) and c in CLANS and len(numbers) == len(rows)
                and all(map(known, numbers)) and len(h) >= 10):
            units[c, a, d[:4]][d].append(h)
    w, dates = defaultdict(Counter), defaultdict(Counter)
    used, campaigns = defaultdict(set), defaultdict(set)
    for (c, a, y), by_day in sorted(units.items()):
        for d, lists in by_day.items():
            dates[c][d] += Fraction(1, len(by_day))
            for h in lists:
                for k, n in Counter(h).items():
                    w[c][k] += Fraction(n, len(by_day)*len(lists)*len(h))
                    used[c, k].add(d)
                    campaigns[c, k].add((a, y))
    mass = sum(w.values(), Counter())
    if mass_only:
        return dict(mass)
    markers = {k for c in w for k, n in w[c].items()
               if 5*n >= 4*mass[k] and len(used[c,k]) >= 5 and len(campaigns[c,k]) >= 2}
    diverse = {k for k in markers if any(j != k and j[0] == k[0] for j in markers)}
    controls = set()
    for k in diverse:
        pool = [(max(mass[j],mass[k])/min(mass[j],mass[k]), j) for j in mass.keys()-markers
                if k[0] == j[0] and mass[j]/2 <= mass[k] <= 2*mass[j]]
        controls.update(j for _, j in sorted(pool)[:2])
    vocab = sorted(set(mass) | OTHER)
    p = {c: {k: float((w[c][k] + Fraction(1, len(vocab))) / (sum(dates[c].values())+1))
             for k in vocab} for c in sorted(w)}
    assert all(abs(fsum(v.values())-1) < 1e-12 for v in p.values())
    return vocab, markers, diverse, controls, dates, p


def season(d):
    return (d.timetuple().tm_yday-1)/(365+calendar.isleap(d.year))


def context(day, dates):
    t = date.fromisoformat(day)
    def weight(s):
        gap = abs(season(t)-season(s))
        return exp(-abs(t.year-s.year)/8-min(gap, 1-gap)/.25)
    return {c: .05 + fsum(float(n)*weight(date.fromisoformat(d)) for d,n in hist.items())
            / float(sum(hist.values())) for c,hist in dates.items()}


def mix(vocab, models, prior, pre, masked):
    parts = {}
    for c, dist in models.items():
        def likelihood(k):
            if k in masked:
                return fsum(dist[j] for j in masked if j[0] == k[0])
            return dist.get(k, dist.get((k[0], "")))
        parts[c] = prior[c]*exp(fmean(log(likelihood(k)) for k in pre))
    return {k: fsum(parts[c]*models[c][k] for c in parts)/fsum(parts.values()) for k in vocab}


def forecast(model, day, pre):
    vocab, markers, diverse, controls, dates, p = model
    prior = context(day, dates)
    mixes = [mix(vocab, p, prior, pre, hide) for hide in (set(), markers, controls)]
    allowed = set(vocab)-markers-set(pre)
    def normalize(q, keys):
        scale = fsum(q[k] for k in keys)
        return {k: q[k]/scale for k in keys}
    return ([normalize(q, allowed) for q in mixes[:2]],
            [normalize(q, allowed-controls) for q in mixes])


def run(source):
    raw, panels, areas, days, targets = inventory(source)
    result = {}
    for (loc,y), by_day in sorted(targets.items()):
        model = train(raw, panels, areas, days, loc, y)
        vocab, markers, diverse, controls, dates, _ = model
        assert all(set(by_day).isdisjoint(h) for h in dates.values())
        for day, (before, after) in by_day.items():
            pre = [token(raw[i]) for i in before]
            qs = forecast(model, day, pre)
            values = []
            for special, dist in enumerate(qs):
                score = {}
                for i in after:
                    k = token(raw[i])
                    if k in markers or k in pre or (special and k in controls):
                        continue
                    mapped = k if k in vocab else (k[0],"")
                    score[i] = tuple(q[mapped] for q in dist)
                values.append(score)
            result[day] = (loc, y, tuple(before), len(after), len(set(pre)&diverse),
                           sum(k in markers for k in pre), sum(k in controls for k in pre),
                           tuple(values), qs, model)
    return result


def toy():
    a,b,u,v = [(5, x) for x in "abuv"]
    p = {0: dict(zip((a,b,u,v), (.4,.1,.4,.1))), 1: dict(zip((a,b,u,v), (.1,.4,.1,.4)))}
    def probability(k, mask):
        return mix([a,b,u,v], p, {0:1, 1:1}, [k], mask)[u]
    assert probability(a,set()) > probability(a,{a,b}) > probability(b,set())
    assert probability(v,set()) == probability(v,{a,b})


def losses(scores):
    return tuple(fmean(-log(p) for p in vector) for vector in zip(*scores.values()))


def average(vectors):
    return tuple(map(fmean,zip(*vectors)))


def group_mean(rows, field):
    keys = sorted({r[field] for r in rows})
    return {k: average([r[2] for r in rows if r[field] == k]) for k in keys}


def summary(data, verbose=False):
    results = []
    sizes = Counter(r[0] for r in data.values())
    aliases = {k: f"area{n+1}" for n,k in enumerate(sorted(sizes,key=sizes.get))}
    for j in (0,1):
        daily = []
        scored = {}
        if verbose:
            print(("PRIMARY", "SPECIFICITY")[j])
            print("date area prefix markers controls late scored full masked_marker "
                  + ("masked_control " if j else "") + "gain")
        for day in sorted(data):
            loc,y,pre,npost,diverse,nm,nc,rows,_,_ = data[day]
            ll = losses(rows[j])
            if not ll:
                if verbose:
                    print(day, aliases[loc],len(pre),nm,nc,npost,0,"abstain")
                continue
            gain = ll[1]-ll[2 if j else 0]
            scored[day] = gain
            daily.append((loc,y,ll+(gain,),bool(diverse),len(rows[j])))
            if not nm:
                assert ll[0] == ll[1]
            if verbose:
                print(day,aliases[loc],len(pre),nm,nc,npost,len(rows[j]),*fmt((*ll,gain)))
        folds = group_mean(daily,1)
        assert len({(a,y) for a,y,*_ in daily}) == len(folds)
        owner = {y:a for a,y,*_ in daily}
        def aggregate(without=None):
            return group_mean([(owner[y],y,v) for y,v in folds.items() if y != without],0)
        by_area = aggregate()
        overall = average(by_area.values())
        omitted = [average(aggregate(y).values())[-1] for y in folds]
        enough = len(by_area)==3 and len(folds)>=5 and all(
            any(a==area and has for a,_,_,has,_ in daily) for area in by_area)
        if verbose:
            print("group dates informative_dates observations losses_and_gain")
            for pos, groups in ((1,folds),(0,by_area)):
                for name,v in groups.items():
                    sub = [r for r in daily if r[pos] == name]
                    print(name if pos else aliases[name],len(sub),sum(r[3] for r in sub),
                          sum(r[4] for r in sub),*fmt(v))
            print("equal areas",len(daily),sum(r[3] for r in daily),
                  sum(r[4] for r in daily),*fmt(overall))
            print("equal dates gain",*fmt([fmean(scored.values())]))
            print("leave campaign out gain range",*fmt([min(omitted),max(omitted)]))
            if j:
                print("cost of hiding markers and controls relative to full",
                      *fmt([overall[1]-overall[0],overall[2]-overall[0]]))
            print("date wins ties losses",sum(g>1e-12 for g in scored.values()),
                  sum(abs(g)<=1e-12 for g in scored.values()),sum(g< -1e-12 for g in scored.values()))
            print("largest loss",min(scored,key=scored.get),*fmt([min(scored.values())]))
        results.append((overall,by_area,folds,enough))
    return results


def fmt(values):
    return [f"{v:.12f}" for v in values]


def decision(results):
    if not all(r[3] for r in results):
        return "insufficient support"
    if (results[0][0][-1] >= .01 and results[1][0][-1] > 0
            and all(v[-1]>0 for r in results for v in r[1].values())):
        return "passes descriptive criteria"
    return "failed fixed prediction"


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Pass S02 v2 with assertions enabled")
    toy()
    data = run(sys.argv[1])
    print("screened 73, prefix 67, eligible",len(data),"prefix marks",sum(len(v[2]) for v in data.values()),
          "later marks",sum(v[3] for v in data.values()))
    print("decision",decision(summary(data,True)))
