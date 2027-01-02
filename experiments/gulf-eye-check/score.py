#!/usr/bin/env python3
"""Score leftover Gulf marks that a blind look took for calls, against rest-and-quiet moments.

    python3 experiments/gulf-eye-check/score.py FOLDER

FOLDER holds the #5546 tables. Reads no sound. A mark enters only if looks.csv says call.
"""
import csv, datetime, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "group-turns"))
import turn as T

UP, QUIET = 900., 360.
SEED, DRAWS = 20270101, 20000
FLOOR_N, FLOOR_DATES, BAR = 40, 20, .040


def phase(r, m):
    P = r["pieces"]
    t = P[:, 0]
    return T.net(P[(t > m - UP) & (t <= m), 2]), int(((t > m - QUIET) & (t <= m)).sum())


def interval(d):
    d = np.asarray(d, float)
    g = np.random.default_rng(SEED)
    b = g.choice(d, (DRAWS, len(d))).mean(1)
    return float(d.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def day(clock):
    return datetime.datetime.fromtimestamp(float(clock), datetime.timezone.utc).date().isoformat()


def load(folder):
    E = {r["encounter"]: r for r in T.read(folder)}
    moments = {}
    for r in csv.DictReader(open(pathlib.Path(folder) / "moments.csv")):
        moments.setdefault(r["encounter"], {})[int(float(r["moment"]))] = r
    return E, moments


def looks():
    return {r["call"]: r for r in csv.DictReader(open(HERE / "looks.csv"))}


def scores(folder, keep):
    E, moments = load(folder)
    rows = []
    phases = []
    skipped = {"not": 0, "abstain": 0, "coverage": 0}
    for c, r in E.items():
        eye = keep[r["call"]]["eye"]
        if eye != "call":
            skipped[eye] = skipped.get(eye, 0) + 1
            continue
        M = moments[c]
        if M.get(0, {}).get("whole") != "1":
            skipped["coverage"] += 1
            continue
        others = [int(m) for m in T.OTHERS if M.get(int(m), {}).get("whole") == "1"]
        if len(others) < T.LEAST:
            skipped["coverage"] += 1
            continue
        call_phase = phase(r, 0.)
        other_phase = [phase(r, m) for m in others]
        phases.append(call_phase)
        phases.extend(other_phase)
        rows.append((c, r, others, call_phase, other_phase, float(M[0]["net"]),
                     [float(M[m]["net"]) for m in others]))
    return rows, np.array(phases, float), skipped


def pick_rest(call_phase, other_phase):
    up = np.array([p[0] <= 0 for p in other_phase])
    quiet = np.array([p[1] <= call_phase[1] for p in other_phase])
    return up & quiet


def pick_alike(call_phase, other_phase, sd):
    d = (((np.array(other_phase) - call_phase) / sd) ** 2).sum(1)
    k = np.zeros(len(other_phase), bool)
    k[np.argsort(d, kind="stable")[:3]] = True
    return k


def pick_strict(call_phase, other_phase):
    up = np.array([p[0] <= call_phase[0] + 1e-9 for p in other_phase])
    quiet = np.array([p[1] <= call_phase[1] for p in other_phase])
    return up & quiet


def report(name, pairs):
    if not pairs:
        print(f"{name}: none")
        return None
    d = [a - b for a, b in pairs]
    mean, lo, hi = interval(d)
    print(f"{name}: {len(pairs)} encounters, mean {mean:+.3f} ({lo:+.3f} to {hi:+.3f}), "
          f"positive {sum(x > 0 for x in d)} of {len(d)}")
    return mean, lo, hi, d


def main(folder):
    L = looks()
    words = {w: sum(1 for r in L.values() if r["eye"] == w) for w in ("call", "not", "abstain")}
    print(f"look call {words['call']}, not {words['not']}, abstain {words['abstain']}")
    rows, phases, skipped = scores(folder, L)
    print(f"left out by look not {skipped['not']}, abstain {skipped['abstain']}, coverage {skipped['coverage']}")
    sd = phases.std(0) if len(phases) else np.array([1., 1.])
    print(f"eligible after coverage {len(rows)}, phase spread {sd[0]:.3f} and {sd[1]:.3f}")
    primary, unmatched, alike, strict = [], [], [], []
    abstain = 0
    detail = []
    E = {r["encounter"]: r for r in csv.DictReader(open(pathlib.Path(folder) / "encounters.csv"))}
    for c, r, others, cp, op, call_net, other_net in rows:
        unmatched.append((call_net, float(np.mean(other_net))))
        k = pick_alike(cp, op, sd)
        alike.append((call_net, float(np.mean(np.array(other_net)[k]))))
        s = pick_strict(cp, op)
        if s.any():
            strict.append((call_net, float(np.mean(np.array(other_net)[s]))))
        rest = pick_rest(cp, op)
        if not rest.any():
            abstain += 1
            detail.append([c, E[c]["call"], E[c]["deployment"], E[c]["clock"], E[c]["kind"],
                           day(E[c]["clock"]), f"{call_net:.6f}", "", "", 0, "abstain"])
            continue
        matched = float(np.mean(np.array(other_net)[rest]))
        primary.append((call_net, matched, c, E[c]["call"], E[c]["deployment"], day(E[c]["clock"]),
                        call_net - matched))
        detail.append([c, E[c]["call"], E[c]["deployment"], E[c]["clock"], E[c]["kind"],
                       day(E[c]["clock"]), f"{call_net:.6f}", f"{matched:.6f}",
                       f"{call_net - matched:.6f}", int(rest.sum()), "score"])

    print(f"abstained, no rest-and-quiet moment {abstain}")
    got = report("PRIMARY rest and quiet", [(a, b) for a, b, *_ in primary])
    report("side unmatched", unmatched)
    report("side three nearest", alike)
    report("side strict", strict)

    dates = sorted({d for *_, d, _ in primary})
    print(f"primary dates {len(dates)}")
    if primary:
        for dep in sorted({x[4] for x in primary}):
            report(f"  without {dep}", [(a, b) for a, b, c, call, d, day_, diff in primary if d != dep])
        worst = None
        for day_ in dates:
            sub = [(a, b) for a, b, c, call, d, dd, diff in primary if dd != day_]
            if sub:
                m = float(np.mean([a - b for a, b in sub]))
                if worst is None or m < worst[0]:
                    worst = (m, day_, len(sub))
        if worst:
            print(f"lowest leave-one-date mean {worst[0]:+.3f} without {worst[1]} ({worst[2]} encounters)")
        strongest = max(primary, key=lambda x: abs(x[6]))
        report("without strongest absolute difference",
               [(a, b) for a, b, c, call, d, dd, diff in primary if c != strongest[2]])
        print(f"strongest encounter {strongest[2]} {strongest[3]} {strongest[4]} {strongest[5]} "
              f"difference {strongest[6]:+.3f}")
        for dep in sorted({x[4] for x in primary}):
            report(f"  only {dep}", [(a, b) for a, b, c, call, d, day_, diff in primary if d == dep])

    n = len(primary)
    nd = len(dates)
    if got is None or n < FLOOR_N or nd < FLOOR_DATES:
        verdict = "inconclusive"
    else:
        mean, lo, hi, _ = got
        if hi < 0:
            verdict = "opposite"
        elif mean >= BAR and lo > 0:
            verdict = "call adds"
        else:
            verdict = "no gain shown"
    print("VERDICT", verdict)

    with open(HERE / "scores.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["encounter", "call", "deployment", "clock", "kind", "date", "call_net",
                    "matched_net", "difference", "moments", "status"])
        w.writerows(detail)


if __name__ == "__main__":
    main(sys.argv[1])
