"""Checks asked for by the second reader's review, all chosen after the score. Uses the reader and the measure of limit.py unchanged.

  python -I after_review.py CODAS.csv DIR..."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, poisson

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limit as L  # noqa: E402


def cells(tags, act, exposed, other, group="date"):
    """rows for L.ratio from any two sets of seconds"""
    rows = []
    for t in tags:
        risk, ev, kind = t["acts"][act]
        A, B = exposed(t), other(t)
        A, B = A & risk, B & risk & ~A
        m = kind.max() + 1
        count = lambda x: np.bincount(kind[x], minlength=m)
        for e, u, a, b in zip(count(A), count(B), count(A & ev), count(B & ev)):
            if e and u:
                rows.append((t[group], e, u, a, b))
    return rows


def main():
    codas, folders = sys.argv[1], sys.argv[2:]
    tags = L.load(codas, folders)
    name = {}
    for r in csv.DictReader(open(codas, encoding="utf-8")):
        name.setdefault(r["Tag"][2:], set()).add(r["Name"])
    for t in tags:
        t["name"] = "/".join(sorted(name[t["tag"][5:]]))
    heard = [t for t in tags if len(t["calls"])]
    print(f"1. {len(heard)} tags with a coda of another whale, {len({t['name'] for t in heard})} names of wearers in the table")
    many = {}
    for t in heard:
        many.setdefault(t["name"], []).append(t["tag"])
    print("   on more than one tag:", "; ".join(f"{k} {', '.join(v)}" for k, v in sorted(many.items()) if len(v) > 1))

    def past(t, w):
        return L.after(t["calls"], t["n"], w)

    def ahead(t, w):
        return L.after(t["n"] - 1 - t["calls"], t["n"], w)[::-1]

    def free(t, w):
        return ~past(t, w) & ~L.after(t["unlisted"], t["n"], w)

    def spell(t, w):
        return past(t, L.SPELL * w) | ahead(t, L.SPELL * w)
    print("2. Goes down: like moments without the 120 s before a coda")
    for word, near in (("day", False), ("near codas", True)):
        rows = cells(tags, "goes down", lambda t: past(t, 120), lambda t: free(t, 120) & ~ahead(t, 120) & (spell(t, 120) if near else True))
        rest = cells(tags, "goes down", lambda t: past(t, 120), lambda t: free(t, 120) & (spell(t, 120) if near else True))
        print(f"   {word}: {L.show(L.ratio(rows))}; dives in like moments {sum(r[4] for r in rows)}, with those 120 s {sum(r[4] for r in rest)}")
    print("3. Seconds only after a coda, only before one, and both, against like moments that are neither (day)")
    for act in ("turns sharply", "swims harder"):
        w = L.WINDOW[act]
        sets = (("only after", lambda t: past(t, w) & ~ahead(t, w)), ("only before", lambda t: ahead(t, w) & ~past(t, w)), ("both", lambda t: ahead(t, w) & past(t, w)))
        before = sum((ahead(t, w) & t["acts"][act][0]).sum() for t in tags)
        two = sum((ahead(t, w) & past(t, w) & t["acts"][act][0]).sum() for t in tags)
        print(f"   {act}: {two / before:.0%} of the seconds before a coda are also after another")
        for word, f in sets:
            rows = cells(tags, act, f, lambda t: free(t, w) & ~ahead(t, w))
            print(f"     {word:12s} {L.show(L.ratio(rows))}")
    print("4. The unit is the animal and not the date, day / near codas")
    for act in L.ACTS:
        again = [dict(t, date=t["name"]) for t in tags]
        a, b = (L.ratio(L.table(again, act, L.WINDOW[act], spell=s)) for s in (False, True))
        print(f"   {act}: {L.show(a)}; {L.show(b)}. Larger upper end {max(a['high'], b['high']):.2f}")
    print("5. Caller wears a tag. By the plan: the same coda, 4 or more clicks, all gaps within 2 ms. limit.py took any coda of another whale within 3 s")
    strict, loose = [], sum(len(t["known"]) for t in tags)
    for t in tags:
        keep = []
        for end, who, t0 in t["known"]:
            other = next(x for x in tags if x["tag"] == who)
            src = next(c for c in other["codas"] if c[2] and c[0] == t0)
            near = [c for c in t["codas"] if not c[2] and abs(c[0] + src[1] - end) < 3 and c[3] == src[3] >= 4]
            if any(max(abs(g - h) for g, h in zip(c[4], src[4])) < .002 for c in near):
                keep.append(end)
        strict.append(np.array(keep))
    print(f"   {sum(map(len, strict))} of {loose} codas have the same gaps")
    for act in L.ACTS:
        print(f"   {act}: {L.show(L.ratio(L.table(tags, act, L.WINDOW[act], strict)))}")
    print("6. Dives expected for a silent listener, 0.9 in 14 dates. If nobody answers and dives are independent (Poisson):")
    for dates in (14, 28, 35, 45, 90):
        mean = .9 * dates / 14
        k = np.arange(60)
        top = chi2.ppf(.975, 2 * (k + 1)) / 2 / mean
        p = poisson.pmf(k, mean)
        middle = top[np.searchsorted(np.cumsum(p), .5)]
        print(f"   {dates} dates: {mean:.1f} expected, middle upper limit {middle:.1f}, below 5 in {p[top < 5].sum():.0%}, below 2 in {p[top < 2].sum():.0%}")
    print("7. Stays near the surface that hold the seconds at risk after a coda (goes down)")
    stays = []
    for t in tags:
        x = past(t, 120) & t["acts"]["goes down"][0]
        dive = np.cumsum(t["p"] >= 50)          # constant within a stay above 50 m
        stays += list(np.unique(dive[x], return_counts=True)[1])
    stays = np.sort(stays)[::-1]
    print(f"   {stays.sum() / 60:.0f} min in {len(stays)} stays, the five longest hold {stays[:5].sum() / stays.sum():.0%}")
    deep = sum((t["p"][np.minimum(t["calls"].astype(int), t["n"] - 1)] > 400).sum() for t in tags)
    print(f"8. Codas of others while the listener is deeper than 400 m: {deep} of {sum(len(t['calls']) for t in tags)}")


if __name__ == "__main__":
    main()
