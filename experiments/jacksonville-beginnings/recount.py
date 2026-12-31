"""A second count of the votes of plan.md, standard library only and sharing no code with score.py.

    python3 -I experiments/jacksonville-beginnings/recount.py [RESULTS [RECORDER]]

The interval uses Python's random module, so its ends differ slightly from those of score.py."""
import csv, datetime, gzip, pathlib, random, sys
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent


def read(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def ident(r):
    return r["recording"] + "@" + "%.2f" % float(r["begin"])


def is_find(r):
    return float(r["score"]) >= 3.6 and float(r["off"]) <= 5.0


def week_of(stamp):
    return (datetime.datetime.strptime(stamp[:8], "%Y%m%d").date() - datetime.date(1970, 1, 1)).days // 7


def adjusted(t):
    finds, total, back, dirs = t[:4]
    b = back / dirs
    return (finds / total - b) / (1 - b)


def main(folder, recorder):
    listed = {ident(r): r for r in read(HERE.parent / "turn-to-starter" / "begin.csv.gz") if r["recorder"] == recorder}
    weeks = defaultdict(lambda: [0] * 8)
    planted = defaultdict(lambda: [0, 0])
    seen = set()
    for half in ("odd", "even"):
        d = pathlib.Path(folder) / half
        for r in read(d / "planted.csv.gz"):
            planted[r["level"]][0] += is_find(r); planted[r["level"]][1] += 1
        for r in read(d / "beginnings.csv.gz"):
            if r["turned"] != "0": continue
            i = ident(r); seen.add(i); k = listed[i]; t = weeks[week_of(r["recording"])]; y = is_find(r)
            t[0] += y; t[1] += 1
            slot = 4 if float(k["loud"]) >= 18 and int(k["before60"]) == 0 else 6
            t[slot] += y; t[slot + 1] += 1
        for r in read(d / "near.csv.gz"):
            if abs(int(r["degrees"])) in (12, 16):
                t = weeks[week_of(r["recording"])]; t[2] += is_find(r); t[3] += 1
    assert seen == set(listed)
    W = [weeks[w] for w in sorted(weeks)]
    S = [sum(c) for c in zip(*W)]
    rng = random.Random(679); draws = []
    for _ in range(4000):
        draws.append(adjusted([sum(c) for c in zip(*rng.choices(W, k=len(W)))]))
    draws.sort(); lo, hi = draws[100], draws[3899]
    a, an = planted["5.8"]; b, bn = planted[""]
    ok = bn >= 100 and a / an >= 0.8 and b / bn <= 0.10
    x = adjusted(S)
    print(f"hosts {bn}, 5.8 dB {a}/{an}, nothing {b}/{bn}, calibration {'holds' if ok else 'fails'}")
    print(f"finds {S[0]}/{S[1]}, beside {S[2]}/{S[3]}, corrected {100 * x:.1f}% ({100 * lo:.1f} to {100 * hi:.1f})")
    v1 = "repeats" if x >= 0.35 and lo >= 0.25 else "lower" if hi < 0.35 else "undecided"
    r, o = S[4] / S[5], S[6] / S[7]
    v2 = "carries over" if S[5] >= 50 and r < 0.35 and o - r >= 0.15 and r <= 0.6 * o else "does not carry over"
    print(f"rule of use {S[4]}/{S[5]}, others {S[6]}/{S[7]}")
    print(f"VOTE 1: {v1 if ok else 'search not calibrated here'}")
    print(f"VOTE 2: {v2 if ok else 'search not calibrated here'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a else HERE / "results", a[1] if len(a) > 1 else "JAX2020-495")
