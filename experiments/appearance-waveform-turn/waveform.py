#!/usr/bin/env python3
"""Frozen synthetic pulse, detector and tracker calibration for T-4566; no field audio."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from collections import Counter

import numpy as np

PIN = "9929470a7f0d18a3eb11a462065125112b5bfb1c"
HERE = Path(__file__).resolve().parent
FS = 16000
PHASES = (195, 210)
LEVELS = ("high", "noisy")
SD = {"high": .003, "noisy": .012}
LABELS = ("R", "N")
STAGES = ("knots", "minutes")
PATHS = ("full", "thinned", "waveform")


def circ(x):
    return (x + 180) % 360 - 180


def digest(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def scalar_json(x):
    if isinstance(x,np.generic):
        return x.item()
    raise TypeError(type(x).__name__)


def json_bytes(x):
    return (json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False, default=scalar_json)
            + "\n").encode()


def save(path, data):
    b = json_bytes(data)
    if path.suffix == ".gz":
        b = gzip.compress(b, compresslevel=6, mtime=0)
    path.write_bytes(b)


def load(path):
    b = path.read_bytes()
    return json.loads(gzip.decompress(b) if path.suffix == ".gz" else b)


def patch(t, t0, kind, sign):
    z = np.asarray(t, dtype=float) - t0
    if kind == "null":
        return np.zeros_like(z)
    if kind == "ramp":
        return sign * 2 * np.maximum(z, 0) / 60
    return sign * 2 * np.maximum(0, 1 - abs(2 * z / int(kind) - 1))


def schedule(t0, kind, sign, seconds, short=False):
    a0 = .57 if short else t0 + .57
    times = [np.arange(.20, seconds - .01, .83),
             np.arange(a0, seconds - .01, 1.07)]
    counts = dict(zip(LABELS, map(len, times)))
    t = np.concatenate(times)
    src = np.concatenate([np.full(len(a), i, dtype=int) for i, a in enumerate(times)])
    order = np.argsort(t, kind="stable")
    t, src = t[order], src[order]
    removed = Counter()
    while True:
        bad = np.flatnonzero(np.diff(t) < .008) + 1
        if not len(bad):
            break
        removed.update(int(x) for x in src[bad])
        t, src = np.delete(t, bad), np.delete(src, bad)
    phi = np.where(src == 0, -70 + patch(t, t0, kind, sign), 20.)
    assert np.all(np.diff(t) >= .008) and len(t) == len(src) == len(phi)
    return t, src, phi, counts, {k: removed[i] for i, k in enumerate(LABELS)}


def slowness(phi, cal):
    a = np.cross(cal["up"], [1, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(cal["up"], a)
    az = np.deg2rad(phi - 90)
    el = np.deg2rad(8)
    u = np.cos(el) * (np.cos(az)[:, None] * a + np.sin(az)[:, None] * b) + np.sin(el) * cal["up"]
    return u @ np.linalg.inv(cal["T"].T)


def generate(t, phi, cal, lander, seconds, seed, sd):
    rng = np.random.Generator(np.random.PCG64(seed))
    x = rng.standard_normal((4, seconds * FS), dtype=np.float32)
    x *= sd
    q = FS * t[:, None] - (FS / lander.C) * (slowness(phi, cal) @ lander.VERT.T)
    for k in range(len(t)):
        for ch in range(4):
            center = q[k, ch]
            i = np.arange(int(np.ceil(center - 20)), int(np.floor(center + 20)) + 1)
            assert i.min() >= 0 and i.max() < x.shape[1]
            z = i - center
            x[ch, i] += (.12 * np.exp(-.5 * (z / 4)**2) *
                         np.cos(2 * np.pi * 3200 / FS * z + .01 * z ** 2)).astype(np.float32)
    assert bool(np.isfinite(x).all()) and float(abs(x).max()) < 1
    return x


def match(dt, truth):
    # Stable one-to-one truth-assisted association; no identity labels passed to tracker.
    cand = []
    for j, a in enumerate(dt):
        lo, hi = np.searchsorted(truth, [a - .008, a + .008])
        # Include exact upper-bound equality (left vs right search).
        hi = np.searchsorted(truth, a + .008, side="right")
        cand.extend((abs(a - truth[k]), j, k) for k in range(lo, hi)
                    if abs(a - truth[k]) <= .008)
    out = np.full(len(dt), -1, dtype=int)
    used = set()
    for _, j, k in sorted(cand):
        if out[j] < 0 and k not in used:
            out[j] = k
            used.add(k)
    return out


def to_bear(d, cal, lander, tables):
    if not len(d):
        return np.zeros(0)
    v = d[:, 2:5].astype(float) @ cal["T"].T
    v /= np.maximum(np.linalg.norm(v, axis=1), 1e-12)[:, None]
    return np.asarray(tables.compass(lander.azel(v, cal["up"])[0]), dtype=float)


def median(a):
    return float(np.median(a)) if len(a) else None


def summary_detect(d, t, src, phi, cal, lander, tables):
    ids = match(d[:, 0].astype(float), t)
    bearing = to_bear(d, cal, lander, tables)
    total = int(np.sum(ids >= 0))
    per = {}
    for i, label in enumerate(LABELS):
        valid = np.flatnonzero((ids >= 0) & (src[np.maximum(ids, 0)] == i))
        g = ids[valid]
        err = abs(circ(bearing[valid] - phi[g]))
        delay = d[valid, 0].astype(float) - t[g]
        per[label] = {"truth": int(np.sum(src == i)), "matched": len(g),
                      "recall": len(g) / int(np.sum(src == i)),
                      "median_abs_deg": median(err),
                      "p95_abs_deg": float(np.percentile(err, 95)) if len(err) else None,
                      "median_delay_ms": median(1000 * delay)}
    return {"rows": len(d), "matched": total, "unmatched": len(d)-total,
            "precision": total / len(d) if len(d) else 0., "sources": per,
            "ids": ids.tolist(), "bearings": bearing.tolist(),
            "data": d.astype(float).tolist()}


def detector_gate(q):
    return q["precision"] >= .95 and all(v["recall"] >= .95 and
            v["median_abs_deg"] is not None and v["median_abs_deg"] <= .5
            for v in q["sources"].values())


def short_control(out, cal, lander, tables):
    t, src, phi, sched, dropped = schedule(0, "null", 0, 15, short=True)
    truth = np.column_stack((t, src, phi))
    x = generate(t, phi, cal, lander, 15, 20270102, SD["high"])
    silent, _ = lander.quiet(x)
    d, _ = lander.detect(x) if not silent else (np.zeros((0, 10)), None)
    u = lander.usable(d).astype("f4")
    q = {"quiet": bool(silent), "scheduled": sched, "collisions": dropped,
         "wave_sha256": digest(x.astype("<f4", copy=False)), "truth_sha256": digest(truth.astype("<f8")),
         "truth": truth.tolist(), "raw": summary_detect(d,t,src,phi,cal,lander,tables),
         "usable": summary_detect(u,t,src,phi,cal,lander,tables)}
    q["passed"] = not silent and detector_gate(q["usable"])
    save(out/"short.json.gz", q)
    return q


def parse(lines, cols):
    return list(csv.DictReader(io.StringIO(",".join(cols) + "\n" + "\n".join(lines))))


def slope(t, y):
    return float(np.polyfit(np.asarray(t, dtype=float)/60, y, 1)[0]) if len(t) >= 2 else None


def track_path(npz, t, src, phi, cal, listen, lander, tables):
    with np.load(npz, allow_pickle=False) as z:
        d, seconds = z["d"], len(z["noise"])
    ids = match(d[:, 0].astype(float),t)
    # The producer's same qualified-row screens, with echo removal in the same order.
    use = d[~np.isin(d[:,0], listen.echoes(d, cal))] if 60 <= len(d) <= listen.MOST else d[:0]
    use, _ = lander.directions(use, cal, 11.8)
    use = use[use[:,8] < listen.far.KHZ]
    q = summary_detect(use, t, src, phi, cal, lander, tables)
    out, every, _ = tables.one(("2022", "SYNTH.20990101T000000Z", npz))
    w = tables.alone(listen.whales(d,cal,seconds))
    rec = parse(out["recordings"], tables.COLUMNS["recordings"])[0]
    wrows = parse(out["whales"], tables.COLUMNS["whales"])
    mins = parse(out["minutes"], tables.COLUMNS["minutes"])
    assert len(w) == len(wrows) == int(rec["whales"])
    lookup = {float(a): j for j, a in enumerate(d[:,0])}
    all_members = []
    trace = []
    for k,(s,g,clicks) in enumerate(w):
        memb = [lookup[float(a)] for a in clicks.astype("f4")]
        all_members.append(set(memb))
        mid = {int(r["minute"])*60+30: [float(r["bearing"]), int(r["clicks"])]
               for r in mins if int(r["whale"]) == k}
        bearing = np.asarray(tables.compass(lander.azel(g, cal["up"])[0]), dtype=float)
        expected = tables.compass(np.interp(np.array(list(mid)), s,
                            np.unwrap(lander.azel(g,cal["up"])[0],period=360)))
        assert all(abs(circ(b[0]-e)) <= .050001 for b,e in zip(mid.values(),expected))
        assert int(wrows[k]["first"]) == int(s[0]) and int(wrows[k]["last"]) == int(s[-1])
        member_ids = [int(ids[j]) for j in memb]
        overlaps = {label: sum(i >= 0 and src[i] == n for i in member_ids)
                    for n,label in enumerate(LABELS)}
        trace.append({"idx": k,"knots": {int(a):float(b) for a,b in zip(s,bearing)},
                      "minutes":mid,"rows":memb,"truth_ids":member_ids,
                      "overlaps":overlaps,"first":float(s[0]),"last":float(s[-1])})
    assert all(int(v)==max((k for k,m in enumerate(all_members) if j in m),default=-1)
               for j,v in enumerate(every["whale"]))
    claims = {}
    for i,label in enumerate(LABELS):
        av = int(np.sum((ids >= 0) & (src[np.maximum(ids, 0)] == i)))
        truth = int(np.sum(src == i))
        best = max((x["overlaps"][label] for x in trace), default=0)
        win = [v for v in trace if best>0 and v["overlaps"][label]==best]
        if len(win)==1:
            prec=best/len(win[0]["rows"])
            recall=best/av if av else 0.
            status="matched" if min(prec,recall)>=.5 else "below-mutual-half"
            idx=win[0]["idx"] if status=="matched" else None
        else:
            status="tie" if len(win)>1 else "no-overlap"
            idx=None
            prec=recall=None
        claims[label]={"status":status,"idx":idx,"available":av,"matched":best,
                       "precision":prec,"available_recall":recall,"schedule_recall":best/truth}
    if claims["R"]["idx"] is not None and claims["R"]["idx"]==claims["N"]["idx"]:
        for v in claims.values():
            v.update(idx=None,status="shared-track")
    return {"fit":float(rec["fit"]) if rec["fit"] else None,
            "claims":claims,"tracks":trace,"qualified":q,
            "input_ids":ids.tolist(),"table_whales":out["whales"],
            "table_minutes":out["minutes"],"recording":rec}


def oracle_rows(t, phi, cal):
    return np.column_stack((t,np.full(len(t),20.),slowness(phi,cal),
               np.full(len(t),-60.),np.full(len(t),.1),np.full(len(t),.9),
               np.full(len(t),3.),np.full(len(t),.7))).astype("f4")


def scene(level,t0,kind,sign,out,cal,listen,lander,tables):
    t,src,phi,sched,dropped = schedule(t0,kind,sign,540)
    truth=np.column_stack((t,src,phi)).astype("<f8")
    seed=20270102+t0+1000*LEVELS.index(level)
    x=generate(t,phi,cal,lander,540,seed,SD[level])
    hashx=digest(x.astype("<f4",copy=False))
    raw=[]
    orig_sound, orig_detect=listen.sound,lander.detect

    def capture(*args, **kwargs):
        v=orig_detect(*args, **kwargs)
        raw.append(v[0].copy())
        return v

    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp=Path(tmp);(tmp/"2022").mkdir()
        # Transparent loader replacement, identical to synthetic-input pattern in found.py.
        listen.sound=lambda parts:(x,FS)
        lander.detect=capture
        try:
            error=listen.one(("2022","SYNTH.20990101T000000Z",None,tmp))
        finally:
            listen.sound=orig_sound
            lander.detect=orig_detect
        if error:
            raise RuntimeError(error)
        del x
        assert len(raw) in (0,1)
        actual=tmp/"2022"/"SYNTH.20990101T000000Z.npz"
        with np.load(actual,allow_pickle=False) as z:
            d=z["d"]; noise=z["noise"]; back=z["background"]
        raw_d=raw[0] if raw else np.zeros((0,10))
        if raw:
            assert np.array_equal(lander.usable(raw_d).astype("f4"),d)
        else:
            assert not len(d)
        rawstat=summary_detect(raw_d,t,src,phi,cal,lander,tables)
        usestat=summary_detect(d,t,src,phi,cal,lander,tables)
        ids=np.asarray(usestat["ids"],int); good=ids>=0
        paths={}
        for name,rows in [("full",oracle_rows(t,phi,cal)),
                          ("thinned",oracle_rows(d[good,0],phi[ids[good]],cal))]:
            f=tmp/f"{name}.npz";np.savez(f,d=rows,noise=noise,background=back)
            paths[name]=track_path(f,t,src,phi,cal,listen,lander,tables)
        paths["waveform"]=track_path(actual,t,src,phi,cal,listen,lander,tables)
    ident=f"{level}-{t0}-{kind}-{sign:+d}"
    result={"id":ident,"level":level,"t0":t0,"kind":kind,"sign":sign,"seed":seed,
      "scheduled":sched,"collisions":dropped,"truth":truth.tolist(),"truth_sha256":digest(truth),
      "wave_sha256":hashx,"quiet":not len(raw),"raw":rawstat,"usable":usestat,
      "sources":paths}
    save(out/(ident+".json.gz"),result)
    print(ident,"usable",usestat["matched"],"/",usestat["rows"],
          "tracks",*(len(paths[n]["tracks"]) for n in PATHS),flush=True)
    return result


def eligible(q):
    return all(q["sources"][name]["fit"] is not None and q["sources"][name]["fit"]>=70 and
        all(q["sources"][name]["claims"][label]["status"]=="matched" for label in LABELS)
        for name in PATHS)


def stage_map(q,name,stage):
    p=q["sources"][name]
    i=p["claims"]["R"]["idx"]
    if i is None:
        return {}
    a=p["tracks"][i][stage]
    if stage=="knots":
        return {int(t):float(v) for t,v in a.items()}
    return {int(t):float(v[0]) for t,v in a.items() if v[1]>0}


def pair(q,base):
    t0=q["t0"];sign=q["sign"];kind=q["kind"]
    res={"id":q["id"],"level":q["level"],"t0":t0,"kind":kind,"sign":sign,
         "status":"ok" if eligible(q) and eligible(base) else "unavailable", "stages":{}}
    for st in STAGES:
        expected=[t for t in range(30,540,30 if st=="knots" else 60) if t0-30<=t<=t0+180]
        maps={name:(stage_map(q,name,st),stage_map(base,name,st)) for name in PATHS}
        coverage={name:len(set(expected)&set(a)&set(b)) for name,(a,b) in maps.items()}
        common=[t for t in expected if all(t in a and t in b for a,b in maps.values())]
        e={"expected":expected,"coverage":coverage,"common":common,"paths":{}}
        res["stages"][st]=e
        if res["status"]!="ok" or not common:
            continue
        x=np.array(common)
        e["ideal_peak"]=float(max(sign*patch(x,t0,kind,sign)))
        for n,(a,b) in maps.items():
            vals=np.array([sign*circ(a[t]-b[t]) for t in common])
            future=(x>=t0+60)&(x<=t0+180)
            v={"delta":vals.tolist(),"peak":float(max(vals)),
               "preabs":float(max(abs(vals[x<t0]),default=0.)),
               "postabs":float(max(abs(vals[x>=t0]),default=0.)),
               "min_signed":float(min(vals)),
               "later_slope":slope(x[future],vals[future]) if kind=="ramp" else None}
            e["paths"][n]=v
        p=e["paths"]
        e["actual_full"]=p["waveform"]["peak"]-p["full"]["peak"]
        e["thinned_full"]=p["thinned"]["peak"]-p["full"]["peak"]
        e["actual_thinned"]=p["waveform"]["peak"]-p["thinned"]["peak"]
    return res


def complete(p):
    return p["status"]=="ok" and all(e["expected"]==e["common"] and len(e["paths"])==3
                                     for e in p["stages"].values())


def level_summary(scenes):
    base={q["t0"]:q for q in scenes if q["kind"]=="null"}
    pairs=[pair(q,base[q["t0"]]) for q in scenes if q["kind"]!="null"]
    control=[]
    for q in scenes:
        if q["kind"] not in ("null","ramp"):
            continue
        v={"id":q["id"],"detector_gate":detector_gate(q["usable"]),
           "eligible":eligible(q)}
        if q["kind"]=="null":
            r=stage_map(q,"waveform","knots")
            v["null_slope"]=slope(list(r),np.unwrap(np.array(list(r.values())),period=360))
            v["path_gate"]=v["null_slope"] is not None and abs(v["null_slope"])<=.25
        else:
            p=next(p for p in pairs if p["id"]==q["id"])
            v["slope"]={st:{n:w["later_slope"] for n,w in e["paths"].items()}
                        for st,e in p["stages"].items()}
            v["path_gate"]=complete(p) and all(z is not None and abs(z-2)<=.25
                for d in v["slope"].values() for z in d.values())
        v["passed"]=all(v[k] for k in ["detector_gate","eligible","path_gate"])
        control.append(v)
    anchor=[p for p in pairs if p["kind"]=="30" and p["t0"]==195]
    primary=len(anchor)==2 and all(complete(p) and abs(p["stages"]["knots"]["ideal_peak"]-2)<1e-9 and
                  abs(p["stages"]["minutes"]["ideal_peak"]-2)<1e-9 and
                  all(e["paths"]["waveform"]["peak"]<=.25 for e in p["stages"].values()) for p in anchor)
    material=[]
    for p in pairs:
        if p["kind"]=="ramp" or not complete(p):
            continue
        for st,e in p["stages"].items():
            if abs(e["actual_full"])>=.25 or (e["paths"]["full"]["peak"]>=1.25 and e["paths"]["waveform"]["peak"]<1):
                material.append({"id":p["id"],"stage":st,"difference":e["actual_full"],
                                 "thinned_full":e["thinned_full"],"actual_thinned":e["actual_thinned"]})
    return {"level":scenes[0]["level"],"cases":len(scenes),"pairs":pairs,
            "controls":control,"gate_pass":len(control)==6 and all(q["passed"] for q in control),
            "primary_reproduced":primary,"material":material}


def env_versions():
    import scipy, numba, llvmlite
    versions={"python":sys.version.split()[0],"numpy":np.__version__,"scipy":scipy.__version__,
              "numba":numba.__version__,"llvmlite":llvmlite.__version__}
    assert versions=={"python":"3.12.16","numpy":"2.3.5","scipy":"1.17.0","numba":"0.63.1","llvmlite":"0.46.0"},versions
    return versions


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    repo=args.repo.resolve();out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    assert all(os.environ.get(k)=="1" for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"))
    ver=env_versions()
    # Permit the original pinned checkout and local experiment branch based on it,
    # but every source/calibration blob must match the original public producer.
    subprocess.run(["git","merge-base","--is-ancestor",PIN,"HEAD"],cwd=repo,check=True)
    for line in (HERE/"upstream.sha256").read_text().splitlines():
        h,f=line.split(maxsplit=1)
        assert hashlib.sha256((repo/f).read_bytes()).hexdigest()==h,f
    sys.path.insert(0,str(repo/"experiments/whale-minutes"))
    import listen, tables
    lander=listen.lander
    cal=listen.array("2022","20990101T000000Z")
    save(out/"environment.json",{"versions":ver,"pin":PIN,"shape":lander.VERT.tolist(),
                   "T":cal["T"].tolist(),"up":cal["up"].tolist(),
                   "plan_sha256":hashlib.sha256((HERE/"plan.md").read_bytes()).hexdigest()})
    short=short_control(out,cal,lander,tables)
    print("short control", short["passed"], "precision",short["usable"]["precision"],
        "sources",short["usable"]["sources"],flush=True)
    if not short["passed"]:
        save(out/"decision.json",{"stage":"short","passed":False})
        return
    for level in LEVELS:
        scenes=[]
        for t0 in PHASES:
            scenes.append(scene(level,t0,"null",0,out,cal,listen,lander,tables))
            for kind in ("30","60","ramp"):
                for sign in (-1,1):
                    scenes.append(scene(level,t0,kind,sign,out,cal,listen,lander,tables))
        result=level_summary(scenes)
        save(out/(level+"-summary.json"),result)
        print(level,"gate",result["gate_pass"],"primary",result["primary_reproduced"],
              "material",len(result["material"]),flush=True)
        if level=="high" and not result["gate_pass"]:
            save(out/"decision.json",{"stage":"high","passed":False})
            return
    save(out/"decision.json",{"stage":"complete","passed":True})


if __name__=="__main__":
    main()
