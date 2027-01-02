"""Independent actual-producer replay of all 44 clean fixtures in frozen tracking-plan.md.
Run: python -B clean_recount.py PINNED_REPO MY_PRIMARY_RUN_DIR
Reuses only producer Controls' import/hash guard (not primary tracking.py).
No biological data and no output-bearing injection.
"""
import csv
from collections import Counter
import json
import io
import math
import statistics
import sys
import warnings

from producer_controls import listen, tables, np, pathlib

SRC = pathlib.Path(sys.argv[2])
CANONICAL = {q["id"]: q for line in (SRC / "scenes.jsonl").read_text().splitlines() if (q := json.loads(line))["context"] == "clean"}
PAIRS = {r["id"]: r for r in csv.DictReader((SRC / "pairs.csv").open()) if r["context"] == "clean"}
DUR = 540
CAL = listen.array("2022", "20990101T000000Z")
assert CAL["up"].tolist() == [0., 0., 1.]
assert len(CANONICAL) == 44 and len(PAIRS) == 40

def clipped_triangle(t, onset, d, sign):
    if d == 0:
        return 0.
    if d == -1:
        return sign * max(t-onset, 0.0) / 30.
    if t >= onset+d or t <= onset:
        return 0.
    return sign*4*min(t-onset, onset+d-t)/d

def features(onset, duration, sign):
    def source(first, cadence, theta, affected):
        rows = []
        # Explicit indexed arithmetic is independent of NumPy.arange for generating the click times.
        for n in range(math.ceil((DUR-first)/cadence)):
            t = first + n * cadence
            h = math.radians(theta + (clipped_triangle(t, onset, duration, sign) if affected else 0))
            e = math.radians(8)
            u = [math.cos(h)*math.cos(e), math.sin(h)*math.cos(e), math.sin(e)]
            s = np.linalg.solve(CAL["T"],u)
            rows.append(np.array([t,20,*s,-60,.1,.9,3,.7],dtype="f4"))
        return rows
    r = source(.2,.83,-70.,True)
    n = source(onset+.57,1.07,20.,False)
    # Clean two-source case: own cadence >.8s makes triplet dead-time conflicts impossible.
    all_rows = sorted([(x,0) for x in r] + [(x,1) for x in n], key=lambda v: v[0][0])
    kept=[]; dropped=[0,0]
    for x,i in all_rows:
        if kept and x[0] - kept[-1][0][0] < np.float32(.008):
            assert x[1] == kept[-1][0][1]  # equal SNR, earlier row wins in the plan
            dropped[i] += 1
        else:
            kept.append((x,i))
    d = np.array([a for a,_ in kept],"f4")
    owners = np.array([i for _,i in kept])
    truth = [set(d[owners==i,0].astype(float)) for i in (0,1)]
    assert np.min(np.diff(d[:,0])) >= np.float32(.008)
    assert np.array_equal(d,listen.lander.usable(d))
    return d,truth,[len(r),len(n)],dropped

def read_rows(lines, header):
    return list(csv.DictReader([','.join(header),*lines]))

def run(d,truth):
    f = io.BytesIO()
    np.savez(f,d=d,noise=np.full(540,-60,'f4'),background=np.full((9,9),-60,'f4'))
    f.seek(0)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        out,click,_ = tables.one(('2022','SYNTH.20990101T000000Z',f))
    w = read_rows(out["whales"],tables.COLUMNS["whales"])
    m = read_rows(out["minutes"],tables.COLUMNS["minutes"])
    rec = read_rows(out["recordings"],tables.COLUMNS["recordings"])[0]
    knots = tables.alone(listen.whales(d,CAL,DUR))
    assert len(w)==int(rec["whales"])==len(knots)==2
    assert float(rec["fit"]) == 100
    mapped = []
    for expected in truth:
        # Exact set equality on producer's *output* labels; no assumed track ordering.
        possible=[i for i in range(len(w)) if set(click['second'][click['whale']==i].astype(float))==expected]
        assert len(possible)==1
        i = possible[0]
        s,g,t = knots[i]
        assert set(t)==expected
        assert int(w[i]["first"]) == int(s[0])
        b = [math.degrees(math.atan2(float(v[1]),float(v[0]))) for v in g]
        b = dict(zip(map(int,s),b))
        mins = {int(row["minute"])*60+30:(float(row["bearing"]),int(row["clicks"])) for row in m if int(row["whale"])==i}
        for tick,(angle,count) in mins.items():
            assert sum(tick-30<=t<tick+30 for t in expected)==count
            assert round(float(np.interp(tick,list(b),list(b.values()))),1)==angle
        mapped.append((i,b,mins))
    assert mapped[0][0]!=mapped[1][0]  # no mixed/merged tracks
    return mapped

def dis(a,b):
    return math.remainder(a-b,360.)

def score(data,base,onset,kind,sign,mid):
    # Compare on the registered common clock, not on position in a track.
    metric = {}
    for typ,idx,step in (("knots",1,30),("minutes",2,60)):
        a,b = data[0][idx],base[0][idx]
        expected = [t for t in range(30,DUR,step) if onset-30<=t<=onset+180]
        common = set(a)&set(b)
        if idx==2:
            common={t for t in common if a[t][1]>0 and b[t][1]>0}
            a={t:x[0] for t,x in a.items()}
            b={t:x[0] for t,x in b.items()}
        ticks=[t for t in expected if t in common]
        assert ticks==expected # fully observed clean panel
        shifts=[sign*dis(a[t],b[t]) for t in ticks]
        ideal=[sign*clipped_triangle(t,onset,kind,sign) for t in ticks]
        metric.update({typ+"_expected":len(expected),typ+"_common":len(ticks),typ+"_peak":max(shifts),
                       typ+"_ideal_common":max(ideal),typ+"_ideal_full":max(ideal),
                       typ+"_preabs":max((abs(x) for t,x in zip(ticks,shifts) if t<onset),default=0)})
        if kind==-1:
            xy=[(t/60,x) for t,x in zip(ticks,shifts) if onset+60<=t<=onset+180]
            metric[typ+"_ramp_slope"]=statistics.linear_regression(*zip(*xy)).slope
        else:
            metric[typ+"_half_hit"]=int(max(shifts)>=1-1e-10)
            metric[typ+"_material"]=int(max(ideal)-max(shifts)>=.25-1e-10)
        if typ=="knots" and kind>0:
            metric["continuous_oracle_error"]=max(abs(x-max(0.,2*(1-max(30,2*abs(t-(onset+kind/2)))/kind))) for t,x in zip(ticks,shifts))
    def contrasts(scene,ideal=False):
        ra=scene[0][2]
        na=scene[1][2]
        ticks=[mid+j*60 for j in range(-2,3)]
        assert all(ra[t][1]>0 for t in ticks) and na[mid][1]>0
        if ideal:
            gaps=[90-clipped_triangle(t,onset,kind,sign) for t in ticks]
        else:
            gaps=[abs(dis(ra[t][0],na[mid][0])) for t in ticks]
        assert min(gaps)>=8 and max(gaps)<=172 and gaps[2]>=15
        return 2*gaps[2]-gaps[1]-gaps[3],gaps[3]-gaps[4]-(gaps[0]-gaps[1])
    p,q,e=contrasts(data),contrasts(base),contrasts(data,True)
    metric.update(original_raw_plant=p[0],separated_raw_plant=p[1],original_raw_null=q[0],separated_raw_null=q[1],
                  original_signed=sign*(p[0]-q[0]),separated_signed=sign*(p[1]-q[1]),original_ideal=sign*e[0],separated_ideal=sign*e[1])
    return metric

def compare(scene, output, truth, scheduled, dropped, d):
    assert scene["d_n"] == len(d)
    assert scene["scheduled"] == dict(zip("RN",scheduled))
    assert scene["collision"] == dict(zip("RN",dropped))
    assert scene["retained"] == {k:len(v) for k,v in zip("RN",truth)}
    assert sorted(scene["clean_R_times"])==sorted(truth[0])
    for name,(idx,knots,minutes),expected in zip("RN",output,truth):
        m=scene["matches"][name]
        assert m["status"]=="matched" and m["idx"]==idx
        assert m["overlap"]==len(expected)
        observed=scene["tracks"][idx]
        assert observed["overlaps"][name]==len(expected) and observed["n"]==len(expected)
        assert observed["first"]==min(knots) and observed["last"]==max(knots)
        assert {int(x):tuple(y) for x,y in observed["minutes"].items()}==minutes
        assert set(map(int,observed["knots"]))==set(knots)
        delta=max(abs(dis(float(b),knots[int(t)])) for t,b in observed["knots"].items())
        assert delta<0.00002,delta
    return max(abs(dis(float(b),output[i][1][int(t)])) for i in range(2) for t,b in scene["tracks"][output[i][0]]["knots"].items())

def main():
    all_results=[]; largest=0.; cases=0
    for onset in (180,195,210,225):
        d,truth,sched,drop=features(onset,0,0)
        base=run(d,truth)
        ident=f"clean-0-{onset}-null-+0"
        largest=max(largest,compare(CANONICAL[ident],base,truth,sched,drop,d))
        cases+=1
        for kind in (-1,20,30,60,120):
            for sign in (-1,1):
                e,ech,es,ed=features(onset,kind,sign)
                assert np.array_equal(e[:,0:2],d[:,0:2]) and np.array_equal(e[:,5:],d[:,5:])
                assert np.array_equal(e[e[:,0]<onset],d[d[:,0]<onset])  # paired pre-onset inputs
                assert (truth,sched,drop)==(ech,es,ed)
                actual=run(e,ech)
                ident=f"clean-0-{onset}-{'ramp' if kind==-1 else kind}-{sign:+d}"
                largest=max(largest,compare(CANONICAL[ident],actual,ech,es,ed,e))
                cases+=1
                first=min(actual[1][1]);assert first==min(base[1][1])>=90
                mid=60*(first//60)+30
                m=score(actual,base,onset,kind,sign,mid)
                primary=PAIRS[ident]
                assert primary["status"]==primary["parent_status"]=="ok"
                assert float(primary["first_N_plant"])==float(primary["first_N_null"])==first
                assert int(primary["parent_minute"])==first//60
                for k,v in m.items():
                    col = "clean_continuous_oracle_error" if k=="continuous_oracle_error" else k
                    assert abs(float(primary[col])-v)<0.00004,(ident,k,primary[col],v)
                if kind==-1:
                    assert abs(m["separated_signed"]-m["separated_ideal"])<=.25
                    assert abs(m["knots_ramp_slope"]-2)<=.25 and abs(m["minutes_ramp_slope"]-2)<=.25
                else:
                    assert m["continuous_oracle_error"]<.15
                all_results.append({"id":ident,"t0":onset,"duration_s":kind,"sign":sign,**m})
    assert cases==44
    print(json.dumps({"replayed_scenes":cases,"independently_recomputed_pairs":len(all_results),
        "perfect_retained_source_assignment_scenes":cases,"max_knot_abs_diff_vs_primary_deg":largest,
        "max_paired_midpoint_export_diff_deg":0.0,"pairs":all_results},indent=2))
if __name__=="__main__":main()
