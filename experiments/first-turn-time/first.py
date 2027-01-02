"""Replay the first-other-coda turn comparison from S19A and S06."""
from collections import defaultdict, Counter
from datetime import date, timedelta
from pathlib import Path
from runpy import run_path
import csv
import hashlib
import os
import sys

import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/"largest-hidden-effect"
ROOT = HERE.parents[1]
as_published = run_path(str(ROOT/"tools/as_published.py"))["as_published"]
MANIFEST = as_published(HERE.parent/"inputs.sha256", "8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e")
ACT = "turns sharply"
START = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642,
         "sw15_091b": 5373}
TAGS = ("14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b "
        "15_078c 15_085a 15_090a 15_090b 15_091a 15_091b 15_097a 15_100a 15_100b "
        "16_103a 16_115b 16_133a 16_134a").split()


def check(file, expected):
    with file.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"unrecognized version of {file.name}")


def verified_source(codas, folder):
    for line in (HERE/"inputs.txt").read_text().splitlines():
        digest, name = line.split()
        check(MANIFEST if name == "experiments/inputs.sha256" else ROOT/name, digest)
    manifest = dict(line.split("  ", 1)[::-1] for line in
                    MANIFEST.read_text().splitlines() if "  " in line)
    check(Path(codas), manifest["retag.csv"])
    source = {}
    for suffix in TAGS:
        tag = "sw"+suffix
        name = tag+("prh13.mat" if suffix == "16_134a" else "prh10.mat")
        source[tag] = Path(folder)/name
        check(source[tag], manifest["S06/"+name])
    os.environ.update(S06_REPAIR="faults,end,compass", S06_COMPASS="acc")
    sys.path.insert(0, str(PARENT))
    import after
    return source, after


def series(path, s06, start):
    # Same S06 corrections, new time aggregation and threshold crossing code.
    mat = s06.loadmat(path, variable_names=["fs", "pitch", "head", "p"])
    fs = float(mat["fs"].item())
    n = int(len(mat["p"])/fs)
    bounds = np.ceil(np.arange(n+1)*fs).astype(int)
    k = bounds[-1]
    a, b = (np.nan_to_num(mat[v].ravel()[:k]) for v in ("pitch", "head"))
    body = np.array([np.cos(a)*np.cos(b), np.cos(a)*np.sin(b), np.sin(a)])
    dirs = np.add.reduceat(body, bounds[:-1], axis=1).T
    dirs /= np.maximum(np.linalg.norm(dirs, axis=1)[:, None], 1e-9)
    p = np.add.reduceat(mat["p"].ravel()[:k], bounds[:-1])/np.diff(bounds)
    times = np.arange(start+10, n-40)
    earlier, later = dirs[times], dirs[times+10]
    change = np.arctan2(np.linalg.norm(np.cross(earlier, later), axis=1),
                        np.einsum("ij,ij->i", earlier, later))
    band = np.searchsorted([2, 10, 100, 400], p[times], side="right")
    high = np.zeros(len(times), bool)
    for level in range(5):
        idx = np.flatnonzero(band == level)
        if len(idx) > 200:
            threshold = np.percentile(change[idx], 95, method="linear")
            high[idx] = change[idx] > threshold
    t = times[high]
    return n, t[np.diff(t, prepend=-1000) > 10]


def calls(codas):
    tag_calls = defaultdict(list)
    with open(codas, newline="", encoding="utf8") as f:
        for row in csv.DictReader(f):
            if not row["Focal"]:
                continue
            yr = int(row["Date"].split("-")[-1])
            tag = "sw"+str(yr)[2:]+"_"+row["Tag"][2:]
            a = float(row["TsTo"])
            tag_calls[tag].append((a, float(row["Duration"] or 0), bool(float(row["Focal"]))))
    return tag_calls


def interval(v):
    # One or many panels, with (..., D, 2) counts ordered after, before.
    total = v.sum(axis=-2)
    ratio = (total[..., 0]+.5)/(total[..., 1]+.5)
    sub = total[..., None, :]-v
    leave = (sub[..., 0]+.5)/(sub[..., 1]+.5)
    d = v.shape[-2]
    scale = np.std(np.log(leave), axis=-1)*np.sqrt(d-1)*student.ppf(.975, d-1)
    return ratio, ratio*np.exp(-scale), ratio*np.exp(scale), leave


def replay(codas, folder, verbose=True):
    source, parent = verified_source(codas, folder)
    tag_calls = calls(codas)
    assert set(tag_calls) == set(source)
    track, eligible = [], []
    counts, other = Counter(), Counter()
    for tag, path in source.items():
        start = START.get(tag, 0)
        day = date(2000+int(tag[2:4]), 1, 1)+timedelta(days=int(tag[5:8])-1)
        n, marks = series(path, parent.L.s06, start)
        p, axis, effort = parent.L.movement(path)
        act = parent.L.acts(p, axis, effort, start)[ACT]
        assert n == len(p) and np.array_equal(marks, np.flatnonzero(act[0] & act[1])), tag
        counts["turns"] += len(marks)
        track.append(dict(tag=tag, date=day, n=n, start=start, acts={ACT: act}, codas=tag_calls[tag]))
        last = -np.inf
        for a, b, own in sorted((a, a+dur, own) for a, dur, own in tag_calls[tag]):
            isolated = a >= last+120
            last = max(last, b)
            if own:
                continue
            counts["nonfocal"] += 1
            if not isolated:
                continue
            counts["isolated"] += 1
            l, h = int(np.floor(a)), int(np.floor(b))+1
            if l-30 < start+10 or h+30 >= n:
                continue
            pre = marks[(marks >= l-30) & (marks < l)]
            post = marks[(marks >= h) & (marks < h+30)]
            vals = [len(post), len(pre), sum(pre+10 >= l), sum(pre+10 >= h),
                    sum(post+10 < h+30), sum(pre+10 < l)]
            eligible.append((day, tag, a, h-l, vals))
            other[tag] += 1
    ordered = sorted(eligible)
    by_date = sorted(set(v[0] for v in ordered))
    grouped = np.zeros((len(by_date), 7), int)
    for day, _, _, _, vals in ordered:
        grouped[by_date.index(day)] += [1, *vals]
    original = parent.around(track, ACT, 30)
    saved = next(s for s in (PARENT/"after.txt").read_text().splitlines()
                 if "turns sharply, 30 s, another" in s)
    assert saved.endswith(original)
    full, inside = grouped[:, 1:3], grouped[:, 5:7]
    assert (len(by_date), len(ordered), *full.sum(0)) == (11, 57, 16, 25)
    assert np.allclose(np.round(interval(full)[:3], 2), [.65, .27, 1.55])
    if verbose:
        print("tags", len(source), "turn marks agree", counts["turns"],
              "other marks", counts["nonfocal"], "after gap or first", counts["isolated"],
              "used", len(ordered), "on tags", len(other))
        print("published routine", original)
        print("date calls after before ending-at-or-beyond-L ending-at-or-beyond-H"
              " contained-after contained-before")
        for day, row in zip(by_date, grouped):
            print(day, *row)
        print("all", *grouped.sum(0))
        for label, v in (("published", full), ("contained", inside)):
            ratio, lo, hi, leave = interval(v)
            print(label, "ratio %.5f [%.5f, %.5f] omit-date %.5f to %.5f" %
                  (ratio, lo, hi, leave.min(), leave.max()))
        print("H-L counts", sorted(Counter(r[3] for r in ordered).items()))
    return np.array([by_date.index(r[0]) for r in ordered]), np.array([r[3] for r in ordered]), parent


if __name__ == "__main__":
    replay(*sys.argv[1:])
