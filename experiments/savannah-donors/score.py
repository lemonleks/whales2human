"""Score plan.md from the saved tables.

    python3 experiments/savannah-donors/score.py [RESULTS]

RESULTS holds pairs.csv.gz and donors.csv. Defaults to results/."""
import csv, datetime, gzip, pathlib, random, sys
from fractions import Fraction as Fr
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
LINE = Fr(4, 5)


def rows(p):
    return list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith("gz") else open(p)))


def week(n):
    return (datetime.date(int(n[:4]), int(n[4:6]), int(n[6:8])) - datetime.date(1970, 1, 1)).days // 7


def half(n):
    return "odd" if week(n) % 2 else "even"


def found(s, o):
    return float(s) >= 3.6 and float(o) <= 5.0


def avg(x):
    x = list(x)
    return sum(x, Fr(0)) / len(x)


def wavg(x):
    x = list(x)
    return sum((v * w for v, w in x), Fr(0)) / sum(w for _, w in x)


def pc(v):
    return f"{100 * float(v):.1f}%"


def pt(v):
    return f"{100 * float(v):+.1f}"


def group(items, key):
    g = {}
    for i in items: g.setdefault(key(i), []).append(i)
    return dict(sorted(g.items()))


def rate(P):
    return Fr(sum(p["y"] for p in P), len(P))


def count(P, k="y"):
    s = sum(p[k] for p in P)
    return f"{s}/{len(P)} ({pc(Fr(s, len(P)))})"


def donor_rates(P, k="y"):
    return {d: Fr(sum(p[k] for p in X), len(X)) for d, X in group(P, lambda p: p["d"]).items()}


def equal(P, k="y"):
    return avg(donor_rates(P, k).values())


def gap(X, side, weight=None, by=None):
    """Odd less even inside one host or one donor. weight: per member. by: average inside groups first."""
    out = []
    for h in ("odd", "even"):
        S = [p for p in X if half(p[side]) == h]
        if not S: return None
        if by: out.append(avg(rate(G) for G in group(S, lambda p: p[side][:8]).values()))
        elif weight: out.append(wavg((Fr(p["y"]), weight[p[side]]) for p in S))
        else: out.append(rate(S))
    return out[0] - out[1]


def donor_contrast(P, **kw):
    G = [gap(X, "d", **kw) for X in group(P, lambda p: p["h"]).values()]
    return avg(g for g in G if g is not None)


def host_contrast(P, uses=None, **kw):
    G = [(gap(X, "h", **kw), uses[d] if uses else 1) for d, X in group(P, lambda p: p["d"]).items()]
    return wavg((g, w) for g, w in G if g is not None)


def source(D, H):
    if D == H or max(D, H) <= 0: return "unsettled"
    return "donors" if D > H else "hosts"


def explained(P, k):
    m = sum(p["y"] for p in P) / len(P)
    total = sum((p["y"] - m) ** 2 for p in P)
    return sum(len(X) * (sum(p["y"] for p in X) / len(X) - m) ** 2 for X in group(P, lambda p: p[k]).values()) / total


def main(folder):
    folder = pathlib.Path(folder)
    A = rows(folder / "pairs.csv.gz"); info = {r["donor"]: r for r in rows(folder / "donors.csv")}
    P = [dict(h=r["recording"], d=r["donor"], o=r["original"] == "1", y=int(found(r["score"], r["off"])),
              e=int(found(r["empty_score"], r["empty_off"])), s=float(r["score"])) for r in A if not r["excluded"]]
    old = []
    for h in ("odd", "even"):
        T = rows(HERE.parent / "savannah-later/results" / h / "planted.csv.gz")
        E = {r["recording"]: found(r["score"], r["off"]) for r in T if r["level"] == ""}
        old += [dict(h=r["recording"], d=r["donor"], y=int(found(r["score"], r["off"])), e=int(E[r["recording"]])) for r in T if r["level"] == "5.8"]
    uses = {d: len(X) for d, X in group(old, lambda p: p["d"]).items()}
    days = sorted({d[:8] for d in uses})

    print("Original verdict of T-4957, unchanged: calibration holds")
    print(f"  5.8 dB {count(old)}, nothing planted {count(old, 'e')}; " + ", ".join(f"{h} {count([p for p in old if half(p['h']) == h])}" for h in ("odd", "even")))
    O = [p for p in P if p["o"]]
    same = {(p["h"], p["d"], p["y"], p["e"]) for p in O} == {(p["h"], p["d"], p["y"], p["e"]) for p in old}
    print(f"  original pairs inside the crossed table: {count(O)}, nothing planted {count(O, 'e')}; every find {'agrees' if same else 'DOES NOT agree'}")

    print(f"\nPairs: {len(A)} of {len({r['recording'] for r in A})} hosts and {len(info)} donors on {len(days)} donor days; kept {len(P)}, "
          f"same day {sum(r['excluded'] == 'same day' for r in A)}, busy direction {sum(r['excluded'] == 'busy' for r in A)}")
    both = sum(gap(X, "d") is not None for X in group(P, lambda p: p["h"]).values())
    full = sum(gap(X, "h") is not None for X in group(P, lambda p: p["d"]).values())
    print(f"Hosts with donors of both halves: {both}; donors with hosts of both halves: {full}")
    if both < 100 or full < 20:
        return print("ABSTAIN: too few pairs")

    print("\nFinds at 5.8 dB (and with nothing planted)")
    cell = {}
    for dh in ("odd", "even"):
        for hh in ("odd", "even"):
            X = [p for p in P if half(p["d"]) == dh and half(p["h"]) == hh]; cell[dh, hh] = equal(X)
            print(f"  {dh} donors in {hh} hosts: {count(X)}, each donor once {pc(cell[dh, hh])}; nothing planted {count(X, 'e')}")

    D, H = donor_contrast(P), host_contrast(P)
    print(f"\nDonor contrast D, odd less even donors in the same host: {pt(D)} points")
    print(f"Host contrast H, odd less even hosts with the same donor: {pt(H)} points")
    print(f"MAIN SOURCE: {source(D, H)}")

    E = equal(P)
    left = {x: [p for p in P if p["d"][:8] != x] for x in days}
    L = {x: equal(left[x]) for x in days}
    print(f"\nEach donor once: {pc(E)}")
    print(f"Each donor day once: {pc(avg(equal(X) for X in group(P, lambda p: p['d'][:8]).values()))}")
    print(f"All pairs pooled: {count(P)}")
    print("Leaving out one donor day: each donor once | pooled | D | H | source")
    for x in days:
        d, h = donor_contrast(left[x]), host_contrast(left[x])
        print(f"  without {x} ({half(x)}): {pc(L[x])} | {pc(rate(left[x]))} | {pt(d)} | {pt(h)} | {source(d, h)}")
    low = [x for x in days if L[x] < LINE]
    print(f"VERDICT: calibration {'fragile' if E < LINE or low else 'holds up'}" + (f" (below 80%: {', '.join((['each donor once'] if E < LINE else []) + ['without ' + x for x in low])})" if E < LINE or low else ""))
    moved = [x for x in days if source(donor_contrast(left[x]), host_contrast(left[x])) != source(D, H)]
    print("Source after leaving out each donor day: " + (f"changes without {', '.join(moved)}" if moved else "unchanged"))

    print("\nWithout a verdict")
    print(f"  D with donors weighted by original uses {pt(donor_contrast(P, weight=uses))}; each donor day once {pt(donor_contrast(P, by=True))}")
    print(f"  H with donors weighted by original uses {pt(host_contrast(P, uses=uses))}; each host day once {pt(host_contrast(P, by=True))}")
    oo, oe, eo, ee = cell["odd", "odd"], cell["odd", "even"], cell["even", "odd"], cell["even", "even"]
    print(f"  gap between same-half cells {pt(oo - ee)} = donors {pt(((oo - eo) + (oe - ee)) / 2)} + hosts {pt(((oo - oe) + (eo - ee)) / 2)}")
    R = donor_rates(P); Q = {h: rate(X) for h, X in group(P, lambda p: p["h"]).items()}
    for name, V, k in (("donor", R, "d"), ("host", Q, "h")):
        v = np.array([float(x) for x in V.values()])
        print(f"  {name} rates: {pc(v.min())} to {pc(v.max())}, sd {100 * v.std():.1f} points, {sum(x < LINE for x in V.values())} of {len(V)} below 80%; share of variance {pc(explained(P, k))}")
    M = [p for p in P if not p["y"]]
    print(f"  misses {len(M)}: score below 3.6 in {sum(p['s'] < 3.6 for p in M)}, off by more than 5 degrees only in {sum(p['s'] >= 3.6 for p in M)}")
    print(f"  nothing planted: {count(P, 'e')}, each donor once {pc(equal(P, 'e'))}; each donor once without those pairs {pc(equal([p for p in P if not p['e']]))}")
    W = group(P, lambda p: week(p["h"])); size = {w: len({p["h"] for p in X}) for w, X in W.items()}
    top = max(W, key=lambda w: (size[w], -w))
    print(f"  without the largest host week ({top}, {size[top]} hosts): each donor once {pc(equal([p for p in P if week(p['h']) != top]))}")
    print(f"  original 126 pairs, each donor once: {pc(equal(old))}; leaving out " + ", ".join(f"{x} {count([p for p in old if p['d'][:8] != x])}" for x in days))
    byhost = group(P, lambda p: p["h"])
    for name, keep in (("same half", lambda p: half(p["d"]) == half(p["h"])), ("both halves", lambda p: True)):
        g = random.Random(4957); S = [[p["y"] for p in X if keep(p)] for X in byhost.values()]
        n = np.array([sum(g.choice(s) for s in S) for _ in range(10000)])
        print(f"  redraws from {name}: 101 or more in {pc((n >= 101).mean())}, middle {np.median(n):.0f}, 95% of draws {np.percentile(n, 2.5):.0f} to {np.percentile(n, 97.5):.0f}")

    # Host weeks drawn again inside each half, donors fixed.
    hs, ds = list(byhost), list(R); hi, di = {h: i for i, h in enumerate(hs)}, {d: i for i, d in enumerate(ds)}
    Y, K = np.zeros((len(hs), len(ds))), np.zeros((len(hs), len(ds)))
    for p in P: Y[hi[p["h"]], di[p["d"]]] = p["y"]; K[hi[p["h"]], di[p["d"]]] = 1
    ho, do = np.array([half(h) == "odd" for h in hs]), np.array([half(d) == "odd" for d in ds])
    per_host = Y[:, do].sum(1) / K[:, do].sum(1) - Y[:, ~do].sum(1) / K[:, ~do].sum(1)
    wk = np.array([week(h) for h in hs]); g = np.random.default_rng(0); out = []; skipped = 0
    sides = [np.unique(wk[ho]), np.unique(wk[~ho])]
    members = {w: np.flatnonzero(wk == w) for w in np.unique(wk)}
    for _ in range(4000):
        i = np.concatenate([members[w] for s in sides for w in s[g.integers(len(s), size=len(s))]])
        y, k, o = Y[i], K[i], ho[i]
        if (k[o].sum(0) == 0).any() or (k[~o].sum(0) == 0).any(): skipped += 1; continue
        out.append((per_host[i].mean(), (y[o].sum(0) / k[o].sum(0) - y[~o].sum(0) / k[~o].sum(0)).mean(), (y.sum(0) / k.sum(0)).mean()))
    lo, up = np.percentile(np.array(out), (2.5, 97.5), axis=0)
    print(f"  host weeks drawn again, donors fixed ({skipped} draws skipped): D {pt(lo[0])} to {pt(up[0])}, H {pt(lo[1])} to {pt(up[1])}, each donor once {pc(lo[2])} to {pc(up[2])}")

    print("\nBy donor: half, original, crossed, in odd hosts, in even hosts, nothing planted, pace s, height, clicks in 50 s")
    G, B = group(P, lambda p: p["d"]), group(old, lambda p: p["d"])
    for d, X in G.items():
        r = info[d]
        print(f"  {d} {half(d)}: {count(B[d])} | {count(X)} | {pc(rate([p for p in X if half(p['h']) == 'odd']))} | {pc(rate([p for p in X if half(p['h']) == 'even']))} | {count(X, 'e')} | {r['pace']} | {r['height']} | {r['clicks_50s']}")
    print("By donor day")
    for x, X in group(P, lambda p: p["d"][:8]).items():
        print(f"  {x} {half(x)}, {len({p['d'] for p in X})} donors: original {count([p for p in old if p['d'][:8] == x])} | crossed {count(X)} | each donor once {pc(equal(X))}")
    print("By host day")
    for x, X in group(P, lambda p: p["h"][:8]).items():
        print(f"  {x} {half(x)} week {week(x)}, {len({p['h'] for p in X})} hosts: original {count([p for p in old if p['h'][:8] == x])} | crossed {count(X)} | nothing planted {count(X, 'e')}")
    print("By host week")
    for w, X in W.items():
        print(f"  {w} {'odd' if w % 2 else 'even'}, {size[w]} hosts: {count(X)}")
    print("Lowest five hosts: " + ", ".join(f"{h} {count(byhost[h])}" for h in sorted(Q, key=lambda h: (Q[h], h))[:5]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "results")
