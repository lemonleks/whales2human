"""Looks chosen after the score. None of them changes a verdict.

    python3 -I experiments/savannah-donors/after.py [RESULTS]"""
import csv, gzip, pathlib, statistics, sys
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent


def main(folder):
    got, score, hosts = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in csv.DictReader(gzip.open(pathlib.Path(folder) / "pairs.csv.gz", "rt")):
        if r["excluded"]: continue
        y = float(r["score"]) >= 3.6 and float(r["off"]) <= 5
        got[r["donor"]].append(y); score[r["donor"]].append(float(r["score"])); hosts[r["recording"]].append(y)
    rate = {d: sum(v) / len(v) for d, v in got.items()}
    mean = lambda keep: 100 * statistics.mean(v for d, v in rate.items() if keep(d))
    misses = {d: len(v) - sum(v) for d, v in got.items()}
    weak = [d for d in rate if rate[d] < .8]
    print(f"donors below 80%: {len(weak)}, with {sum(misses[d] for d in weak)} of {sum(misses.values())} misses")
    print(f"donors found in 98% or more of their hosts: {sum(v >= .98 for v in rate.values())} of {len(rate)}")
    one = sorted((mean(lambda d: d != x), x) for x in rate)
    print(f"leaving out one donor: {one[0][0]:.1f}% (without {one[0][1]}) to {one[-1][0]:.1f}% (without {one[-1][1]})")
    worst = min(rate, key=rate.get)
    print(f"without 20200817 and without {worst}: {mean(lambda d: d[:8] != '20200817' and d != worst):.1f}%")
    rest = [d for d in rate if d[:8] != "20200817"]
    days = defaultdict(list)
    for d in rest: days[d[:8]].append(rate[d])
    print(f"without 20200817, each remaining donor day once: {100 * statistics.mean(statistics.mean(v) for v in days.values()):.1f}%")
    n = [len(v) for v in hosts.values()]
    print(f"kept donors per host: {min(n)} to {max(n)}, median {statistics.median(n):.0f}")
    print("median score by donor: " + ", ".join(f"{d} {statistics.median(score[d]):.1f}" for d in sorted(rate, key=rate.get)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "results")
