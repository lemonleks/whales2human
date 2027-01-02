"""T-300. Sweep the decision clock on the two pre-exposure pairs."""
import argparse
from collections import Counter, defaultdict
import csv
import io
from pathlib import Path
import zipfile

import numpy as np
import pymupdf

from . import buzz_ffi as ffi
from . import buzz_level as level

ZIP = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
# S101B local seconds to seconds relative to the first pass, per #127 and #300.
OFFSET = {"182a": 60953-80280, "182b": 62236-80280,
          "186a": 61431-101520, "186b": 83338-101520}


def circles(page):
    grid = [g["rect"][0] for g in page.get_cdrawings() if len(g["items"]) == 1
            and .85 < (g.get("color") or [0])[0] < .90 and 390 < g["rect"][1] < 545
            and g["rect"][0] == g["rect"][2] and g["rect"][3]-g["rect"][1] > 140]
    ticks = [-3600*float(w[4]) for w in page.get_text("words")
             if w[0] > 58 and 660 < w[1] < 689]
    # The key has the same blue symbol immediately right of the axes.
    left, _, right, _ = next(g["rect"] for g in page.get_cdrawings()
                             if g["type"] == "f" and g["fill"] == (1., 1., 1.)
                             and 390 < g["rect"][1] < 395 and g["rect"][2]-g["rect"][0] > 300)
    centres = []
    for g in page.get_drawings():
        r, color = g["rect"], g["fill"]
        if (g["type"] == "f" and color and color[2] > .9 and max(color[:2]) < .1
                and 4 < r.width < 14 and 4 < r.height < 14 and 390 < (r.y0+r.y1)/2 < 555
                and left <= (r.x0+r.x1)/2 <= right):
            centres.append((r.x0+r.x1)/2)
    return np.sort(np.polyval(np.polyfit(sorted(grid), ticks, 1), centres))


def inputs(pdf, archive):
    ffi.slowing.check(pdf, ffi.PLOTS)
    ffi.slowing.check(archive, ZIP)
    with zipfile.ZipFile(archive) as z:
        s = z.read("IsojunnoMiller_2018_btab.csv").decode()
    table = defaultdict(list)
    for r in csv.DictReader(io.StringIO(s)):
        tag = r["ind"].removeprefix("sw17_")
        if tag in OFFSET:
            table[tag].append(round(float(r["sfromtot"])+OFFSET[tag], 6))
    tracks, marks, listed = {}, {}, {}
    with pymupdf.open(pdf) as doc:
        for tag, no in ffi.EARLY.items():
            page = doc[no-1]
            x, y = list(ffi.panel(page))[1]
            tracks[tag] = x, y
            marks[tag] = circles(page)
            listed[tag] = np.sort(table[tag])
            error = np.min(abs(marks[tag][:, None]-listed[tag]), axis=1)
            print("alignment", tag, len(marks[tag]), (error <= 3).sum(),
                  np.median(error), error.max(), marks[tag][error.argmax()])
    return tracks, marks, listed


def windows(tracks, b, a):
    x, y = tracks[b]
    u, v = tracks[a]
    count = Counter()
    start = int(np.ceil(max(x[0]+300, u[0]+360)))
    end = int(np.floor(min(x[-1]-60, u[-1])))
    for t in range(start, end+1):
        count["available"] += 1
        ia, ja = np.searchsorted(u, [t-360, t], side="right")-1
        ib = x.searchsorted(t-300, side="right")-1
        if np.diff(u[ia:u.searchsorted(t)+1]).max() > 6.1 or np.diff(x[ib:x.searchsorted(t+60)+1]).max() > 6.1:
            count["gap"] += 1
            continue
        p, q, r, d, e, f, g = x.searchsorted(t+np.array([-240,-195,-180,-120,-60,-15,0]), side="right")-1
        prev, last = y[e]-y[d], y[g]-y[e]
        sign = np.sign(last)
        if y[g] < 100 or min(abs(prev), abs(last)) < 20 or prev*sign <= 0:
            count["travel"] += 1
            continue
        recent = sign*(y[g]-y[f])
        if recent < 3 or max(sign*(y[f:g+1]-y[g])) > 2:
            count["slowing"] += 1
            continue
        prior = (sign*(y[r]-y[p]) >= 20 and sign*(y[r]-y[q]) >= 3
                 and max(sign*(y[q:r+1]-y[r])) <= 2)
        history = (y[g]/500, last/100, prev/100, abs(last)/100, abs(prev)/100,
                   recent/abs(last), abs(y[g]-v[ja])/500)
        # Only the outcome uses pressure vertices after the decision.
        h, i = x.searchsorted([t+45, t+60], side="right")-1
        turn = max(sign*(y[g:i+1]-y[i])) >= 10 and sign*(y[h]-y[i]) >= 3
        count["used"] += 1
        yield t, history, int(turn), prior
    print("coverage", b, start, end, dict(count))


def flags(marks, end):
    return np.diff(np.searchsorted(marks, end[:, None]+np.arange(-300, 1, 60)), axis=1) > 0


def grids(pool, marks, shift, prior, details):
    grouped = defaultdict(list)
    for (b, a), entries in pool.items():
        rows = [row for row in entries if not prior or row[3]]
        t, history, turn, _ = zip(*rows)
        t = np.array(t)
        target = np.array(turn)
        own = flags(marks[b], t).mean(axis=1)
        cue = flags(marks[a]+shift, t-60)
        order = cue @ np.arange(-2, 3)/6
        motion = np.array(history)
        design = np.column_stack((np.ones(len(t)), motion[:, :6], own,
                                  motion[:, 6], cue.mean(axis=1)))
        for phase in range(60):
            pick = t % 60 == phase
            grouped[b[:3], phase].append((design[pick], target[pick], order[pick], t[pick], b))
            if details:
                for j in np.flatnonzero(pick):
                    print("row", b, t[j], target[j], int(rows[j][3]),
                          "".join(map(str, cue[j].astype(int))), *design[j, 1:])
    return grouped


def evaluate(pool, marks, label, shift=0, prior=False, details=False, peak=None):
    print("version", label)
    groups = grids(pool, marks, shift, prior, details)
    fits = {}
    for key, records in groups.items():
        x = np.vstack([r[0] for r in records])
        y = np.concatenate([r[1] for r in records])
        if not all(len(r[0]) for r in records) or y.sum() == 0 or y.sum() == len(y):
            print("insufficient", key, [len(r[0]) for r in records], y.sum())
            continue
        fits[key] = level.fit(x, y)
    if len(fits) != len(groups):
        return
    # Test origin on rows, training origin on columns.
    scores, influence = [], {}
    adjusted = np.zeros((60, 60))
    for day, other in (("182", "186"), ("186", "182")):
        beta = np.stack([fits[other, k] for k in range(60)]).T
        per_grid = []
        for k in range(60):
            values = []
            for x, y, order, times, tag in groups[day, k]:
                logit = x @ beta
                z = logit[:, :, None]+level.WEIGHT*order[:, None, None]*np.array([0, 1, -1])
                loss = np.logaddexp(0, z)-z*y[:, None, None]
                values.append(loss.mean(axis=0))
                if peak is not None and tag == "182a":
                    for j, t in enumerate(times):
                        if t in peak:
                            adjusted[k] += (loss[j, :, 0]-loss[j, :, 1])/(4*len(y))
                if details:
                    for t, row, event in zip(times, loss[:, k], y):
                        influence[tag, t] = (int(event), (row[0]-row[1])/(4*len(y)))
                        print("loss", tag, t, *row)
            score = np.mean(values, axis=0)
            per_grid.append(score)
            counts = np.sum([[len(u), u.sum(), (v != 0).sum(), u[v != 0].sum()]
                             for _, u, v, _, _ in groups[day, k]], axis=0)
            print("grid", day, k, *counts, *score[k])
        scores.append(np.stack(per_grid))
    joint = (scores[0]+scores[1].transpose(1, 0, 2))/2
    for name, cube in zip(("182", "186", "common", "separate"), [*scores, joint, joint]):
        vals = cube.reshape(-1, 3) if name == "separate" else cube[np.arange(60), np.arange(60)]
        diff = vals[:, 1, None]-vals[:, [0, 2]]
        print("summary", label, name, *vals.mean(axis=0), *diff.min(axis=0),
              *diff.max(axis=0), *(diff > 0).sum(axis=0), (diff > 0).all(axis=1).sum(),
              (diff < 0).all(axis=1).sum())


    if peak is not None:
        base, later, reverse = joint.transpose(2, 0, 1)
        won = (later < base) & (later < reverse)
        replacement = later+adjusted
        both = (replacement < base) & (replacement < reverse)
        print("replace", len(peak), won.sum(), (won & (replacement < base)).sum(),
              (won & both).sum(), (~won & both).sum())
        for i, j in zip(*np.where(won)):
            print("schedule", i, j, base[i,j]-later[i,j], base[i,j]-replacement[i,j],
                  reverse[i,j]-replacement[i,j])
    if details:
        return joint, influence


def inspect(joint, influence, marks, tracks):
    for phase in (0, 51):
        gain = joint[phase, phase, 0]-joint[phase, phase, 1]
        print("winning", phase, gain)
        for (tag, t), (event, saved) in influence.items():
            if t % 60 == phase and event and saved >= gain:
                print("pivotal", tag, t, saved, gain-saved)
                # Post hoc: do two decisions share the same pressure extreme?
                x, y = tracks[tag]
                prev, start, end = x.searchsorted([t-60, t, t+60], side="right")-1
                sign = np.sign(y[start]-y[prev])
                path = sign*y[start:end+1]
                peaks = x[start:end+1][path == path.max()]
                print("extreme", tag, t, peaks[0], peaks[-1], path.max()-path[-1])
                a = tag[:3]+("a" if tag[3] == "b" else "b")
                for j in (t-1, t, t+1):
                    if (tag, j) in influence:
                        bits = flags(marks[a], np.array([j-60]))[0]
                        print("adjacent", j, influence[tag, j][0], "".join(map(str, bits.astype(int))))
                    else:
                        print("adjacent", j, "excluded")


def run(pdf, archive, details, clicks=None):
    tracks, marks, listed = inputs(pdf, archive)
    pool = {(b, a): list(windows(tracks, b, a)) for b in tracks for a in tracks
            if b != a and b[:3] == a[:3]}
    result = evaluate(pool, marks, "plot", details=details)
    if details and result is not None:
        inspect(*result, marks, tracks)
    evaluate(pool, listed, "listed")
    for shift in (-3, 3):
        evaluate(pool, marks, f"shift{shift}", shift=shift)
    evaluate(pool, marks, "prior", prior=True)
    if clicks:
        from .buzz_peak_audit import audit
        peak = audit(tracks, pool, archive, clicks)
        evaluate(pool, marks, "attribution", peak=peak)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--clicks", type=Path, help="S429C clall.txt for the peak audit")
    args = parser.parse_args()
    run(args.pdf, args.archive, args.rows, args.clicks)
