"""T-5195 joint image-ray certificates, evaluated on pinned published fits."""
import csv
import hashlib
import io
import itertools
import math
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from statistics import pvariance

PIN = "d6988d7ea09e5add7ec72f5912852089bfcd2ac4"
INPUTS = {
    "experiments/group-turns/new/encounters.csv": "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58",
    "experiments/group-turns/new/moments.csv": "7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0",
    "experiments/group-turns/new/pieces.csv": "58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa",
    "experiments/gulf-fast-start/deployments.csv": "3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb",
    "experiments/deep-gulf/positions.csv": "41646383b02a6304400e6c32430181f2b50f558819864053a9b78d38373d9a54",
    "tools/known-faults.csv": "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049",
}
C = 1450
SPEED = 2
CONTROL = (*range(-2880, -899, 180), *range(900, 3241, 180))
LABELS = ("witnessed", "endpoint-excluded", "motion-excluded", "unresolved")


@dataclass(frozen=True)
class Fit:
    row: int
    t: int
    lag: Q
    slope: Q

    def at(self, t):
        return self.lag + self.slope * (t - self.t)


@dataclass(frozen=True)
class Pair:
    encounter: int
    low: Fit
    high: Fit
    start: int
    end: int

    @property
    def duration(self):
        return self.end - self.start

    def lags(self, t):
        return self.low.at(t), self.high.at(t)


def read_inputs():
    data = {}
    for path, expected in INPUTS.items():
        raw = subprocess.check_output(["git", "show", f"{PIN}:{path}"])
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Input digest mismatch for {path}")
        data[path.rsplit("/", 1)[-1]] = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    if not any(r["id"] == "gulf-s9-is-s7" and "2 April 2020" in r["do"]
               for r in data["known-faults.csv"]):
        raise ValueError("Missing S9 fault rule")
    return data


def panel(data):
    depths = {r["deployment"]: int(r["depth_m"]) for r in data["deployments.csv"]}
    depths["dep01_s6"] = 685
    instruments = {r["deployment"]: r["instrument"] for r in data["positions.csv"]}
    dates, bottom = {}, {}
    for row in data["encounters.csv"]:
        i, dep, clock = int(row["encounter"]), row["deployment"], Q(row["clock"])
        if i in dates or row["holes"].strip() or not instruments[dep] or depths[dep] <= 10:
            raise ValueError(f"Invalid encounter {i}")
        dates[i] = set(range((clock - 4080) // 86400, (clock + 4320) // 86400 + 1))
        if "s9" in dep and max(dates[i]) >= 18354:  # 2020-04-02 UTC
            raise ValueError(f"Unsafe S9 encounter {i}")
        bottom[i] = depths[dep]
    grid = Counter((int(r["encounter"]), int(r["moment"]), r["whole"])
                   for r in data["moments.csv"])
    if len(dates) != 73 or grid != Counter((i, m, "1") for i in dates for m in (0, *CONTROL)):
        raise ValueError("Invalid parent opportunity grid")
    fits = defaultdict(list)
    for n, row in enumerate(data["pieces.csv"], 1):
        i = int(row["encounter"])
        if i not in bottom:
            raise ValueError(f"Unknown fit encounter {i}")
        fits[i].append(Fit(n, int(row["at"]), Q(row["ms"]), Q(row["way"])))
    return dates, bottom, fits


def components(dates):
    groups = []
    for i in sorted(dates):
        date_set = dates[i].copy()
        group = {i}
        for days, members in groups.copy():
            if date_set & days:
                group.update(members)
                date_set.update(days)
                groups.remove((days, members))
        groups.append((date_set, group))
    return {i: min(group) for _, group in groups for i in group}


def screen(fit, height):
    low, high = fit.at(fit.t - 30), fit.at(fit.t + 30)
    return (fit.slope >= Q(3, 10) and low > 3 and high + 3 < Q(2000 * height, C)
            and high - 3 > low + 3
            and 2 * height * math.log((high - 3) / (low + 3)) > Q(120 * C, C - SPEED))


def controls(fits):
    features = {}
    for i, rows in fits.items():
        for m in (0, *CONTROL):
            pre = [f for f in rows if m - 900 < f.t + 30 <= m]
            features[i, m] = (Q(sum((f.slope >= Q(3, 10)) - (f.slope <= Q(-3, 10))
                                    for f in pre), len(pre) + 3),
                              sum(f.t + 30 > m - 360 for f in pre))
    variance = [pvariance(Q(features[i, m][j]) for i in fits for m in CONTROL) for j in range(2)]
    return {i: sorted(CONTROL, key=lambda m: (
        sum(Q((features[i, m][j] - features[i, 0][j]) ** 2, v)
            for j, v in enumerate(variance) if v), m))[:3] for i in fits}


def select(fits, bottoms):
    windows = {}
    matches = controls(fits)
    for i, rows in fits.items():
        retained = [f for f in rows if screen(f, bottoms[i] - 10)]
        for m in (0, *matches[i]):
            a, b = m + 360, m + 1080
            pairs = []
            for first, second in itertools.combinations((f for f in retained if a < f.t <= b), 2):
                left = max(a, first.t - 30, second.t - 30)
                right = min(b, first.t + 30, second.t + 30)
                if right - left < 30:
                    continue
                low, high = sorted((first, second), key=lambda f: f.at(left))
                if all(high.at(t) - low.at(t) > 28 for t in (left, right)):
                    pairs.append(Pair(i, low, high, left, right))
            windows[i, m] = pairs
    return windows


def validate_parent(windows, groups):
    totals = tuple(sum(len(v) for (_, m), v in windows.items() if bool(m) == control)
                   for control in (False, True))
    active = tuple(sum(bool(v) for (_, m), v in windows.items() if bool(m) == control)
                   for control in (False, True))
    if totals != (260, 213) or active != (25, 37) or len(set(groups.values())) != 59:
        raise ValueError(f"Parent check failed: {totals=} {active=}")
    return totals, active


@dataclass(frozen=True)
class Interval:
    lo: Q
    hi: Q

    def __add__(self, other):
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other):
        return Interval(self.lo - other.hi, self.hi - other.lo)

    def scale(self, value):
        endpoints = self.lo * value, self.hi * value
        return Interval(min(endpoints), max(endpoints))

    def __mul__(self, other):
        endpoints = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Interval(min(endpoints), max(endpoints))

    def __truediv__(self, other):
        if other.lo <= 0 <= other.hi:
            raise ValueError("Singular interval")
        return self * Interval(1 / other.hi, 1 / other.lo)

    def square(self):
        a, b = self.lo ** 2, self.hi ** 2
        return Interval(0 if self.lo <= 0 <= self.hi else min(a, b), max(a, b))

    def clip(self, low, high):
        result = Interval(max(low, self.lo), min(high, self.hi))
        return result if result.lo <= result.hi else None


def root_floor(value, scale):
    n = value * scale ** 2
    return math.isqrt(n.numerator // n.denominator)


def root_interval(value, scale=10**6):
    low, high = root_floor(value.lo, scale), root_floor(value.hi, scale)
    upper = Q(high, scale)
    return Interval(Q(low, scale), upper if upper ** 2 == value.hi else upper + Q(1, scale))


def image_pairs(bottom):
    h = bottom - 10
    return itertools.permutations((-2 * h, 2 * (bottom - h), -2 * bottom, 2 * bottom), 2)


def excess_cells(lag):
    for k in range(8):
        yield Interval((lag - 3 + Q(3*k, 4)) * Q(C, 1000),
                       (lag - 3 + Q(3*(k+1), 4)) * Q(C, 1000))


def lag_possible(first, second, a, b):
    gap = abs(b-a)
    return (first.hi >= 0 and first.lo <= abs(a) and second.hi >= 0 and second.lo <= abs(b)
            and second.lo-first.hi <= gap and second.hi-first.lo >= -gap)


def endpoint(lags, a, b, bottom):
    h = bottom - 10
    boxes = []
    whole = [Interval((lag-3)*Q(C,1000), (lag+3)*Q(C,1000)) for lag in lags]
    if not lag_possible(*whole, a, b):
        return boxes
    for x, y in itertools.product(*(excess_cells(lag) for lag in lags)):
        if not lag_possible(x, y, a, b):
            continue
        det = x.scale(b) - y.scale(a)
        if det.lo <= 0 <= det.hi:
            boxes.append((None, Interval(-h, bottom-h)))
            continue
        ka = (Interval(a*a, a*a) - x.square()).scale(Q(1,2))
        kb = (Interval(b*b, b*b) - y.square()).scale(Q(1,2))
        d = ((ka.scale(b) - kb.scale(a)) / det)
        u = (x*kb - y*ka) / det
        d, u = d.clip(0, d.hi), u.clip(-h, bottom-h)
        if d is not None and u is not None:
            r2 = d.square() - u.square()
            if r2.hi >= 0:
                boxes.append((root_interval(Interval(max(0, r2.lo), r2.hi)), u))
    return boxes


def interval_gap(first, second):
    if first is None or second is None:
        return 0
    return max(0, first.lo - second.hi, second.lo - first.hi)


def motion_excluded(start, end, bound):
    return all(interval_gap(a[0], b[0]) ** 2 + interval_gap(a[1], b[1]) ** 2 > bound
               for a in start for b in end)


def central_position(lags, a, b, bottom):
    x, y = (lag * Q(C, 1000) for lag in lags)
    det = x*b - y*a
    if not det:
        return None
    ka, kb = (a*a-x*x)/2, (b*b-y*y)/2
    d, u = (ka*b-kb*a)/det, (x*kb-y*ka)/det
    r2 = d*d - u*u
    if not (d >= 0 and r2 >= 0 and 10-bottom <= u <= 10):
        return None
    return Q(root_floor(r2, 1000), 1000), Q((u*1000)//1, 1000)


def residual_bound(r, u, image, direct, target):
    squared = r*r + (u-image)**2
    reflected = root_interval(Interval(squared, squared))
    lag = (reflected-direct).scale(Q(1000, C))
    return max(abs(lag.lo-target), abs(lag.hi-target))


def witness(pair, a, b, bottom):
    first = central_position(pair.lags(pair.start), a, b, bottom)
    last = central_position(pair.lags(pair.end), a, b, bottom)
    if first is None or last is None:
        return None
    dr, du = last[0]-first[0], last[1]-first[1]
    if dr*dr + du*du > Q(SPEED*pair.duration*C, C+SPEED)**2:
        return None
    count = 8*pair.duration
    limit = [3 - (Q(4000, C) + abs(f.slope))/16 for f in (pair.low, pair.high)]
    maxima = [0, 0]
    for k in itertools.chain((0, count//2, count), (k for k in range(1,count) if k != count//2)):
        r, u = first[0] + dr*Q(k,count), first[1] + du*Q(k,count)
        targets = pair.lags(pair.start + Q(k, 8))
        dsq = r*r + u*u
        direct = root_interval(Interval(dsq, dsq))
        for j, image in enumerate((a,b)):
            residual = residual_bound(r, u, image, direct, targets[j])
            if residual > limit[j]:
                return None
            maxima[j] = max(maxima[j], residual)
    return first, last, tuple(maxima)


def independent_surface(pair, bottom):
    for fit in (pair.low, pair.high):
        first, last = fit.at(pair.start), fit.at(pair.end)
        shift = min(3, (last-first)/2)
        z0, z1 = (first+shift)*Q(C, 2000), (last-shift)*Q(C, 2000)
        if not (0 <= z0 <= z1 <= bottom-10
                and (z1-z0) <= Q(SPEED * pair.duration * C, C-SPEED)):
            return False
    return True


def classify(pair, bottom):
    bound = Q(SPEED * pair.duration * C, C-SPEED)**2
    assignments, first_witness = [], None
    for a, b in image_pairs(bottom):
        start = endpoint(pair.lags(pair.start), a, b, bottom)
        end = endpoint(pair.lags(pair.end), a, b, bottom)
        if not start or not end:
            assignments.append("E")
        elif motion_excluded(start, end, bound):
            assignments.append("M")
        elif first_witness is None:
            example = witness(pair, a, b, bottom)
            assignments.append("W" if example else "?")
            if example:
                first_witness = a, b, example
        else:
            assignments.append("?")
    if first_witness:
        label = "witnessed"
    elif set(assignments) == {"E"}:
        label = "endpoint-excluded"
    elif set(assignments) <= {"E", "M"}:
        label = "motion-excluded"
    else:
        label = "unresolved"
    return label, independent_surface(pair,bottom), "".join(assignments), first_witness


def run():
    dates, bottoms, fits = panel(read_inputs())
    groups = components(dates)
    windows = select(fits, bottoms)
    totals, active = validate_parent(windows, groups)
    print(f"Parent reproduced: {totals[0]}/{totals[1]} pair appearances; {active[0]}/{active[1]} windows; 59 date components", flush=True)
    results = {}
    tallies = defaultdict(Counter)
    appearances = defaultdict(list)
    for (i, m), pairs in sorted(windows.items()):
        for pair in pairs:
            if pair not in results:
                results[pair] = classify(pair, bottoms[i])
            label, separate, types, witness_info = results[pair]
            arm = "control" if m else "call"
            tallies[arm][label, separate] += 1
            appearances[arm].append((groups[i], label))
            image = ",".join(str(x) for x in witness_info[:2]) if witness_info else "-"
            print(f"pair {arm} group={groups[i]} id={i} moment={m} rows={pair.low.row},{pair.high.row} "
                  f"overlap={pair.start-m},{pair.end-m} {label} separate={int(separate)} {types} images={image}")
    for arm, expected in zip(("call","control"), totals):
        items = appearances[arm]
        for label in LABELS:
            yes, no = (tallies[arm][label, flag] for flag in (True,False))
            omissions = [Q(sum(g != drop and kind == label for g, kind in items),
                           sum(g != drop for g, _ in items)) for drop in set(groups.values())
                         if any(g != drop for g, _ in items)]
            print(f"{arm} {label} {yes+no}/{expected} separate={yes} "
                  f"omit_date_pct={float(min(omissions))*100:.2f}..{float(max(omissions))*100:.2f}")
    summary = Counter(result[0] for result in results.values())
    print(f"Distinct pair/overlap keys: {len(results)}; " +
          ", ".join(f"{label}={summary[label]}" for label in LABELS))
    for group in sorted(set(groups.values())):
        for arm in ("call", "control"):
            labels = Counter(kind for g, kind in appearances[arm] if g == group)
            if labels:
                print(f"date-group {group} {arm}: " + " ".join(f"{label}={labels[label]}" for label in LABELS))
    return windows, groups, bottoms, results


if __name__ == "__main__":
    run()
