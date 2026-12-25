"""Looked at after the score, no vote: which strangers are alike, those of the same hour or any, near days or far?

    python after.py CLICK_DIR GEOMETRY.json --recorder AMAR705

Each pair meets every stranger that fits, one whale replaced at a time, and all are averaged (verdict.expected).
Printed: the strangers' score, its interval by station-day, station-days and pairs that have a stranger.
"""
import argparse
import numpy as np
import score as S, verdict as V


def strangers_score(case, low, high, hour):
    V.DAY_LOW, V.DAY_HIGH, V.HOUR = low, high, hour
    r = case.rows; za, zb = V.clip(r[:, 3], r[:, 4]), V.clip(r[:, 5], r[:, 6]); n = len(case.days)
    top, size = np.zeros(len(r)), np.zeros(len(r))
    for rows, kept in ((r, za), (V.swapped(r), zb)):
        t = V.strangers(case.trains, rows, True)
        a, b = V.expected(t, kept, V.clip(t[:, 3], t[:, 4]), len(r)); top += a; size += b
    x, y = np.bincount(case.day, top, n), np.bincount(case.day, size, n)
    return x.sum() / y.sum(), V.interval(x, y, case.weights), int((y > 0).sum()), int((size > 0).sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("clicks"); p.add_argument("geometry"); p.add_argument("--recorder", required=True)
    a = p.parse_args(); case = S.sample(a.clicks, [a.geometry], [a.recorder])
    for name, low, high in (("3 to 15 days away", 3, 15), ("16 to 60 days away", 16, 60), ("more than 60 days away", 61, 10**6)):
        for label, hour in (("same hour (1.5 h)", 1.5), ("any hour", 12.1)):
            s, ci, days, pairs = strangers_score(case, low, high, hour)
            print(f"{name}, {label}: {s:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}), {pairs} pairs on {days} station-days")
    r = case.rows; term = np.abs(case.cos * V.clip(r[:, 3], r[:, 4]) * V.clip(r[:, 5], r[:, 6])); V.DAY_LOW, V.DAY_HIGH, V.HOUR = 3, 15, 1.5
    use = case.draws.use; by = np.bincount(case.day[use], term[use], len(case.days)); top = np.argsort(-by)[:3]
    print("test for the hour, share of the weight:", ", ".join(f"{case.days[k][-8:]} {by[k] / by.sum():.0%}" for k in top))
    all_days = np.bincount(case.day, term, len(case.days)); print(f"all pairs, two heaviest days: {np.sort(all_days)[-2:].sum() / all_days.sum():.0%}")
    where = np.array([x["day"][-8:] for x in case.trains])[case.table[:, 1].astype(int)]; mine = np.array([d[-8:] for d in case.days])[case.day[case.table[:, 0].astype(int)]]
    for k in top[:2]:
        d = case.days[k][-8:]; names, many = np.unique(where[mine == d], return_counts=True)
        print(f"strangers of {d} come from", ", ".join(f"{a} {b / many.sum():.0%}" for a, b in sorted(zip(names, many), key=lambda x: -x[1])))
