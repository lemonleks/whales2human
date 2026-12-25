"""Reviewer's own program, by another agent of the same model. The planned part and checks 1 to 4 were written from
plan.md before the author's programs were read, checks 5 and 6 afterwards. All checks are later than the score.
Known difference: here any pair within 3 days of a meeting in a log is dropped, also when the two ship-days lie 20 to 40
days apart. The author drops such pairs only up to 3 days apart. "Expected" is not yet divided by the ratio for all ships.
Limits here: the 95% range of 400 draws of whole month-and-ground blocks (20 x 30 degrees, both decided by the first
ship), and, apart from that, of 400 draws of whole first ships. The wider is printed.
    python3 -I recheck.py DATA_FOLDER"""
import csv, datetime, sys
from collections import defaultdict
import numpy as np
from pathlib import Path

D = Path(sys.argv[1])
KM = 111.2
OTHER = {"Finback", "Humpback", "Pilot", "Blackfish", "Grampus", "Killer", "Killers", "Blue", "Gray", "Right",
         "Bowhead", "Dolphin", "Porpoise"}

def rows(p):
    with open(D / p, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)

def day(r):
    try:
        return datetime.date(int(r["Year"]), int(r["Month"]), int(r["Day"])).toordinal()
    except ValueError:
        return None

def load():
    typ = {}                                        # (voyage, day) -> is the latitude written down that day
    for r in rows("MauryLogbookData/maury_download_20180104.txt"):
        d = day(r)
        if d: typ.setdefault((r["VoyageID"], d), r["LatType"] == "L")
    for r in rows("CoMLLogbookData/coml_locations_download_20180104.txt"):
        d = day(r)
        if d: typ.setdefault((r["VoyageID"], d), r["PosType"][:1] == "L")
    pos, sp, ot, un, src = {}, set(), set(), set(), {}
    base = "AmericanOffshoreWhalingLogbookData/aowl/AmericanOffshoreWhalingLogbookData/aowl_20250916.txt"
    for r in rows(base):
        if r["Source"] not in ("Maury", "CoML"): continue
        d = day(r)
        if not d: continue
        k = (r["VoyageID"], d)
        if r["Encounter"] in ("Sight", "Strike"):
            if r["Species"] == "Sperm": sp.add(k)
            elif r["Species"] in OTHER: ot.add(k)
            elif r["Species"] == "Whale": un.add(k)
        if k not in pos:
            try: pos[k] = (float(r["Lat"]), float(r["Lon"]))
            except ValueError: continue
            src[k] = r["Source"]
    keep = [k for k in pos if typ.get(k) and abs(pos[k][0]) <= 50]
    keep.sort(key=lambda k: (k[1], k[0]))
    ships = sorted({k[0] for k in keep}); ix = {s: i for i, s in enumerate(ships)}
    d = np.array([k[1] for k in keep]); s = np.array([ix[k[0]] for k in keep])
    la = np.array([pos[k][0] for k in keep]); lo = np.array([pos[k][1] for k in keep])
    f = lambda S: np.array([k in S for k in keep])
    met = defaultdict(set)
    for r in rows("CoMLLogbookData/coml_spoken_download_20180104.txt"):
        dd = day(r)
        if dd and r["VoyageID"] in ix and r["VIDSpo"] in ix:
            a, b = ix[r["VoyageID"]], ix[r["VIDSpo"]]
            met[(a, b)].add(dd); met[(b, a)].add(dd)
    return dict(d=d, s=s, la=la, lo=lo, sperm=f(sp), other=f(ot), whale=f(un), ships=ships, met=met,
                maury=np.array([src[k] == "Maury" for k in keep]))

def pairs(L, gaps, lim=400):
    """All ordered pairs (i, j): j is `gap` days after i for gap in gaps, less than 150 km E-W, less than lim N-S."""
    d, la, lo, s = L["d"], L["la"], L["lo"], L["s"]
    n, I, J = len(d), [], []
    ud = np.unique(d)
    lohi = {u: (np.searchsorted(d, u), np.searchsorted(d, u, "right")) for u in ud}
    for u in ud:
        a0, a1 = lohi[u]
        A = np.arange(a0, a1)
        B = [np.arange(*lohi[u + g]) for g in gaps if u + g in lohi]
        if not B: continue
        B = np.concatenate(B)
        dy = la[A][:, None] - la[B][None, :]
        p, q = np.nonzero(np.abs(dy) * KM < lim)
        i, j = A[p], B[q]
        m = s[i] != s[j]; i, j = i[m], j[m]
        x = np.abs(lo[i] - lo[j]); x = np.minimum(x, 360 - x)
        m = x * KM * np.cos(np.radians((la[i] + la[j]) / 2)) < 150
        I.append(i[m]); J.append(j[m])
    return np.concatenate(I), np.concatenate(J)

def main():
    L = load()
    d, s, la, lo = L["d"], L["s"], L["la"], L["lo"]
    n = len(d); S = len(L["ships"])
    print("ship-days", n, "voyages", S, "with sperm whales", L["sperm"].sum(), "with other named kinds", L["other"].sum())
    # twin logs: 5 or more days within 2 km both ways
    i, j = pairs(L, [0], 2)
    x = np.abs(lo[i] - lo[j]); x = np.minimum(x, 360 - x) * KM * np.cos(np.radians((la[i] + la[j]) / 2))
    m = x < 2; key, c = np.unique(s[i[m]] * S + s[j[m]], return_counts=True)
    twin = key[c >= 5]; print("twin pairs of ships", len(twin) // 2)
    metkeys = np.array(sorted({a * S + b for a, b in L["met"]}))
    def clean(i, j):
        k = s[i] * S + s[j]
        ok = ~np.isin(k, twin)
        for t in np.nonzero(np.isin(k, metkeys))[0]:
            days = L["met"][(s[i[t]], s[j[t]])]
            if any(abs(int(d[i[t]]) - q) <= 3 or abs(int(d[j[t]]) - q) <= 3 for q in days): ok[t] = False
        return i[ok], j[ok]
    def get(gs):
        i, j = clean(*pairs(L, gs)); return i, j, np.abs(la[i] - la[j]) * KM
    P = {"day": get([-1, 0, 1]), "month": get([g for g in range(-40, 41) if abs(g) >= 20]),
         "years": get([g for g in range(-750, 751) if abs(g) >= 710])}
    ground = np.floor((la + 90) / 20).astype(int) * 100 + np.floor((lo + 180) / 30).astype(int)
    ym = np.array([datetime.date.fromordinal(int(q)).year * 12 + datetime.date.fromordinal(int(q)).month for q in d])
    block = np.unique(ym * 10000 + ground, return_inverse=True)[1]
    rng = np.random.default_rng(5)
    B = {}
    def parts(num, den, lo_, hi, partner, sel=None):
        """per first ship-day: met, expected"""
        out = []
        for name in (num, den):
            i, j, y = P[name]; m = (y >= lo_) & (y < hi)
            if sel is not None and name == num: m &= sel(i, j)
            out += [np.bincount(i[m], minlength=n).astype(float), np.bincount(i[m], partner[j[m]], minlength=n)]
        a, am, b, bm = out
        ok = (a > 0) & (b > 0)
        return np.where(ok, am, 0), np.where(ok, a * bm / np.maximum(b, 1), 0), ok, a
    def lift(q, first, w=None):
        am, e, ok, a = q
        w = 1 if w is None else w
        return (np.sum(w * am * first) / np.sum(w * e * first)) / (np.sum(w * am) / np.sum(w * e))
    def draws(unit, R=400):
        k = unit.max() + 1
        for _ in range(R):
            yield np.bincount(rng.integers(0, k, k), minlength=k)[unit]
    W = [list(draws(block, 400)), list(draws(s, 400))]
    def show(name, q, first):
        v = lift(q, first); best = (v, v)
        dr = []
        for ws in W:
            z = np.array([lift(q, first, w) for w in ws]); dr.append(z)
            r = tuple(np.quantile(z, [.025, .975]))
            if r[1] - r[0] > best[1] - best[0]: best = r
        am, e, ok, a = q
        print(f"{name:52s} pairs {int(a[ok].sum()):7d} met {int(np.sum(am*first)):5d} expected {np.sum(e*first):7.1f} lift {v:.3f} ({best[0]:.2f} to {best[1]:.2f})")
        return v, dr
    sp, ot, un = L["sperm"].astype(float), L["other"].astype(float), L["whale"].astype(float)
    near, dn = show("near, same day over month", parts("day", "month", 0, 50, sp), sp)
    far, df = show("far, same day over month", parts("day", "month", 100, 200, sp), sp)
    ny, dy_ = show("near, same day over years", parts("day", "years", 0, 50, sp), sp)
    my, dm = show("near, month over years", parts("month", "years", 0, 50, sp), sp)
    fo, do = show("far, second met another kind", parts("day", "month", 100, 200, ot), sp)
    def diff(name, v, f):
        rs = [np.quantile(f(*[z[k] for z in f.args]), [.025, .975]) for k in (0, 1)]
        r = max(rs, key=lambda q: q[1] - q[0]); print(f"{name:52s} {v:+.3f} ({r[0]:+.2f} to {r[1]:+.2f})")
    class F:
        def __init__(self, g, *a): self.g, self.args = g, a
        def __call__(self, *a): return self.g(*a)
    diff("far excess - half near excess", (far-1)-.5*(near-1), F(lambda a, b: (b-1)-.5*(a-1), dn, df))
    diff("far - far other", far-fo, F(lambda a, b: a-b, df, do))
    diff("month excess - half same-day excess (over years)", (my-1)-.5*(ny-1), F(lambda a, b: (b-1)-.5*(a-1), dy_, dm))

    print("\nCHECKS NOT IN THE PLAN")
    # 1 the page's 'place counts for more than the day': 3.2 / 10.5 / 15.0
    am, e, ok, a = parts("day", "month", 0, 50, sp)
    print("near: seen when first did %.3f, expected there %.3f | first did not %.3f, expected there %.3f" % (
        np.sum(am*sp)/np.sum(a*ok*sp), np.sum(e*sp)/np.sum(a*ok*sp), np.sum(am*(1-sp))/np.sum(a*ok*(1-sp)), np.sum(e*(1-sp))/np.sum(a*ok*(1-sp))))
    # 2 same class of partner: only partners whose own ship also supplies days in the comparison window
    i2, j2, y2 = P["month"]
    for nm, a0, b0 in (("near", 0, 50), ("far", 100, 200)):
        m = (y2 >= a0) & (y2 < b0); ks = np.unique(i2[m].astype(np.int64) * S + s[j2[m]])
        i, j, y = P["day"]; own = np.isin(i.astype(np.int64) * S + s[j], ks); c = (y >= a0) & (y < b0)
        print(f"{nm}: same-day partners whose own ship is also in the comparison window: {own[c].mean():.2f}")
        for lab, keepown in (("same ship in the window", True), ("other ships only in the window", False)):
            p = parts("day", "month", a0, b0, sp, lambda ii, jj, o=own, k=keepown: o if k else ~o)
            show(f"  {nm}, {lab}", p, sp)
    # 3 by exact day gap, near and far, over the month
    for g in ([0], [-1, 1], [-3, -2, 2, 3], [-7, -6, -5, -4, 4, 5, 6, 7], [q for q in range(-14, 15) if abs(q) >= 8]):
        P["g"] = get(g)
        show(f"0-200 km, {min(map(abs, g))}-{max(map(abs, g))} days", parts("g", "month", 0, 200, sp), sp)
        show(f"   the same over two years off", parts("g", "years", 0, 200, sp), sp)
    show("0-200 km, 20-40 days over two years off", parts("month", "years", 0, 200, sp), sp)
    # 4 near and far on day-level counts: how many separate dates and sea areas
    for nm, a0, b0 in (("near", 0, 50), ("far", 100, 200)):
        i, j, y = P["day"]; am, e, ok, a = parts("day", "month", a0, b0, sp)
        m = (y >= a0) & (y < b0) & ok[i] & L["sperm"][i] & L["sperm"][j]
        # joint meetings within 5 days of each other in the same month-and-ground block count once
        un_ = {(min(i_, j_), max(i_, j_)) for i_, j_ in zip(i[m].tolist(), j[m].tolist())}
        ev = {(int(block[p]), int(d[p]) // 5) for p, q in un_}
        print(f"{nm}: met counted {int(m.sum())}, different joint meetings {len(un_)}, 5-day stretches in one ground and month {len(ev)}, blocks {len({b for b, _ in ev})}")
    # 5 does "short" stand without ships that sailed together? Pairs of ships within km north-south on 3 days of any 11
    i0, j0, y0 = P["day"]; same = d[i0] == d[j0]
    code = lambda a, b: np.minimum(s[a], s[b]) * S + np.maximum(s[a], s[b])
    for km in (25, 100):
        m = same & (y0 < km) & (i0 < j0); t = defaultdict(list)
        for c, q in zip(code(i0[m], j0[m]).tolist(), d[i0[m]].tolist()): t[c].append(q)
        bad = np.array([c for c, v in t.items() if len(v) > 2 and min(b - a for a, b in zip(sorted(v), sorted(v)[2:])) <= 10])
        for k in ("day", "month", "years"):
            a, b, y = P[k]; ok = ~np.isin(code(a, b), bad); P[f"{k}{km}"] = (a[ok], b[ok], y[ok])
        print(f"without pairs of ships within {km} km on 3 days of any 11: {len(bad)} of {len(t)} pairs of ships left out")
        show("  near, same day over month", parts(f"day{km}", f"month{km}", 0, 50, sp), sp)
        v1, z1 = show("  near, same day over years", parts(f"day{km}", f"years{km}", 0, 50, sp), sp)
        v2, z2 = show("  near, month over years", parts(f"month{km}", f"years{km}", 0, 50, sp), sp)
        diff("  month excess - half same-day excess", (v2-1)-.5*(v1-1), F(lambda a, b: (b-1)-.5*(a-1), z1, z2))
    # 6 which archives the pairs come from, against the archives in which the position errors were measured
    M = L["maury"]; i, j, y = P["day"]; m = (y < 50) & L["sperm"][i] & L["sperm"][j]
    for nm, mm in (("all near pairs", y < 50), ("near joint meetings", m)):
        print(f"{nm}: both logs Maury {np.mean(M[i[mm]] & M[j[mm]]):.2f}, one {np.mean(M[i[mm]] ^ M[j[mm]]):.2f}, none {np.mean(~M[i[mm]] & ~M[j[mm]]):.2f}")
    at = {(int(a), int(b)): k for k, (a, b) in enumerate(zip(s, d))}; seen = {}
    for (a, b), days in L["met"].items():
        for q in days:
            if a != b and (a, q) in at and (b, q) in at: seen[(min(a, b), max(a, b), q)] = (at[(a, q)], at[(b, q)])
    u = np.array(list(seen.values())); k = M[u[:, 0]].astype(int) + M[u[:, 1]]
    for c, nm in enumerate(("none", "one", "both")):
        z = np.abs(la[u[k == c, 0]] - la[u[k == c, 1]]) * KM
        print(f"ships that spoke, {nm} of the two logs from Maury: {len(z)}" + (f", north-south median {np.median(z):.0f} km, nine tenths within {np.quantile(z, .9):.0f} km" if len(z) else ""))

main()
