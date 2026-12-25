"""Second, independent count: near coda starts by dive stage of the wearer.

Run: python3 -I check.py DIR BOUTS
DIR holds S19A/ and S01/. All times are integers of 1e-7 s, so window and stage edges are exact.
"""
import csv
import math
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict

SEC = 10**7
STAGES = ["descent", "surface", "shallow", "ascent", "bottom", "none"]
REST = ("surface", "shallow", "ascent")
# Windows of delta = other start - wearer start, half open [lo, hi), in ms.
WINDOWS = {"far-": (-1000, -150), "near-": (-150, 0), "near+": (0, 150), "far+": (150, 1000)}
SHIFTS = ((-10 * SEC, -2 * SEC), (2 * SEC, 10 * SEC))
WORLDS = 20000


def ticks(text):
    return round(float(text) * SEC)


def read_codas(folder):
    """Return {date: (tag, wearer codas, other codas)}, one tag per date. A coda is a list of click times."""
    with open(f"{folder}/S01/DominicaCodas.csv", encoding="utf-8-sig", newline="") as f:
        s01 = {}
        for row in csv.DictReader(f):
            if row["Date"]:
                d, m, y = row["Date"].replace("/", "-").split("-")
                s01[row["codaNUM2018"]] = f"{y}-{m}-{d}"
    wearer, others, dates = defaultdict(list), defaultdict(list), defaultdict(Counter)
    with open(f"{folder}/S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["Focal"] == "":
                continue  # sw133b
            clicks = [ticks(row["TsTo"])]
            # The first nClicks - 1 intervals; stop at a missing one. 40 interval columns exist.
            for i in range(1, min(int(float(row["nClicks"])) - 1, 40) + 1):
                gap = ticks(row[f"ICI{i}"] or 0)
                if gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
            (wearer if float(row["Focal"]) == 1 else others)[row["Tag"]].append(clicks)
            if row["codaNUM2018"] in s01:
                dates[row["Tag"]][s01[row["codaNUM2018"]]] += 1
    chosen = {}
    for tag in sorted(wearer):
        date = dates[tag].most_common(1)[0][0]
        if date not in chosen or len(wearer[tag]) > len(wearer[chosen[date]]):
            chosen[date] = tag
    return {d: (t, wearer[t], others[t]) for d, t in sorted(chosen.items())}


def listed_twice(coda, wearer):
    for w in wearer:
        if abs(w[0] - coda[0]) > 20 * SEC:
            continue
        if any(abs(a - b) <= SEC // 1000 for a in coda for b in w):
            return True
        if len(w) == len(coda) and abs(w[0] - coda[0]) <= 2 * SEC and all(
            abs((a2 - a1) - (b2 - b1)) <= SEC // 100 for a1, a2, b1, b2 in zip(coda, coda[1:], w, w[1:])
        ):
            return True
    return False


def clusters(wearer, others, screen_first=True):
    """Return [(first start, latest end, wearer starts, other starts)] and the number of screened rows."""
    kept = [o for o in others if not listed_twice(o, wearer)]
    keep_ids = {id(o) for o in kept}
    rows = sorted([(c[0], c[-1], 1, True) for c in wearer]
                  + [(c[0], c[-1], 0, id(c) in keep_ids) for c in (kept if screen_first else others)])
    groups, end = [], None
    for row in rows:
        if end is None or row[0] > end + 30 * SEC:
            groups.append([])
            end = row[1]
        groups[-1].append(row)
        end = max(end, row[1])
    out = []
    for g in groups:
        g = [r for r in g if r[3]]
        w, o = [r[0] for r in g if r[2]], [r[0] for r in g if not r[2]]
        if len(w) >= 2 and len(o) >= 2:
            t0, t1 = g[0][0], max(r[1] for r in g)
            if t1 - t0 >= 25 * SEC:
                out.append((t0, t1, w, o))
    return out, len(others) - len(kept)


def read_stages(path, column="phase", skip_moved=False):
    table = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            stage = "none" if skip_moved and row["tag_position"] == "moved" else row[column]
            table["sw" + row["tag"].split("_")[1]].append((int(row["start_s"]) * SEC, int(row["end_s"]) * SEC, stage))
    return {t: sorted(v) for t, v in table.items()}


def stage_at(rows, t):
    i = bisect_right(rows, (t, math.inf, "")) - 1
    return rows[i][2] if i >= 0 and rows[i][0] <= t < rows[i][1] else "none"


def chance(o, w, lo, hi, t0, t1, circular=False):
    """Share of shifts u for which the wrapped other start lies in [w+lo, w+hi) and inside the cluster."""
    span, total = t1 - t0, 0
    a, b = w + lo, w + hi
    if not circular:
        a, b = max(a, t0), min(b, t1)
    for k in (-1, 0, 1):  # a span of at least 25 s is longer than any shift
        for u0, u1 in SHIFTS:
            total += max(0, min(b - o - k * span, u1) - max(a - o - k * span, u0))
    return total / (16 * SEC)


def count(groups, stages, circular=False):
    """Return {(cluster index, stage, window): [observed, expected]}."""
    cells = defaultdict(lambda: [0, 0.0])
    for i, (t0, t1, wearer, others) in enumerate(groups):
        for w in wearer:
            s = stage_at(stages, w)
            for name, (lo, hi) in WINDOWS.items():
                lo, hi = lo * SEC // 1000, hi * SEC // 1000
                cell = cells[i, s, name]
                for o in others:
                    cell[0] += lo <= o - w < hi
                    cell[1] += chance(o, w, lo, hi, t0, t1, circular)
    return cells


def stepped(groups, stages, step=SEC // 50):
    """Expected near pairs by stage by brute force: shift, wrap, count. Guards `chance`."""
    out, near = Counter(), 150 * SEC // 1000
    for t0, t1, wearer, others in groups:
        by = defaultdict(list)
        for w in wearer:
            by[stage_at(stages, w)].append(w)
        for u0, u1 in SHIFTS:
            for u in range(u0 + step // 2, u1, step):
                for o in others:
                    x = t0 + (o + u - t0) % (t1 - t0)
                    for s, ws in by.items():
                        # -near <= x - w < near
                        out[s] += bisect_right(ws, x + near) - bisect_right(ws, x - near)
    return {s: n * step / (16 * SEC) for s, n in out.items()}


def total(cells, stages, windows):
    picked = [v for (_, s, w), v in cells.items() if s in stages and w in windows]
    return sum(v[0] for v in picked), sum(v[1] for v in picked)


def solve(rows):
    """rows: (n down, n rest, e down, e rest) by date. Root of sum n1 = sum n * th*e1 / (th*e1 + e0)."""
    rows = [r for r in rows if r[2] > 0 and r[3] > 0]
    down, rest = sum(r[0] for r in rows), sum(r[1] for r in rows)
    if not down and not rest:
        return math.nan
    if not down:
        return 0.0
    if not rest:
        return math.inf
    lo, hi = -20.0, 20.0
    for _ in range(50):
        mid = (lo + hi) / 2
        th = math.exp(mid)
        if sum((a + b) * th * e1 / (th * e1 + e0) for a, b, e1, e0 in rows) < down:
            lo = mid
        else:
            hi = mid
    return math.exp((lo + hi) / 2)


def table(data, rest=REST, windows=("near-", "near+")):
    out = {}
    for date, cells in data.items():
        (n1, e1), (n0, e0) = total(cells, ("descent",), windows), total(cells, rest, windows)
        if e1 > 0 and e0 > 0:
            out[date] = (n1, n0, e1, e0)
    return out


def line(name, rows):
    n1, n0, e1, e0 = (sum(r[i] for r in rows.values()) for i in range(4))
    print(f"{name}: dates {len(rows)}; down {n1} / {e1:.3f} = {n1 / e1:.3f}; "
          f"other {n0} / {e0:.3f} = {n0 / e0:.3f}; theta {solve(rows.values()):.4f}")


def worlds(data, theta, variance, per_date, rng):
    """Worlds without a difference: each stage of each stretch has a gamma level, the total is kept."""
    cells = defaultdict(float)
    dates = list(table(data))
    for d, date in enumerate(dates):
        for (i, s, w), (_, e) in data[date].items():
            if w.startswith("near") and (s == "descent" or s in REST) and e > 0:
                cells[d, i, s] += e
    keys, expected = list(cells), list(cells.values())
    base = table(data)
    n_date = [base[d][0] + base[d][1] for d in dates]
    thetas = []
    for _ in range(WORLDS):
        rate = [e * rng.gammavariate(1 / variance, variance) for e in expected]
        if per_date:
            hits = []
            for d, n in enumerate(n_date):
                pick = [j for j, k in enumerate(keys) if k[0] == d]
                hits += rng.choices(pick, [rate[j] for j in pick], k=n)
        else:
            hits = rng.choices(range(len(keys)), rate, k=sum(n_date))
        n = [[0, 0] for _ in dates]
        for j in hits:
            n[keys[j][0]][keys[j][2] != "descent"] += 1
        thetas.append(solve([(*n[d], *base[date][2:]) for d, date in enumerate(dates)]))
    thetas.sort()
    high = len(thetas) - bisect_left(thetas, theta * (1 - 1e-9))
    print(f"  variance {variance}, {'each date' if per_date else 'overall'} total held ({sum(n_date)} pairs, "
          f"{len(keys)} cells): theta >= observed in {high} of {WORLDS} = {high / WORLDS:.4f}; "
          f"median {thetas[WORLDS // 2]:.2f}, 95% between {thetas[WORLDS // 40]:.2f} and {thetas[-WORLDS // 40]:.2f}")


def self_check():
    assert abs(solve([(5, 5, 1.0, 1.0)]) - 1) < 1e-9
    assert abs(solve([(6, 3, 1.0, 1.0), (4, 2, 2.0, 2.0)]) - 2) < 1e-9
    # Deep inside a long cluster a pair 5 s apart is moved together by 0.3 s of the 16 s of shifts.
    s = SEC
    assert abs(chance(105 * s, 100 * s, -s * 3 // 20, s * 3 // 20, 0, 300 * s) - 0.3 / 16) < 1e-12
    # At the edge half of the window is outside the cluster and does not count.
    assert abs(chance(5 * s, 0, -s * 3 // 20, s * 3 // 20, 0, 300 * s) - 0.15 / 16) < 1e-12


def main(folder, bouts):
    self_check()
    codas, stages = read_codas(folder), read_stages(bouts)
    groups, data, brute = {}, {}, Counter()
    near = ("near-", "near+")
    print("1. NEAR PAIRS BY DATE: observed / expected by stage of the wearer")
    print(f"{'date':10} {'tag':7} {'wearer':>6} {'other':>5} {'screened':>8} {'clusters':>8}  "
          + " ".join(f"{s:>13}" for s in STAGES) + f" {'all':>13}")
    for date, (tag, w, o) in codas.items():
        groups[date], screened = clusters(w, o)
        data[date] = count(groups[date], stages.get(tag, []))
        brute.update(stepped(groups[date], stages.get(tag, [])))
        text = ["%d / %.3f" % total(data[date], (s,), near) for s in STAGES]
        text.append("%d / %.3f" % total(data[date], STAGES, near))
        print(f"{date:10} {tag:7} {len(w):6} {len(o):5} {screened:8} {len(groups[date]):8}  "
              + " ".join(f"{t:>13}" for t in text))
    sums = {s: [sum(x) for x in zip(*(total(c, (s,), near) for c in data.values()))] for s in STAGES}
    print(" " * 50 + " ".join("%13s" % ("%d / %.3f" % tuple(sums[s])) for s in STAGES))
    n, e = (sum(v[i] for v in sums.values()) for i in (0, 1))
    print(f"all 14 dates: {n} / {e:.3f} = {n / e:.3f}")
    print("expected again by stepping the shift every 0.02 s: "
          + ", ".join(f"{s} {brute[s]:.3f}" for s in STAGES if sums[s][1]))
    for s in STAGES:
        assert abs(brute[s] - sums[s][1]) < 0.01 * max(1, sums[s][1]), s

    rows = table(data)
    theta = solve(rows.values())
    print("\n2. THETA: down over not down, inside dates")
    for d, (n1, n0, e1, e0) in rows.items():
        print(f"  {d} {codas[d][0]}: down {n1} / {e1:.3f}, not down {n0} / {e0:.3f}")
    line("  pooled", rows)
    without = {d: solve([r for k, r in rows.items() if k != d]) for d in rows}
    for d, t in without.items():
        print(f"  without {d} {codas[d][0]}: theta {t:.4f}")
    if theta >= 2.20 and min(without.values()) > 1:
        verdict = "MORE ON THE WAY DOWN"
    elif theta <= 0.40 and max(without.values()) < 1:
        verdict = "LESS ON THE WAY DOWN"
    else:
        verdict = "UNDECIDED"
    print(f"  verdict by the plan's rule: {verdict}")

    print("\n3. CHECKS")
    line("  check 1, delta < 0 alone (-0.15 to 0)", table(data, windows=("near-",)))
    line("    (delta >= 0 alone, 0 to 0.15)", table(data, windows=("near+",)))
    line("  check 3, against shallow alone", table(data, rest=("shallow",)))
    line("  check 4, 0.15 to 1 s, both sides", table(data, windows=("far-", "far+")))

    print(f"\n4. WORLDS WITH NO DIFFERENCE ({WORLDS} each)")
    rng = random.Random(1632)
    for per_date in (False, True):
        for variance in (0.5, 1.0):
            worlds(data, theta, variance, per_date, rng)

    print("\nOTHER READINGS OF THE TEXT (near pairs)")
    line("  as above", rows)
    line("  clusters drawn before the screens", table({
        d: count(clusters(w, o, screen_first=False)[0], stages.get(t, [])) for d, (t, w, o) in codas.items()}))
    line("  distance taken round the circle", table({
        d: count(groups[d], stages.get(codas[d][0], []), circular=True) for d in codas}))
    for name, st in (("stage by depth alone (phase_b)", read_stages(bouts, "phase_b")),
                     ("seconds where the tag had moved left out", read_stages(bouts, skip_moved=True))):
        line("  " + name, table({d: count(groups[d], st.get(codas[d][0], [])) for d in codas}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
