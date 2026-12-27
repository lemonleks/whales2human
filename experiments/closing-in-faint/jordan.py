"""Is as much lost at another place? plan-jordan.md

    python3 jordan.py forecast     from what was lost at Blake Escarpment: which buzzes of Jordan Basin will be found again with 3 dB less. Writes jordan/forecast.csv
    python3 jordan.py count        the answer, once, after the forecast is public and the copies are read. Reads jordan/buzzes.csv, copies.csv and look-rest.csv"""

import collections
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

import again
import fainter_count as F
import night

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "jordan"
RECORDERS = "AEON4-504", "AEON4JOB-929"
DB = 3
NAMES = {"same": "one share for all", "level": "by the level of the buzz", "clicks": "by its number of clicks", "both": "by level and clicks"}


def originals():
    """The buzzes for both readers at Jordan Basin that belong to a whale, each sound once"""
    seen, out = set(), []
    for r in night.table(again.FIRST / "buzzes.csv"):
        if r["recorder"] in RECORDERS and r["both_say_buzz"] == "yes" and r["whale"] and not set(r["same_sound"].split()) & seen:
            seen.add(r["buzz"])
            out.append(r)
    return out


def features(level, clicks, use):
    level, clicks = np.asarray(level, float), np.log2(np.asarray(clicks, float))
    return np.stack([np.ones(len(level)), *([level - 12] if use in ("level", "both") else []), *([clicks - 6] if use in ("clicks", "both") else [])], 1)


def fit(X, y):
    """Logistic regression by Newton's way"""
    w = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ w))
        w += np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + 1e-9 * np.eye(len(w)), X.T @ (y - p))
    return w


def forecast():
    out, _ = F.found_again(F.copies())
    k = out["db"] == DB
    old = {(r["buzz"]): r for r in night.table(again.FIRST / "buzzes.csv")}
    y, level, clicks = out["both"][k].astype(float), out["strong"][k], np.array([float(old[b]["clicks"]) for b in out["buzz"][k]])
    rows = originals()
    new_level, new_clicks = ([float(r[c]) for r in rows] for c in ("db_over_noise", "clicks"))
    table = {}
    print(f"Blake Escarpment, {DB} dB less: {y.sum():.0f} of {len(y)} found again. Middle level {np.median(level):.0f} dB, clicks {np.median(clicks):.0f}. Jordan Basin: {len(rows)} buzzes, {np.median(new_level):.0f} dB, {np.median(new_clicks):.0f} clicks")
    rng = np.random.default_rng(1)
    for use, text in NAMES.items():
        X = features(level, clicks, use)
        w = fit(X, y)
        p = 1 / (1 + np.exp(-features(new_level, new_clicks, use) @ w))
        table[use] = p
        mine = 1 / (1 + np.exp(-X @ w))
        draws = [(rng.random(len(p)) < 1 / (1 + np.exp(-features(new_level, new_clicks, use) @ fit(X[i], y[i])))).sum() for _ in range(2000) for i in [rng.integers(0, len(y), len(y))]]
        print(f"   {text}: {p.sum():.0f} of {len(p)}, 95% of draws {np.percentile(draws, 2.5):.0f} to {np.percentile(draws, 97.5):.0f}. Weights {np.round(w, 3)}. At Blake itself it gets {np.mean(np.log2(np.where(y > 0, mine, 1 - mine))):+.3f} bits a buzz")
    OUT.mkdir(exist_ok=True)
    with open(OUT / "forecast.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow(["buzz", "date", "db_over_noise", "number_of_clicks", *NAMES])
        o.writerows([r["buzz"], r["start_utc"][:10], r["db_over_noise"], r["clicks"], *(f"{table[u][i]:.3f}" for u in NAMES)] for i, r in enumerate(rows))


def count():
    read = lambda name: list(csv.DictReader(open(OUT / name)))
    if not F.readers(read("look-rest.csv")):
        sys.exit("NO COUNT: the readers do not meet the conditions of the plan")
    copy = collections.defaultdict(list)
    for r in read("buzzes.csv"):
        copy[r["recorder"], r["buzz"].split("_")[1]].append(r)
    made = [(r["recorder"], r["recording"].split(".")[1]) for r in read("copies.csv")]
    assert len(set(made)) == len(made) == 170 and set(made) == {(r["recorder"], r["recording"]) for r in night.table(again.FIRST / "tracks.csv") if r["recorder"] in RECORDERS}, "a copy of every recording, once"
    rows, told = originals(), read("forecast.csv")
    assert [r["buzz"] for r in rows] == [r["buzz"] for r in told]
    side = lambda r: r["side_deg"] or r["buzz"].split("_")[3]
    found = {}
    for word in ("both", "rule"):
        found[word] = np.zeros(len(rows))
        for i, r in enumerate(rows):
            rec, stamp = r["buzz"].split("_")[:2]
            assert (rec, stamp) in made, r["buzz"]
            name = f"{night.start(stamp) + dt.timedelta(seconds=DB):%Y%m%dT%H%M%SZ}"
            found[word][i] = any(abs(float(q["second_in_recording"]) - float(r["second_in_recording"])) <= F.NEAR and F.turn(side(q), side(r)) <= F.SIDE and (word == "rule" or q["both_say_buzz"] == "yes") for q in copy[rec, name])
    y = found["both"]
    days, at = np.unique([r["date"] for r in told], return_inverse=True)
    rng = np.random.default_rng(5)
    take = np.stack([np.bincount(rng.integers(0, len(days), len(days)), minlength=len(days)) for _ in range(2000)], 1)[at]
    part = lambda v: np.percentile((take * v[:, None]).sum(0) / take.sum(0), (2.5, 97.5))
    low, high = part(y)
    print(f"Jordan Basin, {DB} dB less: both readers find {y.sum():.0f} of {len(y)} again, {y.mean():.0%} ({low:.0%} to {high:.0%}), the rule {found['rule'].sum():.0f}. {len(days)} dates")
    most = [d for d, _ in collections.Counter(r["date"] for r in told).most_common(3)]
    print("   without the three dates with most: " + ", ".join(f"{d} {y[np.array([r['date'] != d for r in told])].sum():.0f} of {sum(r['date'] != d for r in told)}" for d in most))
    bits = {}
    for use, text in NAMES.items():
        p = np.array([float(r[use]) for r in told])
        bits[use] = np.log2(np.where(y > 0, p, 1 - p))
        print(f"   {text}: foretold {p.sum():.0f}, {bits[use].mean():+.3f} bits a buzz")
    for a, b in (("level", "clicks"), ("both", "same"), ("both", "level"), ("both", "clicks")):
        q = bits[a] - bits[b]
        low, high = part(q)
        print(f"   {NAMES[a]} against {NAMES[b]}: {q.mean():+.3f} bits a buzz ({low:+.3f} to {high:+.3f}): " + (NAMES[a] if low > 0 else NAMES[b] if high < 0 else "open"))
    yes = lambda k: len({min([r["buzz"], *r["same_sound"].split()]) for r in k if r["both_say_buzz"] == "yes"})
    first = [r for r in night.table(again.FIRST / "buzzes.csv") if r["recorder"] in RECORDERS]
    print(f"All buzzes for both readers, whosever they are: {yes(read('buzzes.csv'))} in the copies, {yes(first)} in the originals, {yes(read('buzzes.csv')) / yes(first):.0%}. At Blake Escarpment 55%")


if __name__ == "__main__":
    {"forecast": forecast, "count": count}[sys.argv[1]]()
