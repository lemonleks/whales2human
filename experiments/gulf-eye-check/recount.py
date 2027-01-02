#!/usr/bin/env python3
"""Recount the eye-checked leftover Gulf score from the plan, without importing score.py.

    python3 experiments/gulf-eye-check/recount.py FOLDER

FOLDER holds the #5546 tables. Reads no sound.
"""
import csv, datetime, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
UP, QUIET = 900., 360.
FROM, TO = 360., 1080.
SLOPE = .3
OTHERS = list(range(-48, -14, 3)) + list(range(15, 55, 3))
LEAST = 5
SEED, DRAWS = 20270101, 20000
FLOOR_N, FLOOR_DATES, BAR = 40, 20, .040


def net(way):
    way = np.asarray(way, float)
    return float(((way >= SLOPE - 1e-6).sum() - (way <= -SLOPE + 1e-6).sum()) / (len(way) + 3))


def day(clock):
    return datetime.datetime.fromtimestamp(float(clock), datetime.timezone.utc).date().isoformat()


def main(folder):
    folder = pathlib.Path(folder)
    looks = list(csv.DictReader(open(HERE / "looks.csv")))
    words = {w: sum(1 for r in looks if r["eye"] == w) for w in ("call", "not", "abstain")}
    print(f"look call {words['call']}, not {words['not']}, abstain {words['abstain']}")
    if len(looks) != 53:
        raise SystemExit(f"expected 53 look rows, got {len(looks)}")
    kept = {r["call"] for r in looks if r["eye"] == "call"}

    pieces = {}
    for r in csv.DictReader(open(folder / "pieces.csv")):
        pieces.setdefault(r["encounter"], []).append(
            (float(r["at"]), float(r["way"]), float(r["score"])))
    moments = {}
    for r in csv.DictReader(open(folder / "moments.csv")):
        moments.setdefault(r["encounter"], {})[int(float(r["moment"]))] = r

    def window_net(enc, m):
        rows = [way for at, way, score in pieces.get(enc, [])
                if score >= 7 and m + FROM < at <= m + TO]
        return net(rows)

    def phase(enc, m):
        rows = [(at, way) for at, way, score in pieces.get(enc, []) if score >= 7]
        past = [way for at, way in rows if m - UP < at <= m]
        quiet = sum(1 for at, way in rows if m - QUIET < at <= m)
        return net(past), quiet

    diffs = []
    dates = set()
    coverage = 0
    rest_out = 0
    for enc in csv.DictReader(open(folder / "encounters.csv")):
        if enc["call"] not in kept:
            continue
        M = moments[enc["encounter"]]
        if M.get(0, {}).get("whole") != "1":
            coverage += 1
            continue
        others = [m * 60 for m in OTHERS if M.get(m * 60, {}).get("whole") == "1"]
        if len(others) < LEAST:
            coverage += 1
            continue
        call_net = round(window_net(enc["encounter"], 0.), 4)
        # moments.csv already holds the published net way, rounded to four places
        if abs(call_net - float(M[0]["net"])) > 5.1e-5:
            raise SystemExit(f"net way differs for encounter {enc['encounter']}")
        cp = phase(enc["encounter"], 0.)
        rest = []
        for m in others:
            op = phase(enc["encounter"], m)
            if op[0] <= 0 and op[1] <= cp[1]:
                rest.append(round(window_net(enc["encounter"], m), 4))
        if not rest:
            rest_out += 1
            continue
        diffs.append(call_net - float(np.mean(rest)))
        dates.add(day(enc["clock"]))

    print(f"coverage left out {coverage}, no rest-and-quiet moment {rest_out}")
    print(f"scored {len(diffs)} on {len(dates)} dates")
    if diffs:
        d = np.asarray(diffs, float)
        g = np.random.default_rng(SEED)
        b = g.choice(d, (DRAWS, len(d))).mean(1)
        mean, lo, hi = float(d.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))
        print(f"PRIMARY rest and quiet: {len(d)} encounters, mean {mean:+.3f} ({lo:+.3f} to {hi:+.3f}), "
              f"positive {sum(x > 0 for x in d)} of {len(d)}")
    else:
        mean = lo = hi = None
        print("PRIMARY rest and quiet: none")

    n, nd = len(diffs), len(dates)
    if mean is None or n < FLOOR_N or nd < FLOOR_DATES:
        verdict = "inconclusive"
    elif hi < 0:
        verdict = "opposite"
    elif mean >= BAR and lo > 0:
        verdict = "call adds"
    else:
        verdict = "no gain shown"
    print("VERDICT", verdict)


if __name__ == "__main__":
    main(sys.argv[1])
