"""Do counts of sperm whale clicks fall while dolphins click over them?

python3 -I masking.py TABLES count              structure only, no sperm whale value during or after a visit
python3 -I masking.py TABLES trials N SEED      made-up visits on dolphin-free days, planted losses
python3 -I masking.py TABLES score              the one score
TABLES is the folder with the CSV files of https://zenodo.org/records/10017459 . Rules: plan.md
"""
import os
import sys

import numpy as np

DOLPHINS = ["ShortBeakedCommonDolphin", "RissoGg1", "RissoGg2", "ShortFinnedPilotWhale"]
SITES = "HZ OC NC BC WC NFC HAT GS BP BS JAX".split()
DAY = 288          # pieces of five minutes in a day
QUIET = 12         # an hour without listed dolphins on both sides of a visit
LONGEST = 36       # visits of up to three hours
WIDE = QUIET + LONGEST + QUIET
LIGHT, HEAVY = 200, 1000   # dolphin clicks in a piece
NEAR, FAR = 2, 7   # pieces 2 to 7 beside a visit are "just before" and "just after"
REACH, WANT, LEAST = 30, 10, 3   # comparison days: within 30 days, the nearest 10, at least 3
DRAWS = 2000


def table(folder, name):
    rows = []
    with open(os.path.join(folder, name + "_5minBin.csv")) as f:
        f.readline()
        for line in f:
            cells = line.rstrip("\r\n").split(",")[1:]
            if len(cells) == len(SITES):
                rows.append([float(c) if c not in ("", "NaN") else np.nan for c in cells])
    return np.array(rows, np.float32)


class Data:
    def __init__(self, folder):
        whale = table(folder, "SpermWhale")
        kinds = [table(folder, n) for n in DOLPHINS]
        heard = ~np.isnan(whale)
        for k in kinds:
            heard &= ~np.isnan(k)
        self.bins = len(whale)
        # one long row: site after site
        self.whale = np.nan_to_num(whale).T.ravel()
        self.kinds = [np.nan_to_num(k).T.ravel() for k in kinds]
        self.dose = sum(self.kinds)
        self.heard = heard.T.ravel()
        self.sum_heard = np.r_[0, np.cumsum(self.heard)]
        self.sum_dolphin = np.r_[0, np.cumsum(self.dose > 0)]
        self.floor = np.array([w[w > 0].min() for w in self.whale.reshape(len(SITES), -1)])
        self.visits()

    def visits(self):
        first, size, site, self.lost = [], [], [], {"all": 0, "cover": 0, "long": 0}
        for j in range(len(SITES)):
            off = j * self.bins
            b = np.flatnonzero(self.dose[off:off + self.bins] > 0)
            new = np.r_[True, np.diff(b) > QUIET]
            a, z = b[new], b[np.r_[new[1:], True]]
            self.lost["all"] += len(a)
            ok = (a >= QUIET) & (z + QUIET < self.bins)
            a, z = a[ok], z[ok]
            n = z - a + 1
            full = self.sum_heard[off + z + QUIET + 1] - self.sum_heard[off + a - QUIET] == n + 2 * QUIET
            self.lost["cover"] += int((~ok).sum() + (~full).sum())
            self.lost["long"] += int((full & (n > LONGEST)).sum())
            keep = full & (n <= LONGEST)
            first += (off + a[keep]).tolist()
            size += n[keep].tolist()
            site += [j] * int(keep.sum())
        self.first, self.size, self.site = map(np.array, (first, size, site))
        self.span = np.arange(WIDE) - QUIET
        self.inside = self.span[None, :] < (self.size + QUIET)[:, None]
        cell = np.minimum(self.first[:, None] + self.span, len(self.dose) - 1)
        self.clicks = np.where(self.inside, self.dose[cell], 0)

    def free(self, first, size, days):
        """whole window recorded, at the same site, no listed dolphin"""
        a = first + DAY * days - QUIET
        b = first + DAY * days + size + QUIET
        ok = (a // self.bins == first // self.bins) & (a >= 0) & (b <= len(self.dose)) & ((b - 1) // self.bins == first // self.bins)
        a, b = np.where(ok, a, 0), np.where(ok, b, 0)
        return ok & (self.sum_heard[b] - self.sum_heard[a] == b - a) & (self.sum_dolphin[b] == self.sum_dolphin[a])

    def window(self, first, rows=None):
        inside = self.inside if rows is None else self.inside[rows]
        cell = np.clip(first[:, None] + self.span, 0, len(self.whale) - 1)
        return np.where(inside, self.whale[cell], 0)

    def usual(self, first):
        """share of the nearest dolphin-free days with sperm whale clicks, for each piece of the window"""
        total = np.zeros((len(first), WIDE), np.float32)
        got = np.zeros(len(first), int)
        for k in range(1, REACH + 1):
            for days in (k, -k):
                rows = np.flatnonzero(got < WANT)
                rows = rows[self.free(first[rows], self.size[rows], days)]
                total[rows] += self.window(first[rows] + DAY * days, rows) > 0
                got[rows] += 1
        return total / np.maximum(got, 1)[:, None], got


def measure(data, seen, usual, first, keep, by=None):
    """sums per week (rows) for every quantity; seen and usual are visits x pieces"""
    clicks, size = data.clicks, data.size
    span, n = data.span[None, :], size[:, None]
    before = (span >= -FAR) & (span <= -NEAR)
    after = (span >= n + NEAR - 1) & (span <= n + FAR - 1)
    hour_b = (span <= -NEAR)
    hour_a = (span >= n + NEAR - 1) & (span < n + QUIET)
    width = FAR - NEAR + 1
    dolphin = clicks > 0
    cols = {}
    for tag, m in (("s", seen.astype(np.float32)), ("u", usual)):
        side = ((m * before).sum(1) + (m * after).sum(1)) / (2 * width)
        for name, which in (("all", dolphin), ("light", dolphin & (clicks < LIGHT)),
                            ("middle", (clicks >= LIGHT) & (clicks < HEAVY)), ("heavy", clicks >= HEAVY)):
            cols[tag + name] = (m * which).sum(1)
            cols[tag + name + "0"] = side * which.sum(1)
        cols[tag + "after"] = (m * hour_a).sum(1)
        cols[tag + "after0"] = (m * hour_b).sum(1)
        rows = np.arange(len(m))
        cols[tag + "first"] = m[rows, QUIET + size]
        cols[tag + "first0"] = (m * after).sum(1) / width
        cols[tag + "last"] = m[:, QUIET - 1]
        cols[tag + "last0"] = (m * before).sum(1) / width
    x, y = clicks[:, :-1], clicks[:, 1:]
    s, t = seen[:, :-1].astype(np.float32), seen[:, 1:].astype(np.float32)
    lo, hi = (x > 0) & (x < LIGHT), x >= HEAVY
    lo2, hi2 = (y > 0) & (y < LIGHT), y >= HEAVY
    up, down = lo & hi2, hi & lo2
    cols["up_heavy"], cols["up_light"], cols["ups"] = (t * up).sum(1), (s * up).sum(1), up.sum(1)
    cols["down_heavy"], cols["down_light"], cols["downs"] = (s * down).sum(1), (t * down).sum(1), down.sum(1)
    group = (first % data.bins) // (7 * DAY) if by is None else by
    k = int(group.max()) + 1
    return {c: np.bincount(group[keep], weights=np.asarray(v, float)[keep], minlength=k) for c, v in cols.items()}


def loss(t, name):
    r = (t["s" + name] / t["s" + name + "0"]) / (t["u" + name] / t["u" + name + "0"])
    return 1 - r


def step(t):
    """loss in a heavy piece against its light neighbour; steps up and steps down count the same"""
    heavy = t["up_heavy"] / t["ups"] + t["down_heavy"] / t["downs"]
    light = t["up_light"] / t["ups"] + t["down_light"] / t["downs"]
    return 1 - heavy / light


NAMES = ["all", "light", "middle", "heavy", "first", "last", "after"]


def values(t):
    out = {n: loss(t, n) for n in NAMES}
    out["step"] = step(t)
    out["back"] = out["all"] / 2 - out["first"]
    return out


def judge(data, seen, usual, got, first, rng):
    keep = got >= LEAST
    week = measure(data, seen, usual, first, keep)
    point = {k: float(v) for k, v in values({c: v.sum() for c, v in week.items()}).items()}
    pick = rng.multinomial(len(week["sall"]), np.ones(len(week["sall"])) / len(week["sall"]), DRAWS)
    with np.errstate(all="ignore"):
        drawn = values({c: pick @ v for c, v in week.items()})
    rng95 = {k: np.nanpercentile(v, [2.5, 97.5]) for k, v in drawn.items()}
    site = measure(data, seen, usual, first, keep, data.site)
    without = [float(values({c: v.sum() - v[j] for c, v in site.items()})["all"]) for j in range(len(SITES))]
    low, high = rng95["all"]
    if high < 0 and point["all"] <= -.10:
        a = "company"
    elif high < .10:
        a = "small"
    elif (low > 0 and point["all"] >= .10 and min(without) >= .05 and rng95["step"][0] > 0 and rng95["back"][0] > 0):
        a = "machine"
    else:
        a = "undecided"
    low, high = rng95["after"]
    b = "away" if low > 0 and point["after"] >= .10 else "stay" if high < .10 else "undecided"
    return a, b, point, rng95, without, site, keep


# ---------------------------------------------------------------- made-up visits

def choose(data, rng, rule):
    """move every visit to a dolphin-free day within 60 days; rule prefers some days"""
    n = len(data.first)
    pick, got = np.zeros((4, n), int), np.zeros(n, int)
    for _ in range(40):
        days = rng.integers(1, 61, n) * rng.choice([-1, 1], n)
        ok = data.free(data.first, data.size, days) & (got < 4)
        pick[got[ok], np.flatnonzero(ok)] = days[ok]
        got[ok] += 1
    best = np.zeros(n)
    choice = pick[0].copy()
    if rule:
        best[:] = -9
        span, size = data.span[None, :], data.size[:, None]
        mid = (span >= 0) & (span < size)
        for k in range(4):
            m = data.window(data.first + DAY * pick[k]) > 0
            b, d, a = (m * (span < 0)).sum(1) / QUIET, (m * mid).sum(1) / data.size, (m * (span >= size) * data.inside).sum(1) / QUIET
            v = {"days": b + d + a, "fade": b - a, "avoid": (a + b) / 2 - d, "meet": d - (a + b) / 2}[rule]
            v = np.where((k < got) & (rng.random(n) < .5), v, -5)   # half of the time the liking plays no part
            better = v > best
            best[better], choice[better] = v[better], pick[k][better]
    return data.first + DAY * choice, got > 0


def thin(data, x, part, rng):
    """a share of the clicks is lost; a piece under the table's own smallest count is dropped"""
    kept = x * (1 - part)
    return np.where(kept >= data.floor[data.site][:, None], kept, 0)


def plant(data, x, what, size, rng):
    n, c = len(x), data.clicks
    span, length = data.span[None, :], data.size[:, None]
    if what == "machine":
        return thin(data, x, size * c / (c + 1000), rng)
    if what == "label":           # the piece gets one name only, the more often the more dolphins there are
        return np.where(rng.random(x.shape) < size * c / (c + x + 1), 0, x)
    if what == "leave":           # from some moment in the visit until an hour after it
        start = rng.random(n)[:, None] * length
        return np.where((rng.random(n) < size)[:, None] & (span >= start), 0, x)
    if what == "slow":            # silent from the first dolphin click until 15 minutes after the last
        return np.where((rng.random(n) < size)[:, None] & (span >= 0) & (span < length + 3), 0, x)
    if what == "prompt":          # silent exactly as long as the dolphins click, whatever their number
        return np.where((rng.random(n) < size)[:, None] & (span >= 0) & (span < length), 0, x)
    if what == "false":           # heavy dolphin pieces are now and then called sperm whale
        return np.where((c >= HEAVY) & (rng.random(x.shape) < size), 100, x)
    return x


WORLDS = [
    ("nothing happens", None, None, 0), ("nothing, both like the same days", "days", None, 0),
    ("nothing, dolphins come as whales fade", "fade", None, 0),
    ("nothing, dolphins come in whales' breaks", "avoid", None, 0),
    ("machine loses clicks, weak", None, "machine", .3), ("machine loses clicks, middle", None, "machine", .6),
    ("machine loses clicks, strong", None, "machine", .9),
    ("machine gives one name, weak", None, "label", .15), ("machine gives one name, middle", None, "label", .3),
    ("machine middle, both meet on purpose", "meet", "machine", .6),
    ("whales leave in 15% of visits", None, "leave", .15), ("whales leave in 30% of visits", None, "leave", .30),
    ("whales silent till 15 min after, 20%", None, "slow", .2),
    ("whales silent exactly during, 20%", None, "prompt", .2),
    ("2% of heavy pieces falsely named whale", None, "false", .02)]


def trials(data, n, seed):
    rng = np.random.default_rng(seed)
    print(f"{n} made-up sets a row, seed {seed}. True = share of whale pieces really removed during visits")
    print(f"{'world':42s} machine small company undec. | away stay undec. |  true  found  in range | step  first  after")
    for name, rule, what, size in WORLDS:
        a, b, rows, hit = [], [], [], 0
        for _ in range(n):
            first, ok = choose(data, rng, rule)
            x = data.window(first)
            y = plant(data, x, what, size, rng)
            usual, got = data.usual(first)
            va, vb, p, r, *_ = judge(data, y > 0, usual, np.where(ok, got, 0), first, rng)
            use = ok & (got >= LEAST)
            d = (data.clicks > 0)[use]
            true = 1 - ((y[use] > 0) & d).sum() / ((x[use] > 0) & d).sum()
            hit += r["all"][0] <= true <= r["all"][1]
            a.append(va), b.append(vb), rows.append([true, p["all"], p["step"], p["first"], p["after"]])
        m = np.mean(rows, 0)
        print(f"{name:42s} {a.count('machine'):7d} {a.count('small'):5d} {a.count('company'):7d} {a.count('undecided'):6d} |"
              f" {b.count('away'):4d} {b.count('stay'):4d} {b.count('undecided'):6d} | {m[0]:+.3f} {m[1]:+.3f} {hit:6d}    |"
              f" {m[2]:+.3f} {m[3]:+.3f} {m[4]:+.3f}", flush=True)


def count(data):
    print("dolphin visits:", data.lost["all"], " not fully recorded:", data.lost["cover"], " over 3 h:", data.lost["long"],
          " left:", len(data.first))
    _, got = data.usual(data.first)
    use = got >= LEAST
    print(f"fewer than {LEAST} comparison days: {(~use).sum()}  scored: {use.sum()} in {len(np.unique(data.first[use] % data.bins // (7 * DAY)))} weeks")
    print("site                ", " ".join(f"{s:>6s}" for s in SITES))
    print("scored visits       ", " ".join(f"{v:6d}" for v in np.bincount(data.site[use], minlength=11)))
    c = data.clicks[use]
    print("dolphin pieces      ", " ".join(f"{int((c[data.site[use] == j] > 0).sum()):6d}" for j in range(11)))
    share = [100 * (w[h] > 0).mean() for w, h in zip(data.whale.reshape(11, -1), data.heard.reshape(11, -1))]
    print("% pieces with whale ", " ".join(f"{v:6.1f}" for v in share), " (all time, whole table)")
    print("smallest whale count", " ".join(f"{v:6.1f}" for v in data.floor))
    print("dolphin pieces: light", int(((c > 0) & (c < LIGHT)).sum()), " middle", int(((c >= LIGHT) & (c < HEAVY)).sum()),
          " heavy", int((c >= HEAVY).sum()))
    x, y = c[:, :-1], c[:, 1:]
    print("steps light to heavy", int(((x > 0) & (x < LIGHT) & (y >= HEAVY)).sum()), " heavy to light",
          int(((x >= HEAVY) & (y > 0) & (y < LIGHT)).sum()))
    b = (data.window(data.first)[use][:, :QUIET] > 0).sum(1)
    print("visits with a sperm whale in the hour before:", int((b > 0).sum()), " in three or more of its 12 pieces:", int((b > 2).sum()))
    print("pieces per visit, quartiles:", np.percentile(data.size[use], [25, 50, 75]))


def score(data):
    usual, got = data.usual(data.first)
    seen = data.window(data.first) > 0
    a, b, p, r, without, site, keep = judge(data, seen, usual, got, data.first, np.random.default_rng(2024))
    print("visits scored", int(keep.sum()))
    words = {"all": "all dolphin pieces", "light": "under 200 dolphin clicks", "middle": "200 to 999", "heavy": "1,000 or more",
             "last": "last quiet piece before", "first": "first quiet piece after", "after": "10 to 60 min after against before",
             "step": "heavy piece against its light neighbour", "back": "half the loss minus first quiet piece"}
    for k, w in words.items():
        print(f"{w:42s} {p[k]:+.3f}  {r[k][0]:+.3f} to {r[k][1]:+.3f}")
    print("answer 1:", a, "   answer 2:", b)
    print("\nleft out   loss without it   its own loss   whale pieces in its visits")
    own = values(site)
    for j, s in enumerate(SITES):
        print(f"{s:8s} {without[j]:+.3f}            {own['all'][j]:+.3f}        {int(site['sall'][j])}")
    print("\nshare of visits' pieces with sperm whale clicks, by distance from the visit (real, usual)")
    span, n = data.span[None, :], data.size[:, None]
    for d in range(QUIET, 0, -1):
        m = (span == -d) & keep[:, None]
        print(f"{-5 * d:4d} min  {seen[m].mean():.4f} {usual[m].mean():.4f}")
    m = (data.clicks > 0) & keep[:, None]
    print(f"  during  {seen[m].mean():.4f} {usual[m].mean():.4f}")
    for d in range(1, QUIET + 1):
        m = (span == n + d - 1) & keep[:, None]
        print(f"{5 * d:+4d} min  {seen[m].mean():.4f} {usual[m].mean():.4f}")


if __name__ == "__main__":
    data = Data(sys.argv[1])
    if sys.argv[2] == "count":
        count(data)
    elif sys.argv[2] == "trials":
        trials(data, int(sys.argv[3]), int(sys.argv[4]))
    elif sys.argv[2] == "score":
        score(data)
