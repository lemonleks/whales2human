"""The planned score from the published counts of every voyage alone. No download, standard library only.
python3 -I from_counts.py experiments/spoken-ships/voyages.csv"""
import csv
import random
import sys

R = [{k: v if k == "voyage" else int(v) for k, v in r.items()} for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))]
rng = random.Random(25)


def gain(rows, what="whales"):
    b, a = sum(r[what + "_before"] for r in rows), sum(r[what + "_after"] for r in rows)
    return 2 * (a - b) / (a + b), b, a


def p_value(rows, n=9999):
    d = [r["whales_after"] - r["whales_before"] for r in rows]
    d = [x for x in d if x]
    return (1 + sum(abs(sum(x if rng.random() < .5 else -x for x in d)) >= abs(sum(d)) for _ in range(n))) / (n + 1)


draws = [rng.choices(R, k=len(R)) for _ in range(4000)]
for name, rows in (("both sets", R), ("first set", [r for r in R if r["set"] == 1]), ("second set", [r for r in R if r["set"] == 2])):
    g, b, a = gain(rows)
    print(f"{name:10s} {sum(r['talks'] for r in rows)} talks, {len(rows)} voyages, {b} before, {a} after, gain {g:+.3f}, p {p_value(rows):.3f}")
q = sorted(gain(d)[0] for d in draws)
print(f"95% range of the gain {q[100]:+.3f} to {q[3899]:+.3f}")
fin = sum(gain(d)[0] > gain(d, "finbacks")[0] for d in draws) / len(draws)
calm = sum(gain(d, "none_harpooned")[0] > 0 for d in draws) / len(draws)
print(f"more than for finbacks in {100 * fin:.1f}% of draws, a rise without a harpooned whale in {100 * calm:.1f}% (90% asked of both)")
