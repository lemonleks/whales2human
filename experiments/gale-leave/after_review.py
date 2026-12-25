"""Checks asked for by the review, chosen AFTER the score.   python3 -I after_review.py TABLES WIND
Built on gale.py. The reviewer's own program for the same questions is review_check.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import gale as g

H, MOVES = g.H, g.shifts()
WEEK = 168


def roll(a, d):
    return np.roll(a, d * 24, 1)


def loss(n, k, u, m):
    m = m & ~np.isnan(u)
    return 1 - k[m].sum() / (n * np.nan_to_num(u))[m].sum()


def away(cal, rng, share, hours, whole):
    """Hours without sperm whales: from the start of a gale until `hours` after its end.
    whole: after a share of weather events all hours, else a share of the hours after every gale."""
    hit = rng.random(cal.event.max() + 1) < share
    out = np.zeros((7, H), bool)
    for i, (j, a, z) in enumerate(cal.gales):
        if not whole or hit[cal.event[i]]:
            out[j, a:z + 1 + hours] = True
    return out if whole else out & (rng.random((7, H)) < share)


def run(tables, wind_folder):
    w, cal = g.Whales(tables), g.Calendar(g.winds(wind_folder))
    n, k = w.n, w.kinds["sperm"]
    main = lambda n, k: loss(n, k, cal.usual(n, k, cal.usual_hours), cal.calm & (cal.since <= g.SPAN))

    clean = cal.calm & (cal.since > WEEK)

    def far(n, k):
        """Usual value only from hours more than 7 days after any gale, 45 days either way."""
        g.REACH = 45
        u = cal.usual(n, k, clean)
        g.REACH = 30
        return np.array([loss(n, k, u, cal.calm & (cal.since >= a) & (cal.since <= b)) for a, b in ((1, 72), (73, WEEK))])

    print("1. Usual value only from hours more than 7 days after any gale, within 45 days")
    p, b = far(n, k), np.array([far(roll(n, d), roll(k, d)) for d in MOVES])
    s = b.std(0)
    for i, t in enumerate(("1 to 72 h after", "73 to 168 h after")):
        print(f"{t:20s} {p[i]:+.4f} ({p[i] - 1.96 * s[i]:+.4f} to {p[i] + 1.96 * s[i]:+.4f})  moved records: mean {b[:, i].mean():+.3f}", flush=True)

    print("\n2. Whales away for longer than the three days scored: loss found, share of 100 moved records whose range ends below .20")
    print("   planned usual value | usual value of check 1")
    s0 = np.std([main(roll(n, d), roll(k, d)) for d in MOVES])
    some = np.random.default_rng(11).permutation(MOVES)[:100]
    for days in (3, 7, 14):
        for whole in (False, True):
            rng, r = np.random.default_rng(12), []
            for d in some:
                kk = np.where(away(cal, rng, .2, days * 24, whole), 0, roll(k, d))
                r.append((main(roll(n, d), kk), far(roll(n, d), kk)[0]))
            r = np.array(r)
            print(f"{days:2d} days, {'all whales after a fifth of weather events' if whole else 'a fifth of the hours after every gale':43s}"
                  f" {r[:, 0].mean():+.3f} {np.mean(r[:, 0] + 1.96 * s0 < .2):.2f} | {r[:, 1].mean():+.3f} {np.mean(r[:, 1] + 1.96 * s[0] < .2):.2f}", flush=True)

    print("\n3. Emptied gales: whales in at least 4 of the hours 12 to 36 h before, at least 72 scored pieces after, none with a sperm whale")
    j, a = cal.gales[:, 0], cal.gales[:, 1]

    def count(n, k):
        heard = np.cumsum(np.pad((k > 0) * 1, ((0, 0), (1, 0))), 1)
        there = heard[j, np.maximum(a - 12, 0)] - heard[j, np.maximum(a - 36, 0)] >= 4
        x, keep = g.measure(cal, n, k)
        there &= keep
        return there.sum(), (there & (x[:, g.AFTER, 0] == 0)).sum()

    c, e = count(n, k)
    b = np.array([count(roll(n, d), roll(k, d)) for d in MOVES])
    print(f"{e} of {c} gales; moved records {b[:, 1].mean():.1f} of {b[:, 0].mean():.0f} (middle 95% {np.percentile(b[:, 1], 2.5):.0f} to {np.percentile(b[:, 1], 97.5):.0f})")
    print(f"with some gales emptied on purpose, all {len(MOVES)} moves: mean count, share of records with {e} or fewer")
    for whole in (False, True):
        for share in (.02, .04, .05, .06, .08, .10):
            rng, r = np.random.default_rng(13), []
            for d in MOVES:
                hit = rng.random(cal.event.max() + 1)[cal.event] < share if whole else rng.random(len(a)) < share
                gone = cal.calm & (cal.since <= g.SPAN) & hit[cal.last]
                r.append(count(roll(n, d), np.where(gone, 0, roll(k, d)))[1])
            print(f"{share:4.0%} of {'weather events' if whole else 'gales':15s} {np.mean(r):5.1f}  {np.mean(np.array(r) <= e):.2f}", flush=True)


if __name__ == "__main__":
    run(*sys.argv[1:3])
