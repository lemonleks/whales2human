"""Run both preregistered windows and the later second-peak check."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tracks import FILES, load, verify, positions, links, tracks
from peaks import Click, make_clicks, training, visible, second, passed

FLAG = "long missing diag short diag_std diag_wide short_std short_wide"
PHASES = (0, 1, -1)


def contrast(rows):
    """Pool contrasts within a track (pair), then weight groups equally."""
    scores = []
    n = 0
    for lag, clicks in rows:
        if lag is None:
            continue
        values = [v for c in clicks if (v := c.contrast(lag / 2)) is not None]
        if values:
            scores.append(np.mean(values, axis=0))
            n += len(values)
    result = " ".join(f"{x:+.6f}" for x in np.mean(scores, axis=0)) if scores else "NA NA"
    return f"{len(scores)}/{len(rows)} {n}/{sum(len(cs) for _,cs in rows)} {result}"


def original(groups, k, phase, nav, out):
    hits = np.zeros(8, dtype=int)
    multiple = np.zeros(8, dtype=int)
    reasons = [Counter() for _ in range(2)]
    for valid, lags in groups:
        if lags[k] is None:
            continue
        subtotal = np.zeros(8, dtype=int)
        for pair in valid:
            flags, statuses = visible(pair, lags[k], phase, nav)
            for side, states in enumerate(statuses):
                for j, status in enumerate(states):
                    reasons[side][j, status] += 1
            subtotal += flags
        hits += subtotal
        multiple += subtotal >= 2
    print("phase", phase, "hits", *hits, "groups_ge2", *multiple, file=out)
    if not phase:
        for i, counts in enumerate(reasons):
            if counts:
                print("  station", "AB"[i], "anchor,1,2,3,4 counts", file=out)
                for key in sorted(set(s for j, s in counts)):
                    print("   ", key, *(counts[j, key] for j in range(5)), file=out)


def repeat(groups, k, phase, nav, report, totals):
    """Rotate A outcomes exhaustively. Score alternative periods on the same target."""
    label = f"phase={phase:+d}"
    rows = []
    details = []
    for i, (valid, lags) in enumerate(groups):
        lag = lags[k]
        if lag is None:
            print(label, "group", i+1, "no_L", len(valid), file=report)
            continue
        local = []
        reject = np.zeros(2, dtype=int)
        for pair in valid:
            flags, hit = second(pair, lag, phase, nav)
            local.append(flags)
            if hit is not None:
                ws, margins = hit
                reject += passed(margins)
                details.append((i+1, f"{lag / 100:.2f}", *ws,
                                *(f"{x:+.5f}" for x in margins)))
        a, b = np.array(local).T
        hits = sum(a & b)
        rotated = [sum(np.roll(a, j) & b) for j in range(1, len(a))]
        assert sum(rotated) == sum(a) * sum(b) - hits
        donors = [ls[k] for j, (_, ls) in enumerate(groups) if j != i and ls[k] is not None]
        swap = [sum(all(second(p, other, phase)[0]) for p in valid) for other in donors]
        avg = np.mean(swap) if swap else 0.
        row = [len(valid), sum(a), sum(b), hits, *reject, np.mean(rotated),
               avg, int(not swap), int(hits if swap else 0)]
        rows.append(row)
        print(label, "group", i+1, *row[:6], f"{row[6]:.4f}",
              f"{avg:.4f}" if swap else "NA", len(donors), file=report)
    for hit in details:
        print(label, "hit", *hit, file=report)
    total = np.sum(rows, axis=0) if rows else np.zeros(10)
    totals += total
    print(label, "sum", summary(total), file=report)


def summary(row):
    return " ".join([*(str(int(v)) for v in row[:6]), f"{row[6]:.4f}",
                     f"{row[7]:.4f}" if row[0] else "NA",
                     "no_donor", str(int(row[8])), "matched_target_hits", str(int(row[9]))])


def replay(cache, out, report):
    verify(cache)
    print("T-5046: matched and single-station contrasts give groups and clicks "
          "used/eligible, C2 and (C1+C3)/2.", file=out)
    print("Phase in half-tau units. Hits and groups with >=2 hits each ordered:", FLAG, file=out)
    print("T-5046: L in samples except for hit lines. Phase in half-tau units.", file=report)
    print("group ID: valid local_A local_B both std wide rotated donor n_donors", file=report)
    print("hit: group L_ms W_A W_B min_std_us min_wide_us", file=report)
    print("sum: valid local_A local_B both std wide rotated donor (sum over eligible targets)", file=report)
    totals = np.zeros((2, 2, 3, 10))
    for name, start, _ in FILES:
        day = name[:10]
        print("\n", day, file=out)
        print("\n", day, file=report)
        nav = positions(cache, name, start)
        all_tracks, by_mark = [], []
        for letter in "AB":
            x, y = load(cache / day, letter)
            tr, counts = tracks(x, y)
            print(letter, *[f"{k}={n}" for k, n in sorted(counts.items())], file=out)
            all_tracks.append(tr)
            pool = make_clicks(y, tr)
            by_mark.append(pool)
            del x, y
            single = [(training([pool[t] for t in series[::2]]),
                       [pool[t] for t in series[1::2]]) for series in tr]
            print("single", letter, contrast(single), file=out)
        for shift in (0, 5, -5):
            paired, counts = links(*all_tracks, nav, shift)
            print("A_shift_s", shift, *[f"{k}={n}" for k, n in sorted(counts.items())], file=out)
            if not paired:
                print("no groups, 0 eligible, both splits and all phases abstain", file=out)
            for parity, split in enumerate(("odd", "even")):
                groups = []
                for group in paired:
                    pairs = [(by_mark[0][a], by_mark[1][b]) for a, b in group]
                    lags = [training([p[k] for p in pairs[parity::2]]) for k in (0, 1)]
                    groups.append((pairs[1-parity::2], lags))
                agree = sum(None not in ls and abs(ls[0]-ls[1]) <= 12 for _, ls in groups)
                if not shift:
                    print("training", split, "agree", agree, "/", len(groups), file=report)
                    for i, (v, ls) in enumerate(groups):
                        print("group", i+1, "pairs", len(paired[i]), "valid", len(v),
                              "L_A", ls[0], "L_B", ls[1], file=report)
                for k in (1, 0):
                    if k == 1 and groups:
                        print("training", split, "B", file=out)
                        for side in (0, 1):
                            vals = [(ls[k], [p[side] for p in valid]) for valid, ls in groups]
                            print("matched", "AB"[side], contrast(vals), file=out)
                        for phase in PHASES:
                            original(groups, k, phase, nav, out)
                    if not shift:
                        print("station", "AB"[k], "abstain_groups", sum(ls[k] is None
                              for _, ls in groups), file=report)
                        for j, phase in enumerate(PHASES):
                            repeat(groups, k, phase, nav, report, totals[parity, k, j])
        Click.peak.cache_clear()
    print("\nAll dates", file=report)
    for parity, split in enumerate(("odd", "even")):
        for k in (1, 0):
            for j, phase in enumerate(PHASES):
                print(split, "AB"[k], phase, summary(totals[parity, k, j]), file=report)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable input checks")
    cache, folder = [Path(x).resolve() for x in sys.argv[1:]]
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "results.txt").open("w") as out, (folder / "repeat.txt").open("w") as report:
        replay(cache, out, report)
