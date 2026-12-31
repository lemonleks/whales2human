"""After seeing the transfer result, separate refitting from changes on cued rows."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study
import transfer


def increment(eta, y, mark):
    if not mark.any():
        return 0.
    return brentq(lambda b: b + (expit(eta[mark] + b) - y[mark]).sum(), -100, 100)


def allocate(rows, own, motion, offset):
    y = rows.event.to_numpy(float)
    h = rows.recent.to_numpy()
    days = rows.date.to_numpy()
    out = np.zeros((len(rows), 6))
    gaps = {}
    for d in sorted(set(days)):
        v = days == d
        out[v, 0] = logit((.5+y[~v].sum())/(1+sum(~v)))
        for j, x in enumerate([own, motion, np.c_[motion, h]], start=1):
            b, _ = transfer.fit(x[~v], y[~v], offset[~v])
            eta = offset + x @ b
            out[v, j] = eta[v]
            if j == 2:
                gaps[d] = (x[v].mean(0) - x[~v].mean(0)) * b
            if j < 3:
                out[v, j+3] = eta[v] + increment(eta[~v], y[~v], h[~v])*h[v]
    loss = np.logaddexp(0, (1-2*y[:, None])*out)/np.log(2)
    g = loss[:, 2]-loss[:, 3]
    print("loss bits: frequency / baseline / motion / refit cue / frozen baseline+cue / frozen motion+cue")
    print(*(f"{a:.6f}" for a in loss.sum(axis=0)))
    print("B ticks marked events | cue gain, of which marked and unmarked | frozen baseline, motion gains")

    def show(name, idx):
        vals = (g[idx].sum(), g[idx & h].sum(), g[idx & ~h].sum(),
                (loss[idx, 1]-loss[idx, 4]).sum(), (loss[idx, 2]-loss[idx, 5]).sum())
        print(name, int(idx.sum()), int(h[idx].sum()), int(y[idx].sum()),
              *(f"{v:.6f}" for v in vals))
    for tag in sorted(set(rows.b)):
        show(tag, rows.b.to_numpy() == tag)
    show("all", np.ones(len(y), bool))
    print("day max probability, max single loss (bits): baseline / motion / refit cue")
    for d in sorted(set(days)):
        v = days == d
        print(d, *(f"{expit(out[v, j]).max():.6f} {loss[v, j].max():.5f}" for j in (1, 2, 3)))

    if motion.shape[1] == 14:
        names = ("constant age duration peak depth slope wet60 wet300 "
                 "over5 shallow local earlier A50 Amoving").split()
        print("date observed / expected frequency B motion refit / largest mean logit shift")
        assert set(gaps) == set(days)
        for d, vector in gaps.items():
            v = days == d
            k = np.argmax(abs(vector))
            print(d, int(y[v].sum()), *(f"{u:.4f}" for u in expit(out[v, :4]).sum(0)),
                  names[k], f"{vector[k]:.4f}")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    study.verify(study.EXP.parent, HERE / "repo.sha256")
    paths = study.verify(root, HERE / "inputs.sha256")
    x = study.historical(root)
    a = np.ones((len(x), 1))
    print("HISTORICAL")
    allocate(x, a, np.c_[a, x.deep_a], x.eta.to_numpy())
    seg = list(study.segments(root, paths))
    f = study.pairs(study.ticks(seg).dropna(subset=["event"]), seg)
    f = f[f.wet].copy()
    f["date"] = f.b.str[:8]
    m = transfer.features(f, seg)
    print("FORWARD")
    allocate(f, m[:, :-2], m, np.zeros(len(f)))
