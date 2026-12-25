"""Our own measurements behind the score, one row for each caller and each comparison moment. Asked for by @DenisSergeevitch in review of #2759.

    python3 -I moments.py write WORK moments.csv.gz     # from the kept click times, silence.py clicks and rows
    python3 -I moments.py read moments.csv.gz           # the counts from the table alone, needs numpy only

Columns: recording; week (days since 1970 divided by 7); who (caller or other); moment (s from the start of the recording); silence (s); share of
hunting steps so far; loudness (dB, middle of the last 20 hunting clicks); pace (s, usual gap); crowded clicks per 20 s of silence; again (1 if a step
with two hunting clicks follows within 120 s, the planned outcome); clicks (hunting clicks in these 120 s).
All moments that pass rules 1 to 6 of plan.md but for the limit on crowding, which `read` applies. No sound and no single click."""
import csv
import gzip
import io
import sys
from pathlib import Path

import numpy as np

HEAD = "recording week who moment silence share loudness pace crowded again clicks".split()


def write(work, out):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import silence as s
    extra, rows = [], []

    def again(self, i, az):
        """as in silence.py, and keep the moment and the number of hunting clicks"""
        x = self.t[(abs(s.turn(self.az - az)) < s.BEAM) & (self.t >= i * s.STEP) & (self.t < i * s.STEP + s.AHEAD)]
        h = s.hunting(x)
        extra.append((i * s.STEP, len(h)))
        return bool(len(x) and (np.bincount((x[h] // s.STEP).astype(int)) >= 2).any())

    s.Beams.again = again
    for y in "2022", "2024":
        for name in sorted(r["recording"] for r in s.pick(y)):
            z, found = np.load(work / (name + ".npz")), np.load(work / "rows" / (name + ".npz"))["forward"]
            t, az, level, n = *(z[q].astype(float) for q in ("t", "az", "s")), int(z["seconds"])
            m = (t >= 0) & (t < n)
            extra.clear()
            for (who, silence, share, loud, pace, crowd, back), (moment, k) in zip(s.recording(t[m], az[m], level[m], n, found, True), extra, strict=True):
                rows.append((name, s.week(name), "caller" if who else "other", moment, silence, f"{share:.6f}", f"{loud:.4f}", f"{pace:.5f}", f"{crowd:.4f}", int(back), k))
    text = io.StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerow(HEAD)
    w.writerows(rows)
    out.write_bytes(gzip.compress(text.getvalue().encode(), 9, mtime=0))
    print(len(rows), "rows written")


def read(path, least=0, draws=20000):
    """rules 6, 8 and 9 of plan.md once more, without silence.py. least: hunting clicks a return needs"""
    with gzip.open(path, "rt", newline="") as f:
        R = list(csv.DictReader(f))
    col = lambda k: np.array([float(r[k]) for r in R])
    name, caller = np.array([r["recording"] for r in R]), np.array([r["who"] == "caller" for r in R])
    year = np.array([n.split(".")[0] for n in name])                          # one recorder a season
    week, silence, share, loud, crowd = (col(k) for k in ("week", "silence", "share", "loudness", "crowded"))
    back = (col("again") == 1) & (col("clicks") >= least)
    ok, out, alone = crowd <= 1, [], 0
    for i in np.flatnonzero(caller & ok):
        p = ok & ~caller & (year == year[i]) & (name != name[i]) & (silence == silence[i]) & (share >= share[i] / 2) & (share <= share[i] * 2) & (abs(loud - loud[i]) <= 5)
        if len(set(name[p])) < 3:
            alone += 1
        else:
            out.append((week[i], back[i], back[p].mean()))
    out = np.array(out, float)
    u, k = np.unique(out[:, 0], return_inverse=True)
    A, E = np.bincount(k, out[:, 1]), np.bincount(k, out[:, 2])
    j = np.random.default_rng(0).integers(0, len(u), (draws, len(u)))
    lo, hi = np.percentile(A[j].sum(1) / E[j].sum(1), [2.5, 97.5])
    return (f"{A.sum():.0f} of {len(out)} callers, expected {E.sum():.1f}, ratio {A.sum() / E.sum():.2f} ({lo:.2f} to {hi:.2f}), {len(u)} weeks; "
            f"left out: {(caller & ~ok).sum()} crowded, {alone} without three recordings to compare with"), (caller.sum(), (~caller).sum(), len(set(name[~caller])))


if __name__ == "__main__":
    if sys.argv[1] == "write":
        write(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        for least, label in (0, "the plan, two hunting clicks in one step"), (3, "three hunting clicks or more"):
            line, n = read(sys.argv[2], least)
            if not least:
                print(f"{n[0]} callers, {n[1]} moments of other whales in {n[2]} recordings")
            print(f"{label}: {line}")
