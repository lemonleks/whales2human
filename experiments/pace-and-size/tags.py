"""Does the pace tell a male from a female? Asked of whales that wore a recorder, so that one knows who clicks and who it is. plan-tags.md

    python3 tags.py try                                          made-up whales
    python3 tags.py count clall.txt ListOfTagsUsed.txt tags.csv

clall.txt and ListOfTagsUsed.txt: every click of tagged whales with its second and depth, and the tags, from Tiago A. Marques and the tag teams (SOURCES.md, S429C). They have no license, so none
of their rows are here. tags.csv: for each tag the number of windows and how many fall into each class. Needs numpy and pandas"""

import hashlib
import sys

import numpy as np

SHA = {1: "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2", 2: "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"}
# males of 11 m or longer by the pulses of their clicks, a table of the same authors. Shorter ones and males without a length are listed but do not decide
MALES = """sw05_196a sw09_153a sw10_147a sw10_149a sw10_150a sw16_131a sw16_134a sw19_253b sw19_259a pm13_050a pm13_051a pm13_056a pm13_057a pm13_061a pm13_061b sw03_197a sw03_197b""".split()
STEPS, WINDOW, LEAST = np.arange(3, 21) / 10, 300, 15  # s: as in an ICIgram, five minutes, 15 gaps or more
CLASSES = "social group", "midsize", "adult male"  # fullest step up to 0.6 s, between, from 0.8 s on


def classes(t, z=None, window=WINDOW):
    """For each window with enough gaps its class, 0 to 2, and the greatest depth in it"""
    t = np.asarray(t, float)
    gap, at, out = np.diff(t), t[1:] - t[0], []
    for w in range(int(at[-1] // window) + 1 if len(at) else 0):
        k = (at >= w * window) & (at < (w + 1) * window)
        h = np.histogram(gap[k], STEPS)[0]
        if h.sum() >= LEAST:
            step = h.argmax()  # 0: 0.3 to 0.4 s
            out.append((0 if step <= 2 else 1 if step <= 4 else 2, np.nan if z is None else np.nanmax(z[1:][k])))
    return np.array(out).reshape(-1, 2)


def share(tags, days, draw, n=10000):
    """Mean over the whales of the share of their windows in each class, each whale one vote. Days are drawn whole"""
    v, d = np.array(tags), np.array(days)
    names = np.unique(d)
    where = [np.flatnonzero(d == x) for x in names]
    b = [v[np.concatenate([where[i] for i in draw.integers(len(names), size=len(names))])].mean(0) for _ in range(n)]
    return v.mean(0), np.percentile(b, 2.5, axis=0), np.percentile(b, 97.5, axis=0)


def verdict(name, low, high, limit, yes, no):
    print(f"   {name}: {yes if low > limit else no if high < limit else 'cannot tell'}")


def say(rows, draw):
    """rows: tag, who, windows by class"""
    out = {}
    for who in ("males", "females"):
        v = [r for r in rows if r[1] == who]
        m, low, high = share([np.array(r[2]) / sum(r[2]) for r in v], [r[0][:8] for r in v], draw)
        out[who] = m, low, high
        print(f"{len(v)} {who}, {sum(sum(r[2]) for r in v)} windows of five minutes: " + ", ".join(f"{c} {a:.0%} ({b:.0%} to {d:.0%})" for c, a, b, d in zip(CLASSES, m, low, high)))
        both = sum(min(r[2][0], r[2][2]) >= 0.1 * sum(r[2]) for r in v)
        print(f"   {both} of them have a tenth of their windows or more in “social group” and in “adult male”")
        most = np.bincount([int(np.argmax(r[2])) for r in v], minlength=3)
        print("   class of most of their windows: " + ", ".join(f"{c} {n}" for c, n in zip(CLASSES, most)))
    print("VERDICT")
    verdict("1. Does the rule find the males, in more than half of their windows?", out["males"][1][2], out["males"][2][2], 0.5, "yes", "no")
    verdict("2. Does it take them for a social group, in more than a tenth?", out["males"][1][0], out["males"][2][0], 0.1, "yes", "no")
    verdict("3. Does it take females for adult males, in more than a tenth?", out["females"][1][2], out["females"][2][2], 0.1, "yes", "no")


if __name__ == "__main__":
    draw = np.random.default_rng(1)
    if sys.argv[1:] == ["try"]:
        for name, fast in (("the rule holds: males at 1.0 s, females at 0.5", 0.0), ("males at 0.5 s in 40% of their windows, at 0.9 in the others", 0.4), ("males as fast as females", 1.0)):
            print(f"\nMade up, {name}")
            rows = []
            for who, n in (("males", 17), ("females", 38)):
                for i in range(n):
                    p = np.clip(draw.normal(fast, 0.2), 0, 1) if 0 < fast < 1 else fast
                    pace = np.where(draw.random(60) < (p if who == "males" else 1), 0.5, 0.95)
                    t = np.cumsum(np.concatenate([x * np.exp(draw.normal(0, 0.1, int(300 / x))) for x in pace]))
                    rows.append((f"{who[:2]}{i // 2:02d}_000", who, np.bincount(classes(t)[:, 0].astype(int), minlength=3)))
            say(rows, draw)
        sys.exit()
    import pandas as pd

    for i, right in SHA.items():
        assert hashlib.sha256(open(sys.argv[i + 1], "rb").read()).hexdigest() == right, sys.argv[i + 1]
    clicks = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag", "z"], dtype={"t": float, "z": float}, na_values="NA")
    tags = pd.read_csv(sys.argv[3], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"])
    known = tags.set_index("tag")
    rows, deep = [], []
    for tag, v in clicks.groupby("tag"):
        v = v.drop_duplicates("t").sort_values("t")
        c = classes(v.t.to_numpy(), v.z.to_numpy())
        place, sex = (known.place[tag], known.sex[tag]) if tag in known.index else ("Norway, sonar", "M")
        who = "males" if tag in MALES else "females" if sex in ("F", "AF") else "other"
        rows.append((tag, who, np.bincount(c[:, 0].astype(int), minlength=3), place, sex, np.nanmedian(np.diff(v.t)[(np.diff(v.t) > 0.3) & (np.diff(v.t) < 2)])))
        deep += [(tag, who, place, *x) for x in c]
    assert {r[0] for r in rows if r[1] == "males"} == set(MALES)
    rows = [r for r in rows if sum(r[2])]
    say(rows, draw)
    print("\nWithout a vote. Each whale one vote, by place and sex")
    for key in sorted({(r[3], r[4]) for r in rows}):
        v = [r for r in rows if (r[3], r[4]) == key]
        m = np.mean([r[2] / sum(r[2]) for r in v], axis=0)
        print(f"   {key[0]:14s} {key[1]:3s} {len(v):3d} tags, {sum(sum(r[2]) for r in v):5d} windows: " + ", ".join(f"{c} {a:4.0%}" for c, a in zip(CLASSES, m)) + f", middle gap {np.median([r[5] for r in v]):.2f} s")
    d = pd.DataFrame(deep, columns=["tag", "who", "place", "class", "deep"])
    print("The males who decide, by the greatest depth in the window")
    for low, high in ((0, 250), (250, 600), (600, 3000)):
        k = d[(d.who == "males") & (d.deep >= low) & (d.deep < high)]
        if len(k):
            m = np.mean([np.bincount(g["class"].astype(int), minlength=3) / len(g) for _, g in k.groupby("tag")], axis=0)
            print(f"   {low} to {high} m: {len(k)} windows of {k.tag.nunique()} males: " + ", ".join(f"{c} {a:.0%}" for c, a in zip(CLASSES, m)))
    pd.DataFrame([(r[0], r[3], r[4], r[1], *r[2], round(r[5], 3)) for r in rows], columns=["tag", "place", "sex", "votes_as", *(c.replace(" ", "_") for c in CLASSES), "middle_gap"]).to_csv(sys.argv[4], index=False, lineterminator="\n")
