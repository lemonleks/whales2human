"""What plan.md tells beside the count, without a verdict: months, years, hours of the day, two instruments at once, and the clearest recordings

python3 also.py OUT      OUT/also.txt, OUT/months.csv, OUT/marks.csv (every marked recording, the clearest first), OUT/clearest.csv
"""

import sys

import numpy as np
import pandas as pd

import read
from season import HERE, SCORE, SEA


def every():
    """All hours in the sea, the pilot too"""
    q = read.check(HERE / "hours")
    q = q[q.low >= SEA].assign(mark=lambda t: (t.score >= SCORE).astype(int))
    return q.assign(day=q.hour.dt.floor("D")).sort_values(["deployment", "begin"], ignore_index=True)


def visits(q, apart=24):
    """Runs of marked hours with no pause of a day or more, for each instrument"""
    m = q[q.mark == 1]
    new = (m.deployment != m.deployment.shift()) | (m.hour.diff() > pd.Timedelta(hours=apart))
    return m.groupby(new.cumsum()).agg(deployment=("deployment", "first"), first=("hour", "min"), last=("hour", "max"), marks=("mark", "sum"))


def two(q):
    """Autumn 2016: 3444 and 3445, 2.4 km apart. Of the hours that one marks, how many does the other mark in the same hour, and some hours before and after?"""
    a, b = (q[(q.deployment == d) & (q.day >= "2016-09-24") & (q.day <= "2016-12-30")].set_index("hour").mark for d in ("3444", "3445"))
    out = [f"two instruments, 24 September to 30 December 2016: {len(a)} and {len(b)} hours, marked {a.sum()} and {b.sum()}"]
    for x, y, say in ((a, b, "3444 marked, then 3445"), (b, a, "3445 marked, then 3444")):
        at = x.index[x == 1]
        row = []
        for h in (-72, -24, -6, -3, -1, 0, 1, 3, 6, 24, 72):
            z = y.reindex(at + pd.Timedelta(hours=h)).dropna()
            row.append(f"{h:+d} h {int(z.sum())} of {len(z)}")
        out.append(f"{say}: " + ", ".join(row))
    return out


def main(out):
    out = read.outside(out)
    q = every()
    lines = [f"{len(q)} hours in the sea, {q.groupby('deployment').day.nunique().sum()} days of {q.deployment.nunique()} instruments, {q.mark.sum()} marked on {q[q.mark == 1].groupby(['deployment', 'day']).ngroups} days"]
    each = q.groupby("day").mark.max()
    lines += [f"different days: {int(each.sum())} of {len(each)} with a mark"]
    v = visits(q)
    long = (v["last"] - v["first"]).dt.total_seconds() / 3600
    if len(v):
        lines += [f"{len(v)} visits (no pause of a day), marks in one: middle {v.marks.median():.0f}, most {v.marks.max()}; hours from first to last: middle {long.median():.0f}, most {long.max():.0f}"]
    month = q.assign(month=q.hour.dt.strftime("%Y-%m")).groupby(["deployment", "month"]).agg(days=("day", "nunique"), hours=("mark", "size"), marked=("mark", "sum"), noise=("noise", "median")).reset_index()
    month["days_marked"] = q[q.mark == 1].assign(month=lambda t: t.hour.dt.strftime("%Y-%m")).groupby(["deployment", "month"]).day.nunique().reindex(pd.MultiIndex.from_frame(month[["deployment", "month"]]), fill_value=0).to_numpy()
    month.to_csv(out / "months.csv", index=False)
    full = month[month.hours >= 480]
    none, most = full[full.marked == 0], full.assign(share=100 * full.marked / full.hours).sort_values("share", ascending=False).head(6)
    lines += [f"months with 480 hours or more: {len(full)}, without a mark {len(none)}, with {none.hours.sum()} hours", "most marks for their hours: " + ", ".join(f"{r.month} ({r.deployment}) {r.share:.1f}%" for r in most.itertuples())]
    one = q.groupby(q.hour.dt.month).agg(hours=("mark", "size"), marked=("mark", "sum"), noise=("noise", "median"))
    lines += ["month of the year: " + ", ".join(f"{i}: {100 * r.marked / r.hours:.1f}% of {int(r.hours)} (noise {r.noise:.0f})" for i, r in one.iterrows())]
    local = (q.hour + pd.Timedelta(hours=8)).dt.hour  # Perth has no summer time in these years but until 29 March 2009
    one = q.groupby(local // 3 * 3).agg(hours=("mark", "size"), marked=("mark", "sum"), noise=("noise", "median"))
    lines += ["hour of the day, UTC and 8 hours: " + ", ".join(f"{i} to {i + 3}: {100 * r.marked / r.hours:.1f}% (noise {r.noise:.0f})" for i, r in one.iterrows())]
    year = q.assign(year=q.hour.dt.year + (q.hour.dt.month == 12), half=np.where(q.hour.dt.month.isin((12, 1, 2, 3, 4, 5)), "December to May", "June to November")).groupby(["year", "half"]).mark.agg(["size", "sum"])
    lines += [f"{y}, {h}: {r['sum']} of {r['size']} hours, {100 * r['sum'] / r['size']:.2f}%" for (y, h), r in year.iterrows()]
    lines += two(q)
    say = ["deployment", "begin", "score", "clicks", "interval", "start", "end", "over", "url"]
    m = q[q.mark == 1].sort_values(["score", "begin"], ascending=[False, True])
    m = m.assign(url=f"https://{read.HOST}/{read.ROOT}" + m.deployment + "/" + m.hour.dt.strftime("%Y%m%d") + "/raw/" + m.file + ".DAT")[say + ["day"]]
    m[say].to_csv(out / "marks.csv", index=False)
    m.drop_duplicates(["deployment", "day"]).head(20)[say].to_csv(out / "clearest.csv", index=False)
    (out / "also.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
