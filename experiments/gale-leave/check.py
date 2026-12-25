"""Second count of the main number with plain loops, without gale.py or NumPy.   python3 -I check.py TABLES WIND"""
import json
import sys

SITES = "HZ OC NC BC WC NFC HAT".split()
DOLPHINS = "ShortBeakedCommonDolphin RissoGg1 RissoGg2 ShortFinnedPilotWhale".split()
OTHER = "Cuvier Gervais Sowerby True".split()
T, W = sys.argv[1:3]
bins = 26280 * 12
bad = [bytearray(bins) for _ in SITES]      # 1 no recording, 2 dolphins
whale = [bytearray(bins) for _ in SITES]
for name in ["SpermWhale"] + DOLPHINS + OTHER:
    with open(f"{T}/{name}_5minBin.csv") as f:
        next(f)
        for i, row in enumerate(f):
            for j, c in enumerate(row.rstrip().split(",")[1:8]):
                if c in ("", "NaN"):
                    bad[j][i] |= 1
                elif float(c) > 0:
                    if name == "SpermWhale":
                        whale[j][i] = 1
                    elif name in DOLPHINS:
                        bad[j][i] |= 2
heard = due = pieces = gales = 0
for j, s in enumerate(SITES):
    wind = json.load(open(f"{W}/{s}.json"))["hourly"]["wind_speed_10m"]
    n, k = [0] * 26280, [0] * 26280
    for i in range(bins):
        if bad[j][i] or (i and bad[j][i - 1] & 2) or (i + 1 < bins and bad[j][i + 1] & 2):
            continue
        n[i // 12] += 1
        k[i // 12] += whale[j][i]
    found = []
    for t, v in enumerate(wind):
        if v >= 15:
            if found and t - found[-1][1] <= 24:
                found[-1][1] = t
            else:
                found.append([t, t])
    kind = {}                                # hour -> "in", ("after", gale) or "usual"
    for g, (a, z) in enumerate(found):
        for t in range(a, z + 1):
            kind[t] = "in"
        for t in range(z + 1, z + 73):
            if t < 26280 and (g + 1 == len(found) or t < found[g + 1][0]):
                kind[t] = ("after", g)
    cls = lambda v: 0 if v < 5 else 1 if v < 7.5 else 2 if v < 10 else 9
    usual = [t for t in range(26280) if t not in kind and wind[t] < 10]
    per = {}
    for t, q in kind.items():
        if q == "in" or wind[t] >= 10:
            continue
        nn = kk = 0
        for d in range(max(0, t - 720), min(26280, t + 721)):
            if d not in kind and cls(wind[d]) == cls(wind[t]):
                nn += n[d]
                kk += k[d]
        if nn >= 144:
            r = per.setdefault(q[1], [0, 0.0, 0])
            r[0] += k[t]
            r[1] += n[t] * kk / nn
            r[2] += n[t]
    for r in per.values():
        if r[2] >= 72:
            gales += 1
            heard += r[0]
            due += r[1]
            pieces += r[2]
print(f"gales {gales}, pieces {pieces}, with sperm whales {heard}, usual {due:.1f}, loss {1 - heard / due:+.4f}")
