"""Paired positive and negative interventions on the same Savannah sites."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from center import E, FS, CONE, analyse, links

sys.path.insert(0, str(E / "both-edges"))
from measure import VIEWS, CAL, digest, savannah
from roster import read, save

CHECKS = {r["view"]: r for r in read(E / "both-edges/v-audio.csv")}
ARMS = ("pulse", "sham", "split", "stagger")


def check():
    assert __debug__ and sys.byteorder == "little"
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        wanted, f = line.split()
        assert sha256((E / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == wanted, f
    assert list(CHECKS) == [v for v in VIEWS if v.startswith("V")]
    assert len(CHECKS) == 181 and len({VIEWS[k]["date"] for k in CHECKS}) == 49


def select(first):
    t = first.t
    last = -48000
    for i, (p, r) in enumerate(zip(t, first.rows)):
        if not (8*FS <= p < 172*FS and p-last >= 48000):
            continue
        if r[1] < 18 or r[7] < .65 or r[6] >= .2:
            continue
        if (i and p-t[i-1] <= 320) or (i+1 < len(t) and t[i+1]-p <= 320):
            continue
        yield i
        last = p


def taper(n, flat):
    d = np.maximum(0, np.abs(np.arange(-n, n))-flat)
    return (1+np.cos(np.pi*d/(n-flat))) / 2


def edit(x, sites, power, noise, arm):
    assert arm in (*ARMS, "common")
    offsets = (7,)*4 if arm in ("pulse", "sham") else (1, 3, 5, 7)
    mix, hann = taper(640, 480), taper(128, 80)
    y = x.copy()
    for p in sites.t:
        bg = np.stack([x[c, p+d*FS-640:p+d*FS+640] for c, d in enumerate(offsets)])
        seg = bg*mix + x[:, p-640:p+640]*(1-mix)
        if arm in ("pulse", "stagger", "common"):
            gain = np.sqrt(10**1.6 * noise[p//FS] / power[p])
            for c in range(4):
                a = 512 + (16*c if arm == "stagger" else 0)
                channel = 0 if arm == "common" else c
                seg[c, a:a+256] += x[channel, p-128:p+128]*hann*gain
        y[:, p-640:p+640] = seg
    return y


def outcome(p, u, first, extra, guard):
    # The digits describe nested sets. Prefer an ordinary detection
    # even if another peak just fits at the opposite edge.
    time = direction = 0
    for picks, flags in ((first, None), (extra, guard)):
        a, b = picks.t.searchsorted([p-64, p+65])
        for i in range(a, b):
            level = 1 if flags is None else 3 if flags[i] else 2
            if not time or (time == 2 and level == 3):
                time = level
            if picks.u[i] @ u >= CONE and (not direction or (direction == 2 and level == 3)):
                direction = level
    return f"{time}{direction}"


def one(arg):
    out, key = arg
    r, ref = VIEWS[key], CHECKS[key]
    x, header, raw = savannah(out, r)
    assert (header, raw, digest(x)) == (ref["header"], ref["raw"], ref["converted"]), key
    cal = CAL[r["device"]]
    first, extra, guard, power, noise = analyse(x, cal)
    assert len(first.t) == int(ref["marks"])
    matching = links.detect(x, cal, 0)
    assert np.array_equal(first.t, matching.t) and np.array_equal(first.u, matching.u)
    sites = first.subset(list(select(first)))
    counts = [key, r["date"], len(first.t), len(extra.t), guard.sum(), len(sites.t)]
    rows = [[key, p] for p in sites.t]
    if rows:
        for arm in ARMS:
            y = edit(x, sites, power, noise, arm)
            original, refit, passed, _, _ = analyse(y, cal)
            for row, p, u in zip(rows, sites.t, sites.u):
                row.append(outcome(p, u, original, refit, passed))
    return counts, rows


def main(out, jobs):
    check()
    assert not out.is_relative_to(E.parent)
    (out / "clips").mkdir(parents=True, exist_ok=True)
    cache = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else out
    assert not cache.is_relative_to(E.parent) and (cache / "clips").is_dir()
    files, trials = [], []
    with ProcessPoolExecutor(jobs) as pool:
        for counts, rows in pool.map(one, [(cache, k) for k in CHECKS]):
            files.append(counts)
            trials.extend(rows)
            if len(files) % 20 == 0 or len(files) in (1, len(CHECKS)):
                print(len(files), "recordings checked", flush=True)
    save(out / "files.csv", "view date marks refits extras sites".split(), files)
    save(out / "trials.csv", ["view", "t", *ARMS], trials)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv) > 2 else 1)
