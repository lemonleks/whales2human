"""When one dolphin rubs another, does the other rub back?  See plan.md.

  python3 -I rub.py TOUCHES.xlsx count          structure only, no giver is compared with the next
  python3 -I rub.py TOUCHES.xlsx power [N]      made-up givers on the real times
  python3 -I rub.py TOUCHES.xlsx score          the planned test
TOUCHES.xlsx = DCP_intergroupTactileEvents_mixedSightings_2013-2018.xlsx (doi 10.5061/dryad.612jm644s)
"""
import collections as C
import datetime
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from functools import lru_cache
from itertools import combinations

import numpy as np

SHA = "82d7f786bba316eb69ad0ff093715566305796ed2634abeef9a19ea9e59aa0da"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
CAP, NEAR = 60, 10          # seconds: a step counts up to CAP; "near" steps are up to NEAR
CLIP, DATE, TIME, D1, INI, D2, REC = 0, 1, 2, 3, 4, 9, 10


def read(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("wrong input version")
    z = zipfile.ZipFile(path)
    strings = ["".join(t.text or "" for t in si.iter(NS + "t"))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rows = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        cells = [""] * 21
        for c in r.iter(NS + "c"):
            col = 0
            for ch in re.match("[A-Z]+", c.get("r")).group():
                col = col * 26 + ord(ch) - 64
            v = c.find(NS + "v")
            if v is not None and col <= 21:
                cells[col - 1] = (strings[int(v.text)] if c.get("t") == "s" else v.text).strip()
        rows.append(cells)
    return rows[1:]


def named(x):
    return x.upper().startswith(("SF", "WSR"))


def day(r):
    return (datetime.date(1899, 12, 30) + datetime.timedelta(int(float(r[DATE])))).isoformat()


def seconds(r):
    """To the end of 2016 m:ss was typed as h:mm (part of a day); from 2017 plain seconds."""
    x = float(r[TIME])
    return float(round(x * 1440)) if day(r) < "2017" else x


def runs_of(rows):
    """Unbroken runs: dicts with date, pair, times and giver (0/1) of two or more touches."""
    groups = C.defaultdict(list)
    for r in rows:
        ini, rec = r[INI].upper(), r[REC].upper()
        a, b = r[D1].upper(), r[D2].upper()
        if named(ini) and named(rec) and ini != rec:
            pair = tuple(sorted((ini, rec)))
            groups[day(r), r[CLIP], pair].append((seconds(r), 1, pair.index(ini), r))
        elif named(a) and named(b) and a != b:
            groups[day(r), r[CLIP], tuple(sorted((a, b)))].append((seconds(r), 0, None, r))
    out = []
    for (d, clip, pair), x in sorted(groups.items()):
        x.sort(key=lambda q: (q[0], q[1]))          # an unknown giver at the same second comes first
        cur = []
        for q in x + [(None, 0, None, None)]:
            if cur and (q[1] == 0 or q[0] == cur[-1][0]):
                if len(cur) > 1:
                    out.append(dict(date=d, clip=clip, pair=pair, t=np.array([c[0] for c in cur]),
                                    g=np.array([c[2] for c in cur]), rows=[c[3] for c in cur]))
                cur = []
            if q[1]:
                cur.append(q)
    return out, groups


@lru_cache(None)
def exact(mask, ones):
    """Changes of giver at the marked steps, over all orders of the same givers."""
    n = len(mask) + 1
    dist = np.zeros(sum(mask) + 1)
    for w in combinations(range(n), ones):
        s = [0] * n
        for i in w:
            s[i] = 1
        dist[sum(m and s[i] != s[i + 1] for i, m in enumerate(mask))] += 1
    return dist / dist.sum()


def test(runs, lo=0, hi=CAP):
    """Seen changes, expected changes, counted steps, p(more), p(fewer), excess by run."""
    d, seen, steps, ex = np.ones(1), 0, 0, []
    for r in runs:
        gap = np.diff(r["t"])
        mask = tuple(bool(lo < x <= hi) for x in gap)
        e = exact(mask, int(r["g"].sum()))
        o = int(((r["g"][1:] != r["g"][:-1]) & np.array(mask)).sum())
        seen += o
        steps += sum(mask)
        ex.append(o - float(e @ np.arange(len(e))))
        d = np.convolve(d, e)
    return dict(seen=seen, exp=float(d @ np.arange(len(d))), steps=steps,
                up=float(d[seen:].sum()), dn=float(d[:seen + 1].sum()), ex=ex)


def rule(runs):
    a = test(runs)
    by = C.Counter()
    for r, e in zip(runs, a["ex"]):
        by[r["date"]] += e
    out = "undecided"
    if a["up"] <= .025:
        top = max(by, key=by.get)
        b = test([r for r in runs if r["date"] != top])
        far = test(runs, NEAR)
        if b["up"] > .10:
            out = "undecided: one date"
        elif far["up"] > .10:
            out = "undecided: not shown beyond 10 s"
        else:
            out = "RUBS BACK"
    elif a["dn"] <= .025:
        top = min(by, key=by.get)
        b = test([r for r in runs if r["date"] != top])
        out = "GOES ON" if b["dn"] <= .10 else "undecided: one date"
    return out, a, by


def makeup(runs, rng, answer=0., same=0., spread=1., within=CAP, drift=0., merge=0., double=0.):
    """Made-up givers on the real times. answer: chance that the touched one gives the next touch;
    same: chance that the giver simply goes on; otherwise a draw from the pair's own habit."""
    pool = np.concatenate([np.diff(r["t"]) for r in runs])
    new = []
    for r in runs:
        t = r["t"]
        p = rng.beta(spread, spread)
        if merge:                                   # more touches than were logged
            t = [t[0]]
            while len(t) < 14 and t[-1] < r["t"][-1]:
                t.append(t[-1] + max(1, .6 * rng.choice(pool)))
            t = np.array(t)
        g = [int(rng.random() < p)]
        for i in range(1, len(t)):
            if drift:
                z = np.log(p / (1 - p) + 1e-9) + rng.normal(0, drift)
                p = min(max(1 / (1 + np.exp(-z)), .001), .999)
            u = rng.random()
            if u < answer and t[i] - t[i - 1] <= within:
                g.append(1 - g[-1])
            elif answer <= u < answer + same:
                g.append(g[-1])
            else:
                g.append(int(rng.random() < p))
        g = np.array(g)
        if merge:                                   # touches of one giver soon after another: one entry
            keep = [0]
            for i in range(1, len(t)):
                if g[i] != g[keep[-1]] or t[i] - t[keep[-1]] > merge:
                    keep.append(i)
            t, g = t[keep], g[keep]
        if double:                                  # one touch entered twice, the second time turned round
            for i in range(1, len(t)):
                if t[i] - t[i - 1] <= 3 and rng.random() < double:
                    g[i] = 1 - g[i - 1]
        if len(t) > 1:
            new.append(dict(date=r["date"], pair=r["pair"], t=t, g=g))
    return new


WORLDS = [
    ("no link, givers of every kind", {}),
    ("no link, givers nearly even", dict(spread=4.)),
    ("no link, one is nearly always the giver", dict(spread=.3)),
    ("no link, the habit drifts", dict(spread=2., drift=.7)),
    ("no link, same giver within 5 s logged once", dict(spread=2., merge=5)),
    ("no link, same giver within 10 s logged once", dict(spread=2., merge=10)),
    ("no link, every touch within 3 s is a double entry", dict(double=1.)),
    ("rubs back 30%", dict(answer=.3)),
    ("rubs back 40%", dict(answer=.4)),
    ("rubs back 50%", dict(answer=.5)),
    ("rubs back 50%, givers nearly even", dict(answer=.5, spread=4.)),
    ("rubs back 50%, only within 10 s", dict(answer=.5, within=10)),
    ("rubs back 70%", dict(answer=.7)),
    ("goes on 30%", dict(same=.3)),
    ("goes on 50%", dict(same=.5)),
]


def structure(rows):
    runs, groups = runs_of(rows)
    known = [r for r in rows if named(r[INI]) and named(r[REC]) and r[INI].upper() != r[REC].upper()]
    print(f"touches {len(rows)}, clips {len({(day(r), r[CLIP]) for r in rows})}, dates {len({day(r) for r in rows})}")
    for y in "2014 2015 2016 2017 2018".split():
        print(f"  {y}: touches {sum(day(r)[:4] == y for r in rows)}, "
              f"giver and receiver both named {sum(day(r)[:4] == y for r in known)}")
    print(f"giver and receiver both named {len(known)}, dates {len({day(r) for r in known})}")
    print(f"touches of a named pair with unknown giver {sum(q[1] == 0 for x in groups.values() for q in x)}")
    gaps = np.concatenate([np.diff(r["t"]) for r in runs])
    print(f"unbroken runs {len(runs)}, dates {len({r['date'] for r in runs})}, "
          f"pairs {len({r['pair'] for r in runs})}, steps {len(gaps)}")
    print(f"  steps up to {NEAR} s {sum(gaps <= NEAR)}, up to {CAP} s {sum(gaps <= CAP)}, longer {sum(gaps > CAP)}")
    big = [r for r in runs if len(r["t"]) > 2]
    print(f"  runs of three or more touches {len(big)}, dates {len({r['date'] for r in big})}, "
          f"pairs {len({r['pair'] for r in big})}, steps {sum(len(r['t']) - 1 for r in big)}")
    print("  touches per run", sorted((len(r["t"]) for r in runs), reverse=True))
    return runs


def main():
    rows = read(sys.argv[1])
    mode = sys.argv[2]
    runs = structure(rows)
    if mode == "power":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
        print(f"\n{n} made-up worlds each, seed 9; per cent with each verdict")
        print("world | rubs back | goes on | one date | not shown beyond 10 s | plain undecided | mean seen | mean expected")
        for name, kw in WORLDS:
            rng = np.random.default_rng(9)
            c, s = C.Counter(), []
            for _ in range(n):
                v, a, _by = rule(makeup(runs, rng, **kw))
                c[v] += 1
                s.append((a["seen"] / a["steps"], a["exp"] / a["steps"]))
            m = 100 * np.mean(s, axis=0)
            print(f"{name} | " + " | ".join(f"{100 * c[k] / n:.1f}" for k in (
                "RUBS BACK", "GOES ON", "undecided: one date", "undecided: not shown beyond 10 s", "undecided"))
                + f" | {m[0]:.0f} | {m[1]:.0f}")
    if mode == "score":
        v, a, by = rule(runs)
        show = lambda name, x: print(f"{name} | {x['seen']} of {x['steps']} | {x['exp']:.1f} | "
                                     f"{100 * (x['seen'] - x['exp']) / max(x['steps'], 1):+.1f} | "
                                     f"{x['up']:.4f} | {x['dn']:.4f}")
        print("\nrow | next touch is the other's | expected | points | p more | p fewer")
        show("PLANNED, steps up to 60 s", a)
        show("steps up to 10 s", test(runs, 0, NEAR))
        show("steps 10 to 60 s", test(runs, NEAR, CAP))
        show("steps over 60 s", test(runs, CAP, 1e9))
        for name, key in (("date", "date"), ("pair", "pair"), ("clip", "clip")):
            z = C.Counter()
            for r, e in zip(runs, a["ex"]):
                z[r[key]] += e
            for word, pick in (("most for", max), ("most against", min)):
                k = pick(z, key=z.get)
                show(f"without the {name} {word}", test([r for r in runs if r[key] != k]))
        friendly = [r for r in runs if all(x[16] and not x[17] for x in r["rows"])]
        show(f"only runs with friendly touches alone ({len(friendly)} runs)", test(friendly))
        info = [r for r in runs if 0 < r["g"].sum() < len(r["g"])]
        print(f"runs with both givers {len(info)}, of them three or more touches {sum(len(r['g']) > 2 for r in info)}")
        print("excess by date", {k: round(x, 2) for k, x in sorted(by.items())})
        print("VERDICT:", v)
        print("\nlargest habit still possible: share of made-up worlds with an excess (points) as low / as high as seen")
        size = (a["seen"] - a["exp"]) / a["steps"]
        for kind in ("answer", "same"):
            for q in np.arange(0, .91, .1):
                rng, z = np.random.default_rng(9), []
                for _ in range(1000):
                    x = test(makeup(runs, rng, **{kind: q}))
                    z.append((x["seen"] - x["exp"]) / x["steps"])
                z = np.array(z)
                print(f"  {kind} {q:.1f}: as low {np.mean(z <= size):.3f}, as high {np.mean(z >= size):.3f}")


if __name__ == "__main__":
    main()
