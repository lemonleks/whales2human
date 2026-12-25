"""Checks chosen AFTER the score.   python3 -I after.py TABLES WIND [HURDAT2 file]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import gale as g

H = g.H
MOVES = g.shifts()


def roll(a, d):
    return np.roll(a, d * 24, 1)


def loss(n, k, u, m):
    m = m & ~np.isnan(u)
    e = (n * np.nan_to_num(u))[m].sum()
    return 1 - k[m].sum() / e if e > 0 else np.nan


def line(name, f, n, k, extra="", every=1):
    """f(n, k) -> loss. Range: 1.96 times the spread over the moved records."""
    p = f(n, k)
    b = np.array([f(roll(n, d), roll(k, d)) for d in MOVES[::every]])
    s = np.nanstd(b)
    print(f"{name:58s} {p:+.3f} ({p - 1.96 * s:+.3f} to {p + 1.96 * s:+.3f}) {extra}", flush=True)
    return p, b


def main_loss(cal):
    return lambda n, k: loss(n, k, cal.usual(n, k, cal.usual_hours), cal.calm & (cal.since <= g.SPAN))


def before_loss(cal):
    return lambda n, k: loss(n, k, cal.usual(n, k, cal.far_hours), cal.calm & (cal.since > g.SPAN) & (cal.till <= g.SPAN))


def tropical(path, wind_cal):
    """Gales during which a named storm of the hurricane list passed within 300 km."""
    pos = dict(zip(g.SITES, [(41.06, -66.35), (40.23, -67.98), (39.83, -69.98), (39.19, -72.23), (38.37, -73.37),
                             (37.16, -74.47), (35.30, -74.88)]))
    from datetime import datetime
    t0, near, name = datetime(2016, 5, 1), [], ""
    for row in open(path):
        c = [v.strip() for v in row.split(",")]
        if c[0].startswith("AL"):
            name = c[1] + " " + c[0][4:]
        elif c[0][:4] in ("2016", "2017", "2018", "2019"):
            t = (datetime.strptime(c[0] + c[1], "%Y%m%d%H%M") - t0).total_seconds() / 3600
            la, lo = float(c[4][:-1]), -float(c[5][:-1])
            for j, s in enumerate(g.SITES):
                dy, dx = (la - pos[s][0]) * 111.2, (lo - pos[s][1]) * 111.2 * np.cos(np.radians(la))
                if np.hypot(dx, dy) <= 300:
                    near.append((j, t, name))
    hit = {}
    for i, (j, a, z) in enumerate(wind_cal.gales):
        for q, t, s in near:
            if q == j and a - 24 <= t <= z + 24:
                hit[i] = s
    return hit


def drop_time(cal):
    print("\n8. Hours from the last gale hour to the first calm hour")
    v = []
    for j, a, z in cal.gales:
        c = np.flatnonzero(cal.calm[j, z + 1:z + 73])
        v.append(c[0] + 1 if len(c) else 73)
    print("all %d gales: median %.0f, middle 80%% %.0f to %.0f" % (len(v), np.median(v), np.percentile(v, 10), np.percentile(v, 90)))


def run(folder, windfolder, storms=None):
    w, wind = g.Whales(folder), g.winds(windfolder)
    n, k = w.n, w.kinds["sperm"]
    cal = g.Calendar(wind)

    print("1. Other limits (loss in the days after; planned: 15 m/s, 72 h, under 10 m/s, 30 days)")
    for lim in (13, 15, 17.2, 20):
        c = g.Calendar(wind, lim)
        line(f"gale from {lim} m/s ({len(c.gales)} gales)", main_loss(c), n, k, every=2)
    for span in (24, 48, 120):
        g.SPAN = span
        line(f"{span} h after instead of 72", main_loss(g.Calendar(wind)), n, k, every=2)
    g.SPAN = 72
    for reach in (15, 45, 60):
        g.REACH = reach
        line(f"usual value from {reach} days either way", main_loss(cal), n, k, every=2)
    g.REACH = 30
    for h in (-5, 5):
        line(f"click table {h:+d} h against the wind", main_loss(cal), np.roll(n, h, 1), np.roll(k, h, 1), every=2)
    line("hours with a whale in them instead of pieces", main_loss(cal), (n > 0) * 1.0, (k > 0) * 1.0, every=2)

    print("\n2. Hour by hour after the gale, calm hours")
    u = lambda n, k: cal.usual(n, k, cal.usual_hours)
    for a, b in ((1, 12), (13, 24), (25, 48), (49, 72)):
        m = cal.calm & (cal.since >= a) & (cal.since <= b)
        line(f"{a} to {b} h after ({m.sum()} h)", lambda n, k: loss(n, k, u(n, k), m), n, k, every=2)

    print("\n3. By the wind of the hour, all hours, against calm hours of the same month")
    flat = g.Calendar(wind)
    flat.cls = np.full((7, H), 3)
    fu = lambda n, k: flat.usual(n, k, flat.calm)
    for a, b in ((0, 5), (5, 10), (10, 12.5), (12.5, 15), (15, 17.5), (17.5, 40)):
        m = (wind >= a) & (wind < b)
        for name in ("sperm", "loud", "faint", "beaked"):
            line(f"wind {a} to {b} m/s, {name} ({m.sum()} h)", lambda n, k: loss(n, k, fu(n, k), m), n, w.kinds[name], every=4)

    print("\n4. Only gales with whales there beforehand: whales in at least 4 of the hours 12 to 36 h before")
    def chosen(n, k):
        heard, sel = np.cumsum(np.pad((k > 0) * 1, ((0, 0), (1, 0))), 1), np.zeros(len(cal.gales), bool)
        j, a = cal.gales[:, 0], cal.gales[:, 1]
        ok = a >= 36
        sel[ok] = heard[j[ok], a[ok] - 12] - heard[j[ok], a[ok] - 36] >= 4
        m = cal.calm & (cal.since <= g.SPAN) & sel[cal.last]
        return m, sel.sum()
    def share(n, k):
        m, _ = chosen(n, k)
        return k[m].sum() / n[m].sum()
    m, c = chosen(n, k)
    b = np.array([share(roll(n, d), roll(k, d)) for d in MOVES])
    c2 = np.array([chosen(roll(n, d), roll(k, d))[1] for d in MOVES])
    print(f"gales {c} (moved records {c2.mean():.0f}); pieces with whales in the 72 h after {share(n, k):.3f}, moved records {b.mean():.3f}"
          f" (middle 95% {np.percentile(b, 2.5):.3f} to {np.percentile(b, 97.5):.3f}); loss {1 - share(n, k) / b.mean():+.3f} +- {1.96 * b.std() / b.mean():.3f}")
    r = lambda n, k: loss(n, k, u(n, k), chosen(n, k)[0])
    p, b = r(n, k), np.array([r(roll(n, d), roll(k, d)) for d in MOVES])
    q, qb = 1 - p, 1 - b
    print(f"same against the usual share: {q:.2f} times usual, moved records {qb.mean():.2f}, loss {1 - q / qb.mean():+.3f} +- {1.96 * qb.std() / qb.mean():.3f}")

    print("\n5. Storms by reach: how many of the seven recorders had the gale")
    size = np.array([len(set(cal.gales[cal.event == e, 0])) for e in range(cal.event.max() + 1)])[cal.event]
    for a, b in ((1, 2), (3, 5), (6, 7)):
        m = cal.calm & (cal.since <= g.SPAN) & ((size >= a) & (size <= b))[cal.last]
        line(f"{a} to {b} recorders ({((size >= a) & (size <= b)).sum()} gales)", lambda n, k: loss(n, k, u(n, k), m), n, k, every=2)

    print("\n6. The hours before: is the lower number before full gales (17.2 m/s) more than chance?")
    for lim in (13, 15, 16, 17.2, 18, 20):
        c = g.Calendar(wind, lim)
        line(f"72 h before gales from {lim} m/s", before_loss(c), n, k, every=2)
    strong = g.Calendar(wind, g.STRONG)
    x, keep = g.measure(strong, n, k)
    one = []
    for i in range(7):
        s = x[keep & (strong.gales[:, 0] != i)].sum(0)
        one.append(1 - s[g.BEFORE, 0] / s[g.BEFORE, 1])
    print("without each recorder", *[f"{s} {v:+.3f}" for s, v in zip(g.SITES, one)])
    day = strong.gales[:, 1] // 24
    print("each winter alone", *["%+.3f" % (1 - x[keep & (day >= a) & (day < b)].sum(0)[g.BEFORE, 0]
          / x[keep & (day >= a) & (day < b)].sum(0)[g.BEFORE, 1]) for a, b in g.WINTERS])
    allz = []
    both = [(c, g.moved(w, c)) for c in (cal, strong)]
    for c, b in both:
        x, keep = g.measure(c, n, k)
        allz.append(((g.ratios(x[keep].sum(0)) - b.mean(0)) / b.std(0), (b - b.mean(0)) / b.std(0)))
    real = np.abs(np.r_[allz[0][0], allz[1][0]]).max()
    sham = np.abs(np.c_[allz[0][1], allz[1][1]]).max(1)
    print(f"largest of the 14 sperm whale readings: {real:.2f} spreads; moved records with one at least as large: {np.mean(sham >= real):.2f}")

    if storms:
        print("\n7. Named tropical storms within 300 km (illustration)")
        hit = tropical(storms, cal)
        sel = np.zeros(len(cal.gales), bool)
        sel[list(hit)] = True
        m = cal.calm & (cal.since <= g.SPAN) & sel[cal.last]
        print(len(hit), "gales:", ", ".join(sorted(set(hit.values()))))
        line("72 h after", lambda n, k: loss(n, k, u(n, k), m), n, k, every=2)

    drop_time(cal)


if __name__ == "__main__":
    run(*sys.argv[1:4])
