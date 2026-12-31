"""Looked at after the count

python3 after.py > after.txt          how much smaller is the difference between summer and winter if the noise is matched, and days as the older papers count them
python3 after.py ship > ship.txt      the pieces that the rule of the thump set aside, against the lines of the seismic ship Marcus G. Langseth in July and August 2021. Fetches one page
"""

import html
import re
import sys
import urllib.request

import numpy as np
import pandas as pd

# isort: split
import season

KEYS = dict(columns={True: "summer", False: "winter"})
LINES = "https://www.marine-geo.org/tools/events/4478"  # Marine Geoscience Data System, cruise MGL2105 (Queen Charlotte fault), chief scientist Lindsay Worthington
PAPA, SPEED = (50.2, -145.1), 1.49  # degrees, km/s


def main():
    q, _ = season.pieces(season.TEST)
    q = q[q.season != season.SHORT].reset_index(drop=True)
    q["warm"], q["c"] = q.season.isin(season.SUMMERS), np.floor(q.noise).astype(int)
    mark = q.mark.to_numpy()
    print("Pieces and marked pieces, % at each noise, all summers and all winters")
    t = q.assign(dB=q.c // 2 * 2).groupby(["deployment", "dB", "warm"]).mark.agg(["size", "mean"]).unstack().rename(**KEYS)
    t["mean"] = (100 * t["mean"]).round(1)
    print(t.to_string())

    print("\nThe shares weighted anew: what the marks of a season would be with the noise of the other one, from its own share at each dB")
    for d, g in q.groupby("deployment"):
        curve = g.groupby(["warm", "c"]).mark.agg(["size", "mean"])
        for warm, name in ((True, "summer"), (False, "winter")):
            own = curve.loc[warm][lambda x: x["size"] >= 20]["mean"]
            other = g[g.warm != warm].c.clip(own.index.min(), own.index.max())
            print(f"{d}, {name}: {g[g.warm == warm].mark.mean():.1%} with its own noise, {np.interp(other, own.index, own).mean():.1%} with that of the other season, which had {g[g.warm != warm].mark.mean():.1%}")

    w = season.widening()
    held, plain = season.Count(q).run(mark)[0], season.Count(q.assign(noise=50.0)).run(mark)[0]
    print("\n" + season.text("noise not held, summer minus winter", (plain, plain * 0), w))
    print(season.text("noise held", (held, held * 0), w))
    part = 100 * (1 - held[:, 3] / plain[:, 3])
    low, high = np.percentile(part[0] + (part[1:] - part[0]) * w, [5, 95])
    print(f"Matched for noise the difference is {part[0]:.0f}% smaller ({low:.0f} to {high:.0f}%, the same draws of fortnights for both). Over 100% it turns round")

    print("\nDays, as the older papers count them: a day with six files has at least one mark")
    six = q[q.groupby("day").begin.transform("nunique") == 6]
    print("all pieces of the day:", six.groupby(["warm", "day"]).mark.max().groupby("warm").agg(["size", "mean"]).round(3).rename(index=KEYS["columns"]).T.to_string().replace("\n", " | "))
    for low in (44, 48, 52):
        k = q[q.noise.between(low, low + 4, inclusive="left")]
        k = k[k.groupby("day").mark.transform("size") >= 4]
        s = k.groupby(["season", "day"]).mark.agg(lambda x: 1 - np.prod([(len(x) - x.sum() - i) / (len(x) - i) for i in range(4)]))  # a mark in four of these pieces, drawn at random
        s = s.groupby([s.index.get_level_values(0).str[:6]]).agg(["size", "mean"]).round(3)
        print(f"four pieces of {low} to {low + 4} dB from each day that has them:", s.T.to_string().replace("\n", " | "))

    keep, season.THUMP = season.THUMP, np.inf
    r, _ = season.pieces(season.TEST)
    season.THUMP = keep
    out = r[r.thump >= keep]
    print(f"\nThe rule of the thump set aside {len(out)} pieces, {int(out.day.between('2021-07-21', '2021-08-20').sum())} of them from 21 July to 20 August 2021, during a seismic survey. Without this rule:")
    print(season.text("summer minus winter at equal noise", season.Count(r).run(r.mark.to_numpy()), w))

    print("\nThe middle noise of the season, dB:", q.groupby("season").noise.median().to_dict())
    k = q[q.mark == 1]
    print("Middle height of the clicks of a marked piece, dB over the noise and dB of counts as they arrive:", {KEYS["columns"][w]: (g["over"].median(), g["level"].median()) for w, g in k.groupby("warm")})


def ship():
    """Was a line being shot when the sound of a piece was made? The way from the ship to Papa takes 8 to 12 minutes"""
    page = urllib.request.urlopen(urllib.request.Request(LINES, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf8", "replace")
    page = re.sub(r"(\|\s*)+", "|", re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "|", page))))
    ends = re.findall(r"\|(Start|Stop)\|([\d.]+)° W ([\d.]+)° N\|(\d{4}-\d\d-\d\dT[\d:]+)", page)
    lines = pd.DataFrame([(pd.Timestamp(a[3]), pd.Timestamp(b[3]), *map(float, (a[2], a[1], b[2], b[1]))) for a, b in zip(ends[::2], ends[1::2]) if (a[0], b[0]) == ("Start", "Stop")], columns=["begin", "end", "lat1", "lon1", "lat2", "lon2"])

    def far(lat, lon):
        a, b, c = np.radians(lat), np.radians(PAPA[0]), np.radians(-lon - PAPA[1])
        return 6371 * np.arccos(np.sin(a) * np.sin(b) + np.cos(a) * np.cos(b) * np.cos(c))

    lines["km"] = (far(lines.lat1, lines.lon1) + far(lines.lat2, lines.lon2)) / 2
    print(
        f"{len(lines)} lines from {lines.begin.min()} to {lines.end.max()}, {(lines.end - lines.begin).sum()} from begin to end, ends {min(far(lines.lat1, lines.lon1).min(), far(lines.lat2, lines.lon2).min()):.0f} to {max(far(lines.lat1, lines.lon1).max(), far(lines.lat2, lines.lon2).max()):.0f} km from Papa"
    )
    season.THUMP = np.inf
    q, _ = season.pieces(season.TEST)
    out = q[q.thump >= -4]
    hit = [bool(((lines.begin <= t - pd.to_timedelta(lines.km / SPEED, unit="s")) & (t - pd.to_timedelta(lines.km / SPEED, unit="s") <= lines.end)).any()) for t in out["at"] + pd.to_timedelta(200 * out.piece + 100, unit="s")]
    month = out.day.between("2021-07-21", "2021-08-20")
    print(f"{len(out)} pieces set aside by the rule of the thump, {int(month.sum())} of them from 21 July to 20 August 2021. The middle of {sum(np.array(hit) & month)} of these falls into a line, and of {sum(np.array(hit) & ~month)} of the others")
    all_ = q[q.day.between("2021-07-21", "2021-08-20")]
    shot = [bool(((lines.begin <= t - pd.to_timedelta(lines.km / SPEED, unit="s")) & (t - pd.to_timedelta(lines.km / SPEED, unit="s") <= lines.end)).any()) for t in all_["at"] + pd.to_timedelta(200 * all_.piece + 100, unit="s")]
    print(f"of the {len(all_)} pieces of these days that no clock and no end of the scale sets aside {np.mean(shot):.0%} fall into a line")


if __name__ == "__main__":
    ship() if sys.argv[1:] == ["ship"] else main()
