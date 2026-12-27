"""Were there again more days with sperm whales near Jordan Basin in the spring of 2025? NOAA's own table, by JASCO's program. The rule is in plan.md

  python3 spring_2025.py effort      which days were listened to. Says nothing about whales
  python3 spring_2025.py before      the same measure for 2022 to 14 April 2025, already seen, and how often the rule would be wrong
  python3 spring_2025.py score       once"""

import csv
import datetime
import io
import sys
import urllib.request

import numpy as np

URL = "https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv"
FIRST, SPRING, OTHER, DAYS = datetime.date(2025, 4, 15), 11, 39, 4  # 11 weeks to 30 June 2025, 39 to 30 March 2026; days that a week must have
FEW = (8, 26)  # weeks that must be left of both
TRIES, LEVEL = 20000, 0.01  # one side. Weeks beside each other are alike, so this is stricter than it looks, see `before`


def table():
    with urllib.request.urlopen(URL, timeout=120) as f:
        rows = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))
        return [(r["deployment_id"], datetime.date.fromisoformat(r["date"]), r["presence"]) for r in rows if r["species"] == "SPWH" and "AEON4" in r["deployment_id"] and r["presence"] in "yn"]


def weeks(days, first, n):
    """Share of days with whales in each week from first on, nan if fewer than DAYS were listened to"""
    out = []
    for k in range(n):
        some = [yes for d, yes in days.items() if 0 <= (d - first).days - 7 * k < 7]
        out.append(np.mean(some) if len(some) >= DAYS else np.nan)
    return np.array(out)


def judge(w, rng, tries=TRIES):
    """Mean of the weeks in spring less that of the others, and the share of orders of the weeks that do as much, on both sides"""
    a, b = w[:SPRING], w[SPRING:]
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    if len(a) < FEW[0] or len(b) < FEW[1]:
        return "CANNOT BE JUDGED", np.nan, np.nan, np.nan
    every, gain = np.concatenate([a, b]), a.mean() - b.mean()
    pick = rng.random((tries, len(every))).argsort(1)[:, : len(a)]
    s = every[pick].sum(1)
    chance = s / len(a) - (every.sum() - s) / len(b)
    high, low = ((1 + (side >= -1e-12).sum()) / (tries + 1) for side in (chance - gain, gain - chance))
    return "SPRING AGAIN" if high <= LEVEL else "FEWER IN SPRING" if low <= LEVEL else "UNDECIDED", gain, high, low


def made(rng, spring, other, alike):
    """A year of weeks. Neighbouring weeks are alike: a hidden state wanders, and with it the chance of a day with whales"""
    n = SPRING + OTHER
    x = np.zeros(n)
    x[0] = rng.normal()
    for k in range(1, n):
        x[k] = alike * x[k - 1] + np.sqrt(1 - alike**2) * rng.normal()
    base = np.log(np.r_[np.full(SPRING, spring / (1 - spring)), np.full(OTHER, other / (1 - other))])
    return rng.binomial(7, 1 / (1 + np.exp(-(base + 1.2 * x)))) / 7


if __name__ == "__main__":
    step, rng, rows = (sys.argv[1:] or [""])[0], np.random.default_rng(2025), table()
    new = {d: p == "y" for i, d, p in rows if d >= FIRST}
    if step == "effort":
        w = weeks(dict.fromkeys(new, 0.0), FIRST, SPRING + OTHER)
        print(f"{len(new)} days listened to from {min(new)} to {max(new)}, recorders {sorted({i for i, d, _ in rows if d >= FIRST})}")
        print(f"weeks with {DAYS} days or more: {(~np.isnan(w[:SPRING])).sum()} of {SPRING} from 15 April to 30 June 2025, {(~np.isnan(w[SPRING:])).sum()} of {OTHER} from July 2025 to March 2026")
    elif step == "before":
        old = {d: p == "y" for i, d, p in rows if d < FIRST}
        for year in (2022, 2023, 2024):
            w = weeks(old, datetime.date(year, 4, 15), SPRING + OTHER)
            said, gain, high, low = judge(w, rng)
            print(f"{year}: spring {np.nanmean(w[:SPRING]):.1%}, other weeks {np.nanmean(w[SPRING:]):.1%} ({(~np.isnan(w[SPRING:])).sum()} weeks), p {high:.3f} and {low:.3f}: {said}")
        w = np.concatenate([weeks(old, datetime.date(y, 7, 1), 39) for y in (2022, 2023, 2024)])
        ok = ~np.isnan(w[1:]) & ~np.isnan(w[:-1])
        print(f"outside spring neighbouring weeks are alike by {np.corrcoef(w[1:][ok], w[:-1][ok])[0, 1]:+.2f}")
        for alike in (0.0, 0.3, 0.5, 0.7):
            for name, a, b in (("no season, 8% of days", 0.08, 0.08), ("no season, 15%", 0.15, 0.15), ("like 2024, 34% and 9%", 0.34, 0.09), ("20% and 8%", 0.20, 0.08)):
                got = [judge(made(rng, a, b, alike), rng, 2000)[0] for _ in range(1000)]
                print(f"  weeks alike by {alike}, {name}: spring again {np.mean([g == 'SPRING AGAIN' for g in got]):.1%}, fewer {np.mean([g == 'FEWER IN SPRING' for g in got]):.1%}")
    elif step == "score":
        w = weeks(new, FIRST, SPRING + OTHER)
        said, gain, high, low = judge(w, rng)
        days = lambda a, b: [v for d, v in new.items() if a <= d <= b]
        s, o = days(FIRST, datetime.date(2025, 6, 30)), days(datetime.date(2025, 7, 1), datetime.date(2026, 3, 30))
        print(f"15 April to 30 June 2025: sperm whales on {sum(s)} of {len(s)} days. 1 July 2025 to 30 March 2026: on {sum(o)} of {len(o)}")
        print(f"mean of the weeks {np.nanmean(w[:SPRING]):.1%} and {np.nanmean(w[SPRING:]):.1%}, p {high:.4f} (more) and {low:.4f} (fewer): {said}")
        rest = w.copy()
        rest[np.nanargmax(np.where(np.arange(len(w)) < SPRING, w, np.nan))] = np.nan
        print("without the strongest week of spring:", judge(rest, rng)[0])
        turned = [np.nanmean(np.roll(w, -k)[:SPRING]) for k in range(len(w))]
        print(f"of the {len(w)} stretches of 11 weeks in a row, {sum(t > turned[0] + 1e-12 for t in turned)} have more")
        for y, m in sorted({(d.year, d.month) for d in new}):
            v = [x for d, x in new.items() if (d.year, d.month) == (y, m)]
            print(f"  {y}-{m:02d}: {sum(v)} of {len(v)} days")
    else:
        sys.exit(__doc__)
