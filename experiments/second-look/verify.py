"""Independent replay for both tests, including Savannah control exceptions."""
from pathlib import Path
import sys
from types import FunctionType

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "both-edges"))
from measure import CAL, VIEWS, digest, links, read, savannah

L = links.lander
FS = 16000
CONE = np.cos(np.deg2rad(6))
ARMS = ("pulse", "sham", "split", "stagger")


def history(t, u, original):
    prev = [s for s, v in original.items() if t - 38400 <= s <= t - 2400 and v @ u >= CONE]
    if not prev:
        return False
    b = prev[-1]
    a = max((s for s in prev if s <= b - 2400), default=None)
    if a is None:
        return False
    x, y = b - a, t - b
    return 5600 <= x <= 19200 and 5600 <= y <= 19200 and 5 * abs(x - y) <= x


def isolated(marks):
    # Test every guarded addition against the same unpruned pool, in both directions.
    pool = {t: u for t, (u, k) in marks.items() if k != 2}
    out = {}
    for t, u in pool.items():
        k = marks[t][1]
        if k == 3 and any(0 < abs(t-s) <= 2400 and (abs(t-s) <= 320 or u @ v >= CONE)
                          for s, v in pool.items()):
            k = 2
        out[t] = (u, k)
    return out


def detect(wave, cal, strict=False):
    y = np.stack([links.band(x, L.SOS) for x in wave])
    power = links.energy(y, 8)

    def fit(signal):
        # Shift the filtered waveform only. Pick and measure power on the original clock.
        channels = iter(signal)
        scope = dict(vars(L), _band=lambda x, sos: next(channels),
                     _energy=lambda x, w: power, _pick=links.pick)
        rows, noise = FunctionType(L.detect.__code__, scope, argdefs=L.detect.__defaults__)(wave)
        rows, u = L.directions(L.usable(rows).astype("f4"), cal)
        keep = rows[:, 8] < 4.6
        t = np.rint(rows[keep, 0].astype(float) * FS).astype(int)
        return dict(zip(t, u[keep])), rows[keep], noise

    base, rows, noise = fit(y)
    shifted, _, _ = fit(np.roll(y, 24, axis=1))
    marks = {t: (u, 1) for t, u in base.items()}
    for t, u in shifted.items():
        if t not in base:
            marks[t] = (u, 3 if history(t, u, base) else 2)
    sites = {}
    for (t, u), r in zip(base.items(), rows):
        if not (8 * FS <= t < 172 * FS and r[1] >= 18 and r[7] >= .65 and r[6] < .2):
            continue
        if t - max(sites, default=0) >= 48000 and sum(abs(s-t) <= 320 for s in base) == 1:
            sites[t] = (u, np.sqrt(10**1.6 * noise[t // FS] / power[t]))
    return (isolated(marks) if strict else marks), sites


def taper(radius, flat):
    offset = np.arange(-radius, radius)
    return offset, np.cos(np.maximum(abs(offset) - flat, 0) * np.pi / (2 * (radius - flat)))**2


def mix(x, sites, arm):
    y = x.copy()
    i, w = taper(640, 480)
    j, h = taper(128, 80)
    for t, (_, gain) in sites.items():
        for c in range(4):
            dt = 2*c + 1 if arm in ("split", "stagger", "common") else 7
            buf = (1 - w) * x[c, t+i] + w * x[c, t+i+dt*FS]
            if arm in ("pulse", "stagger", "common"):
                lag = 16*c if arm == "stagger" else 0
                buf[640+j+lag] += h * x[0 if arm == "common" else c, t+j] * gain
            y[c, t+i] = buf
    return y


def score(marks, t, u):
    def best(codes):
        return next((str(k) for k in (1, 3, 2) if k in codes), "0")

    close = [(v, k) for s, (v, k) in marks.items() if abs(t-s) <= 64]
    return best([k for v, k in close]) + best([k for v, k in close if v @ u >= CONE])


def verify(cache, tables=HERE, strict=False):
    assert __debug__
    files = {r["view"]: r for r in read(tables / ("dates.csv" if strict else "files.csv"))}
    trials = read(tables / ("veto.csv" if strict else "trials.csv"))
    if strict:
        sys.path.insert(0, str(HERE))
        import veto
        keys = {min(k for k in files if k.startswith(p)) for p in "EF"}
        fields = ("marks", "guarded", "strict", "sites")
        arms = ARMS + ("common",)
    else:
        checks = {r["view"]: r for r in read(HERE.parent / "both-edges/v-audio.csv")}
        # First file per instrument, plus the observed control exceptions.
        keys = {"V509_001", "V679_001"}
        keys.update(a["view"] for a in trials if a["split"] != "00" or a["stagger"] != "00"
                    or a["sham"][0] == "3")
        fields = ("marks", "refits", "extras", "sites")
        arms = ARMS
    for key in sorted(keys):
        if strict:
            x = veto.load(cache, key)
            cal = veto.old["CAL"][files[key]["device"]]
        else:
            r, ref = VIEWS[key], checks[key]
            assert (cache / "clips" / (r["file"][:-5] + ".clip")).is_file()
            x, header, raw = savannah(cache, r)
            assert (header, raw, digest(x)) == (ref["header"], ref["raw"], ref["converted"])
            cal = CAL[r["device"]]
        marks, sites = detect(x, cal, strict)
        codes = [k for _, k in marks.values()]
        if not strict:
            assert codes.count(1) == int(ref["marks"])
        counts = codes.count(1), len(marks) - codes.count(1), codes.count(3), len(sites)
        assert counts == tuple(int(files[key][s]) for s in fields)
        cases = [a for a in trials if a["view"] == key]
        assert [int(a["t"]) for a in cases] == list(sites)
        for arm in arms:
            found, _ = detect(mix(x, sites, arm), cal, strict)
            for a, (t, (u, _)) in zip(cases, sites.items()):
                assert score(found, t, u) == a[arm], (key, t, arm)
        print(key, len(sites), "sites verified in", len(arms), "arms")


if __name__ == "__main__":
    strict = sys.argv[-1] == "--veto"
    verify(*map(Path, sys.argv[1:-1] if strict else sys.argv[1:]), strict=strict)
