"""Look for a single change of arrival lag. Inputs and outputs are in ms."""
import argparse
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import numpy as np

# Maximal search distance from the coarse peak. Also allow a line's end shift.
R = 2000
W = 6
SHIFTS = np.arange(-2000, 2001, 100)
SHIFTS = SHIFTS[SHIFTS != 0]


def peaks(path):
    """Same peak rule as #5562. One timestamp per retained millisecond."""
    import soundfile as sf
    info = sf.info(path)
    if (info.samplerate, info.channels, info.subtype) != (60000, 1, "PCM_16"):
        raise ValueError("Expected 60 kHz mono PCM16")
    if info.frames > 60000*900:
        raise ValueError("Use clips up to 900 seconds")
    data, _ = sf.read(path, dtype="float32")
    return extract(data)


def extract(data):
    """Pick peaks from an in-memory mono 60 kHz float32 waveform."""
    n = len(data)//60
    if not n:
        raise ValueError("Audio shorter than 1 ms")
    e = np.mean(np.diff(data[:60*n], prepend=np.float32(0)).reshape(n,60)**2, axis=1)
    threshold = np.repeat([16*np.median(e[i:i+1000]) for i in range(0,n,1000)],1000)
    cand = np.flatnonzero(e > threshold[:n])
    mask = np.zeros(n, bool)
    selected = []
    for i in cand[np.argsort(-e[cand], kind="stable")]:
        if not mask[i]:
            selected.append(i)
            mask[max(0,i-15):i+16] = True
    return np.array(sorted(selected),dtype=np.int64), n


def windows(h, half):
    """Inclusive box counts on the last axis, valid centers only."""
    s = np.cumsum(h, axis=-1, dtype=np.int64)
    out = s[..., 2*half:].copy()
    out[..., 1:] -= s[..., :-2*half-1]
    return out


@dataclass(frozen=True)
class Fit:
    fixed: int
    intercept: int
    change: int
    cut: int
    left: int
    right: int


def coarse(train, b, na, nb):
    # Coarse histogram over all lags without a matrix of all pairs.
    raw = np.zeros(na+nb+101, dtype=np.int64)
    for t in train:
        raw[t+nb+50-b] += 1
    center = int(windows(raw, 50).argmax())-nb
    return center, windows(raw[50-W:len(raw)-(50-W)], W)


def fit(train,b,na,nb,center):
    start, stop = max(0, center), min(na, center+nb)
    if stop-start < 30000:
        return None

    # Keep only candidate differences close enough for any fitted model.
    pad = R+W+200
    lo = np.searchsorted(b, train-center-pad)
    hi = np.searchsorted(b, train-center+pad, side="right")
    if (hi-lo).sum()>10000000:
        raise ValueError("Too many nearby peak pairs, use a shorter clip")
    t = np.repeat(train, hi-lo)
    j = np.arange(len(t)) + np.repeat(lo-np.cumsum(hi-lo)+(hi-lo), hi-lo)
    d = t-b[j]-center
    radius = R+W
    width = 2*radius+1
    use = np.abs(d) <= radius
    seconds = (na+999)//1000
    index = (t[use]//1000)*width + d[use] + radius
    bins = np.bincount(index, minlength=seconds*width).reshape(seconds, width)
    prefix = np.cumsum(windows(bins,W),axis=0)
    all_counts = prefix[-1]
    fixed = int(all_counts.argmax())-R+center
    top = int(all_counts.max())
    intercept, change = fixed, 0
    for magnitude in range(4,201,4):
        for slope in (-magnitude,magnitude):
            x = d-np.rint(t*slope/na).astype(np.int64)
            counts = windows(np.bincount(x[np.abs(x)<=radius]+radius,minlength=width), W)
            if counts.max() > top:
                top = int(counts.max())
                intercept, change = int(counts.argmax())-R+center, slope

    # For each possible split, maximize the two halves separately.
    cuts = np.arange((start+10999)//1000, (stop-10000)//1000+1)
    before = prefix[cuts-1]
    after = all_counts-before
    k = (before.max(axis=1)+after.max(axis=1)).argmax()
    return Fit(fixed,intercept,change,int(cuts[k]*1000),
               int(before[k].argmax())-R+center, int(after[k].argmax())-R+center)


def hits(t,b,lag):
    # Nearest B event, each A mark contributes at most one hit.
    target = np.asarray(t)-lag
    return (np.searchsorted(b,target+W,side="right") >
            np.searchsorted(b,target-W,side="left"))


def evidence(t,b,lag):
    mask = hits(t,b,lag)
    controls = hits((t-lag)[:,None], b, SHIFTS)
    chance = float(np.median(controls.sum(axis=0)))
    selected = t[mask]
    supported = len(selected)>=max(12,2*chance) and len(np.unique(selected//5000))>=2
    return selected, chance, bool(supported)


def bracket(u,v,b,left,right):
    # Exclusive support protects against a single accidental match near a gap.
    x = u[hits(u,b,left) & ~hits(u,b,right)]
    y = v[hits(v,b,right) & ~hits(v,b,left)]
    last = x[2:][x[2:]-x[:-2]<=2000]
    first = y[:-2][y[2:]-y[:-2]<=2000]
    if not len(last) or not len(first):
        return None, None
    return int(last[-1]), int(first[0])


def analyze(a,b,na,nb,first_pass=False):
    a,b = (np.unique(np.asarray(v,dtype=np.int64)) for v in (a,b))
    if na <= 0 or nb <= 0 or na>900000 or nb>900000:
        raise ValueError("Use positive durations up to 900000 ms per clip")
    if (len(a) and (a[0]<0 or a[-1]>=na)) or (len(b) and (b[0]<0 or b[-1]>=nb)):
        raise ValueError("Peak time outside clip")
    if len(a)<24 or len(b)<12:
        return dict(status="insufficient",reason="few_marks")
    if len(a)>60000 or len(b)>60000:
        raise ValueError("Use sparse peak times, up to 60000 marks per clip")
    center, narrow = coarse(a[::2],b,na,nb)
    out = classify(a,b,na,nb,center,narrow,first_pass)
    if first_pass:
        return out
    sharp = int(narrow.argmax())-nb
    retry = out["reason"] in ("no_supported_model","short_overlap") and sharp!=center
    if retry:
        out = classify(a,b,na,nb,sharp,narrow,False)
    out["retry"] = retry
    return out


def classify(a,b,na,nb,center,narrow,first_pass):
    f = fit(a[::2],b,na,nb,center)
    if f is None:
        return dict(status="insufficient",reason="short_overlap")
    test = a[1::2]
    c, cc, cok = evidence(test,b,f.fixed)
    line = f.intercept + np.rint(test*f.change/na).astype(np.int64)
    d, dc, dok = evidence(test,b,line)
    u,v = test[test<f.cut],test[test>=f.cut]
    l,lc,lok = evidence(u,b,f.left)
    r,rc,rok = evidence(v,b,f.right)
    lg = len(l)-int(hits(u,b,f.right).sum())
    rg = len(r)-int(hits(v,b,f.left).sum())
    n = len(l)+len(r)
    gain = n-max(len(c),len(d))
    jump = f.left-f.right
    nearby = bool(len(l) and len(r) and f.cut-l[-1]<=10000 and r[0]-f.cut<=10000)
    lower = upper = None
    point = f.cut
    if not first_pass:
        k = f.fixed+nb
        rival = max(narrow[:max(0,k-100)].max(initial=0), narrow[k+101:].max(initial=0))
        cok = cok and narrow[k] >= 1.5*rival
        lower,upper = bracket(u,v,b,f.left,f.right)
        nearby = lower is not None and 0 < upper-lower <= 30000
        point = (lower+upper)//2 if nearby and upper-lower<=6000 else None
    if abs(jump)>=20 and gain>=max(10,.05*n):
        if lok and rok and min(lg,rg)>=6 and nearby:
            status, reason = "step","both_sides"
        else:
            status, reason = "insufficient","weak_or_distant_side"
    elif dok and abs(f.change)>=16 and len(d)-len(c)>=max(10,.05*len(d)):
        status, reason = "drift","line_gain"
    elif cok:
        status, reason = "constant","dominant_lag"
    else:
        status, reason = "insufficient","no_supported_model"
    out = dict(status=status,reason=reason,
                step_ms=jump if status=="step" else None,
                time_a_ms=point if status=="step" else None,
                lag_ms=f.fixed if status=="constant" else None,
                b_drift_ms=-f.change if status=="drift" else None,
                constant_hits=len(c),line_hits=len(d),step_hits=n,
                constant_chance=cc,line_chance=dc,step_gain=gain,
                trial_cut_ms=f.cut,trial_left_ms=f.left,trial_right_ms=f.right,
                left_hits=len(l),right_hits=len(r),left_chance=lc,right_chance=rc,
                left_advantage=lg,right_advantage=rg,
                last_left_ms=int(l[-1]) if len(l) else None,
                first_right_ms=int(r[0]) if len(r) else None,
                line_start_ms=f.intercept,line_change_ms=f.change)
    if not first_pass:
        out.update(support_start_ms=lower if status=="step" else None,
                   support_end_ms=upper if status=="step" else None)
        if status=="step" and point is None:
            out["reason"]="interval_only"
    return out


def screen(a,b,na,result):
    """Give gradual transitions a conservative veto on a step candidate."""
    if result["status"]!="step":
        return result
    t = np.unique(np.asarray(a,dtype=np.int64))[1::2]
    b = np.unique(np.asarray(b,dtype=np.int64))
    cut = result["trial_cut_ms"]
    jump = result["step_ms"]
    base = t-result["trial_left_ms"]
    best = -1
    duration = middle = None
    for width in range(10000,40001,5000):
        centers = np.arange(cut-30000,cut+30001,1000)
        centers = centers[(centers>=width//2) & (centers+width//2<=na)]
        if not len(centers):
            continue
        fraction = np.clip((t[None,:]-centers[:,None]+width//2)/width,0,1)
        targets = base+np.rint(jump*fraction).astype(np.int64)
        counts = hits(targets,b,0).sum(axis=1)
        k = counts.argmax()
        if counts[k]>best:
            best,duration,middle = int(counts[k]),width,int(centers[k])
    margin = result["step_hits"]-best if best>=0 else None
    out = dict(result,lag_change_b_ms=jump,ramp_margin=margin,
               ramp_duration_ms=duration,ramp_center_ms=middle)
    if margin is None or margin<4:
        out.update(status="ambiguous",reason="gradual_change_possible",
                   step_ms=None,time_a_ms=None)
    return out


def detect(a,b,na,nb):
    return screen(a,b,na,analyze(a,b,na,nb))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("a",type=Path,help="A audio or a CSV with side,time_ms")
    parser.add_argument("b",type=Path,nargs="?",help="B audio")
    parser.add_argument("--durations",type=int,nargs=2,metavar=("A_MS","B_MS"))
    parser.add_argument("--first-pass",action="store_true",help="Reproduce the original detector")
    parser.add_argument("--interval-pass",action="store_true",help="Reproduce v2 without the ramp check")
    opt = parser.parse_args()
    if opt.first_pass and opt.interval_pass:
        parser.error("Choose only one earlier version")
    if opt.b is None:
        if not opt.durations:
            parser.error("CSV input requires --durations A_MS B_MS")
        times = {"A":[], "B":[]}
        with opt.a.open(encoding="utf-8-sig",newline="") as src:
            rows = csv.reader(src)
            if next(rows,None)!=["side","time_ms"]:
                parser.error("Expected side,time_ms")
            for side,value in rows:
                if side not in times:
                    parser.error("Expected side A or B")
                times[side].append(int(value))
        a,b = times["A"],times["B"]
        na,nb = opt.durations
    else:
        if opt.durations:
            parser.error("Audio inputs already supply duration")
        a,na = peaks(opt.a)
        b,nb = peaks(opt.b)
    result = analyze(a,b,na,nb,first_pass=opt.first_pass)
    if not (opt.first_pass or opt.interval_pass):
        result = screen(a,b,na,result)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError) as error:
        raise SystemExit(str(error)) from error
