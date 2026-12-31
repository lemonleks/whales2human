"""Clock scenarios and a one-sided travel-time test for the March windows."""
from collections import Counter
from fractions import Fraction as F
from math import ceil, floor, isfinite

ESSENTIAL = {2, 5, 8, 9, 12, 13, 16, 18, 19, 20, 21, 22, 23, 24, 29, 30}
TICK = F(1, 1000)
Q = F(1, 20000)  # 50 ppm
RATE = 1-Q, 1+Q
RUN = F("3833.84")
PHOTO = F(3832)
CENTRAL = (3823, 3839)
MODES = ((3675, 3691), CENTRAL, (3971, 3987))
LIMITS = ((60, 26678), (60, 21683))
H, V = 2, 15


def windows(rows):
    """Freeze the original ordering and hard breaks from T-4557."""
    seq = [r for r in rows if r["Tag"] == "sw061b"]
    seq.sort(key=lambda r: F(r["TsTo"]))
    times = Counter(F(r["TsTo"]) for r in seq)
    retained = 0
    prev = None
    result = {}
    for row in seq:
        u = F(row["TsTo"])
        if times[u] > 1 or F(row["Focal"] or -1) not in (0, 1):
            prev = None
            continue
        retained += 1
        if prev is not None and prev[1] == row["REC"] and 10 < u-prev[0] <= 20:
            result[len(result)+1] = (u-10, prev[0]+10)
        prev = u, row["REC"]
    assert retained == 1266 and len(result) == 32
    assert result[9][1]-result[9][0] == F("1.4731")
    return result


def depth(values, span, limits, gap, error):
    i, j = floor(10*(span[0]-gap)), ceil(10*(span[1]+gap))
    if i < 10*limits[0] or j > 10*limits[1] or j >= len(values):
        return None
    p = values[i:j+1]
    if not p or not all(map(isfinite, p)):
        return None
    guard = error + RATE[1]*V/10
    low = F(floor(F(min(p))*1000), 1000)
    high = F(ceil(F(max(p))*1000), 1000)
    return low-guard, high+guard


def lag(z, radius):
    """Lower limit for remote reception minus local reception in A seconds."""
    local = F(radius, 1450-V)
    return min(H, max(F(), z-radius-V*local)/1600-local)


def bound(pressures, w, offsets=CENTRAL, rates=RATE, stress=False):
    a, b = w[0]-TICK, w[1]+TICK
    if a-H-offsets[1] <= 0:
        return None
    x = (a-H-offsets[1])/F(rates[1])
    y = (b+H-offsets[0])/F(rates[0])
    gap, error, radius = (10, 50, 50) if stress else (5, 20, 20)
    at_a = depth(pressures[0], (a, b), LIMITS[0], gap, error)
    at_b = depth(pressures[1], (x, y), LIMITS[1], gap, error)
    if at_a is None or at_b is None:
        return None
    z = max(F(), at_a[0]-at_b[1], at_b[0]-at_a[1])
    return lag(z, radius)


def scenarios(pressures, w):
    modes = [bound(pressures, w, v) for v in MODES]
    return {
        "central": modes[1],
        "photo": bound(pressures, w, (PHOTO, PHOTO), (1, 1)),
        "train": bound(pressures, w, (RUN, RUN), (1, 1)),
        "all": None if None in modes else min(modes),
        "stress": bound(pressures, w, stress=True),
    }


def incompatible(w, x, lower, offset, rate):
    """Return impossible roles for one B mark. Either or both can be excluded."""
    dmin = offset[0]+rate[0]*(x-TICK)-(w[1]+TICK)
    dmax = offset[1]+rate[1]*(x+TICK)-(w[0]-TICK)
    return dmax < lower, dmin > -lower


def report(pressures, intervals, ticks, scale):
    scores = {rank: scenarios(pressures, w) for rank, w in intervals.items()}
    print("rank needed width_s central_ms photo_ms train_ms all_modes_ms stress_ms")
    for rank, w in intervals.items():
        ms = ["NA" if x is None else str(floor(1000*x)) for x in scores[rank].values()]
        print(rank, int(rank in ESSENTIAL), f"{float(w[1]-w[0]):.4f}", *ms)
    for subset, label in [(ESSENTIAL, "required"), (set(scores)-ESSENTIAL, "other")]:
        print(label, "L > 0.2 / scored")
        for key in scores[9]:
            values = [scores[i][key] for i in subset if scores[i][key] is not None]
            print(" ", key, sum(x > F(1, 5) for x in values), len(values))
    w = intervals[9]
    if scores[9]["central"] is not None:
        lower = scores[9]["central"]
        print("9 central L (s)", f"{float(lower):.9f}", "over 0.2", lower > F(1, 5))
        if lower > 0:
            need = (w[1]-w[0]+2*lower)/RATE[1]
            print("9 required span for both endpoints (s), rounded down", floor(10**6*need)/10**6)
    chosen = [F(t, scale) for t in ticks if (w[0]-PHOTO)*scale <= t <= (w[1]-PHOTO)*scale]
    assert len(chosen) == 3
    print("9 marked B clicks", len(chosen), "| excluded if A-near / B-near / both")
    for key, offset, rate in [("photo", (PHOTO, PHOTO), (1, 1)),
                              ("train", (RUN, RUN), (1, 1)),
                              ("central", CENTRAL, RATE)]:
        lower = scores[9][key]
        if lower is None:
            print(key, "NA")
            continue
        flags = [incompatible(w, t, lower, offset, rate) for t in chosen]
        print(key, sum(x for x, _ in flags), sum(y for _, y in flags), sum(x and y for x, y in flags))
