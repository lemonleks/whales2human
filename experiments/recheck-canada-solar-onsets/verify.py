"""Independent roster and prediction check for T-5286 using SciPy trust-region fits."""
from collections import Counter, defaultdict, deque
import csv
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
from io import StringIO
import subprocess

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

SOURCE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d:experiments/day-pace-canada/recordings.csv.gz"
DIGEST = "fa9b1b830b848f366daf917d7dc74b89fd314d15a28ec38677b59ed805399e1a"
COORDS = {
    "376": (14, -53.46022), "504": (14, -53.46050),
    "377": (15, -49.19638), "506": (15, -49.19592),
    "385": (19, -49.38087), "509": (19, -46.52543),
}
G0 = np.deg2rad(-.833)
LAT = np.deg2rad(47)


def displacement(date, east):
    angle = (date - date.replace(month=1, day=1)).days * 2 * np.pi / 365
    harmonic = np.array([1, np.cos(angle), np.sin(angle), np.cos(2*angle),
                         np.sin(2*angle), np.cos(3*angle), np.sin(3*angle)])
    declination = harmonic @ [.006918, -.399912, .070257, -.006758, .000907, -.002697, .001480]
    correction = (harmonic[:5] @ [.000075, .001868, -.032077, -.014615, -.040849]) * 229.18
    angle_at_rise = np.arccos((np.sin(G0) - np.sin(declination)*np.sin(LAT)) /
                             (np.cos(declination)*np.cos(LAT)))
    equinox = np.arccos(np.sin(G0)/np.cos(LAT))
    return 720 - 4*(east + np.rad2deg(equinox)), np.rad2deg(equinox-angle_at_rise)*4 - correction


def opportunities():
    blob = subprocess.check_output(["git", "show", SOURCE])
    assert sha256(blob).hexdigest() == DIGEST
    rows = list(csv.DictReader(StringIO(gzip.decompress(blob).decode("utf-8"))))
    assert len(rows) == 104063
    days = defaultdict(list)
    for row in rows:
        station, deployment = int(row["station"][3:]), row["deployment"]
        if station not in (14, 15, 19):
            continue
        assert station == COORDS[deployment][0]
        start = datetime.fromisoformat(row["recording"].split(".")[2][:-1])
        if row["unreadable"] == "0" and 2015 <= start.year <= 2017 and 5 <= start.month <= 11:
            days[deployment, start.date()].append((start, int(row["whale_minutes"]), int(row["shots"])))
    for (dev, day), samples in sorted(days.items()):
        if len(samples) < 65:
            continue
        station, east = COORDS[dev]
        anchor, shift = displacement(day, east)
        if abs(shift) < 30:
            continue
        week = (day - timedelta(days=day.weekday())).toordinal() // 7
        recent = deque(maxlen=4)
        for t, whale, shots in sorted(samples):
            recent.append((t, whale, shots))
            if len(recent) != 4 or not 6 <= t.hour < 14:
                continue
            if (recent[-1][0]-recent[0][0]).total_seconds() != 3600:
                continue
            if any((b[0]-a[0]).total_seconds() != 1200
                   for a, b in zip(recent, list(recent)[1:])):
                continue
            if any(w != 0 or s >= 8 for _, w, s in list(recent)[:-1]):
                continue
            utc = ((t-datetime.combine(day, datetime.min.time())).total_seconds()+339)/60
            yield (dev, station, day, t, week, int(np.sign(shift)), utc-anchor, shift,
                   int(whale >= 3), int(shots >= 8))


def predict(x, y, late):
    def objective(b):
        pred = x @ b
        return np.logaddexp(0, (1-2*y)*pred).sum() + np.inner(b,b)/2

    def derivative(b):
        return x.T @ (expit(x @ b) - y) + b

    def hessian(b):
        p = expit(x @ b)
        return x.T @ ((p*(1-p))[:, None]*x) + np.eye(x.shape[1])

    optimum = minimize(objective, np.zeros(x.shape[1]), method="trust-exact",
                       jac=derivative, hess=hessian, options={"gtol": 1e-7})
    if np.max(np.abs(derivative(optimum.x))) > 1e-5:
        raise ValueError("Independent optimizer failed to converge")
    return late @ optimum.x


def main():
    offsets = [displacement(datetime(2016, m, 21).date(), -53.46)[1] for m in (6, 9, 11)]
    assert offsets[0] < -30 and -30 < offsets[1] < 30 and offsets[2] > 30
    cases = list(opportunities())
    week = np.array([a[4] for a in cases])
    labels = np.array([a[-2:] for a in cases], dtype=int)
    print(f"Independent roster: {len(cases)} targets, {len({(a[0], a[2]) for a in cases})} site-days, "
          f"{len(set(week))} weeks")
    for side in (-1, 1):
        members = [a for a in cases if a[5] == side]
        counts = Counter(a[-2:] for a in members)
        print(f"Independent stratum {side:+d}: {len(members)} targets, "
              f"{counts[1, 0] + counts[1, 1]} whale, {counts[0, 1] + counts[1, 1]} shot")
    if any(len({(a[0], a[2]) for a in cases if a[1] == st and a[5] == side}) < 5
           for st in (14, 15, 19) for side in (-1, 1)) or any(
               len({a[4] for a in cases if a[5] == side}) < 8 for side in (-1, 1)):
        print("Independent coverage gate: failed")
        return

    month = np.eye(7)[[a[2].month - 5 for a in cases]]
    deployment = np.eye(6)[[list(COORDS).index(a[0]) for a in cases]]
    center = np.array([-180, -60, 60, 180])
    start = np.array([a[6] for a in cases])
    drift = np.array([a[7] for a in cases])
    predicted = np.full((len(labels), 2, 3), np.nan)
    for clock, direction in enumerate([0, 1, -1]):
        phase = (start-direction*drift)[:, None]
        gaussian = np.exp(-np.square(phase-center)/16200)
        x = np.column_stack((month, deployment, gaussian))
        for fold in range(5):
            held = week % 5 == fold
            training = ((week+1) % 5 != fold) & ~held & ((week-1) % 5 != fold)
            if held.any():
                for event in range(2):
                    y = labels[:, event]
                    z = predict(x[training], y[training], x[held])
                    predicted[held, event, clock] = np.logaddexp(0, (1-2*y[held])*z)

    assert np.isfinite(predicted).all()
    counts_by_day = Counter((a[0], a[2]) for a in cases)
    cell_days = defaultdict(set)
    for dev, station, day, t, week_id, side, *_ in cases:
        cell_days[station, side].add((dev, day))
    weight = np.array([1/(6*len(cell_days[a[1], a[5]])*counts_by_day[a[0], a[2]]) for a in cases])
    assert abs(float(weight.sum())-1) < 1e-10
    losses = np.einsum("i,ijk->jk", weight, predicted)
    for i, label in enumerate(("Whale", "Shots")):
        print(f"Independent {label}: fixed {losses[i, 0]:.6f}, solar {losses[i, 1]:.6f}, "
              f"reversed {losses[i, 2]:.6f}")
    positives = [sum(a[outcome] for a in cases if a[5] == side)
                 for side in (-1, 1) for outcome in (-2, -1)]
    print(f"Independent minimum positive support: {min(positives)} (need 20)")


if __name__ == "__main__":
    main()
