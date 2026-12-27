"""After the count of far.py, so exploratory: is the fall with distance the hearing, or something in how we count?

    python3 far_after.py"""

import collections

import numpy as np

from far import CLASSES, HERE, drawn, ratio, setup, table, turn, whales

w, km, h, rec, day, stamp = setup()
where = {x[:3]: i for i, x in enumerate(w)}
rows = [dict(r, stamp=r["buzz"].split("_")[1], beam=f"{float(r['buzz'].split('_')[3]):.1f}") for r in table(HERE / "buzzes.csv")]
sure = [r for r in rows if r["both_say_buzz"] == "yes"]
n = np.zeros(len(w))
for r in sure:
    i = where.get((r["recorder"], r["stamp"], r["whale"]))
    if i is not None:
        n[i] += 1
classes = [(a, b, (km >= a) & (km < b)) for a, b in zip(CLASSES, CLASSES[1:])]


def rate(k, of=n):
    take = drawn(day)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = (take[k] * of[k, None]).sum(0) / (take[k] * h[k, None]).sum(0)
    return f"{of[k].sum():.0f} in {h[k].sum():.1f} h, {r[0]:.1f} an hour ({np.nanpercentile(r[1:], 2.5):.1f} to {np.nanpercentile(r[1:], 97.5):.1f})"


print("1. Do buzzes of far whales lose their owner? Buzzes for both readers in the beam at a whale that is alone on its side, by the distance of that whale")
by = collections.defaultdict(collections.Counter)
beam = np.zeros(len(w))
for r in sure:
    i = where.get((r["recorder"], r["stamp"], r["beam"]))
    if i is not None:
        beam[i] += 1
        c = next(q for q, (a, b, _) in enumerate(classes) if a <= km[i] < b)
        by[c]["that whale" if r["whale"] == r["beam"] else "another" if r["whale"] else "nobody"] += 1
for c, (a, b, k) in enumerate(classes):
    print(f"   {a:g} to {b:g} km: {dict(by[c])}")
for text, of in (("by the beam, whoever is the owner", beam),):
    q = ratio(km, h, of, day, rec)
    print(f"   The ratio {text}: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f}), {of.sum():.0f} buzzes")

print("\n2. Are far whales drowned by near ones? Whales 2 km away or farther, by the nearest other whale of the same ten minutes whose distance is known")
near = collections.defaultdict(list)
for x in whales():
    near[x[0] + x[1]].append((x[4], x[2]))
others = np.array([min((q for q, side in near[x[0] + x[1]] if side != x[2]), default=np.nan) for x in w])
for text, k in (("one within 1.5 km", others < 1.5), ("none within 1.5 km", ~(others < 1.5))):
    print(f"   {text}: {rate((km >= 2) & k)}")
both = np.array([len({km[j] < 1.5 for j in np.flatnonzero(stamp == s)}) > 1 for s in stamp])
print(f"   recordings with whales on both sides of 1.5 km: {len(set(stamp[both]))}, near ones {rate(both & (km < 1.5))}, far ones {rate(both & (km >= 1.5))}")

print("\n3. Distance or loudness? Buzzes in an hour, whales with usual clicks of 33 dB or more at some time, and the others")
loud = np.array([x[6] for x in w])
for a, b in ((0, 1.5), (1.5, 2.5), (2.5, 9)):
    k = (km >= a) & (km < b)
    print(f"   {a:g} to {b:g} km: loud {rate(k & loud)}; others {rate(k & ~loud)}")

print("\n4. The farthest ones")
far = sorted(((km[where[r['recorder'], r['stamp'], r['whale']]], r) for r in sure if (r["recorder"], r["stamp"], r["whale"]) in where), key=lambda x: -x[0])[:6]
for d, r in far:
    print(f"   {d:.1f} km: {r['buzz']}, {r['db_over_noise']} dB, lasts {r['lasts_s']} s, firm {r['firm'] or 'no'}")
print("   middle distance of the whales heard to buzz", round(float(np.median([km[where[r['recorder'], r['stamp'], r['whale']]] for r in sure if (r["recorder"], r["stamp"], r["whale"]) in where])), 2), "km, of the hours of following", round(float(np.sort(km)[np.searchsorted(np.cumsum(h[np.argsort(km)]) / h.sum(), .5)]), 2))

print("\n5. Shape: buzzes in an hour = a / km ** p")
x = np.log(km) * 1.0
q = ratio(x / np.log(2) * 2, h, n, day, rec)  # far.ratio takes 2 units: here twice the distance
print(f"   twice the distance: {q[0]:.2f} times as many ({q[1]:.2f} to {q[2]:.2f})")
q = ratio(x / np.log(2) * 2, h, n, day, stamp)
print(f"   the same within the same ten minutes: {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
print("   depth of the whales, middle, m:", ", ".join(f"{a:g} to {b:g} km {np.median([w[i][7] for i in np.flatnonzero(k)]):.0f}" for a, b, k in classes))
assert turn(170, -170) == 20
