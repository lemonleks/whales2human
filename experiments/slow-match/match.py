"""T-3668. Forecast B's next minute in metres, positive down."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "slow-level"))
import model


def run(path):
    audio, depths = model.read(path)
    rows = model.sample(audio, depths)
    errors, prior = model.predict(rows)
    repeats, singles = defaultdict(list), defaultdict(list)
    pairs = defaultdict(list)
    for i, ((g, a, b, t), _, _, (count, *_)) in enumerate(rows):
        if count == 1:
            singles[g].append(i)
        elif count >= 2:
            repeats[g].append(i)
            pairs[a, b].append(i)
    groups = sorted(g for g in repeats if singles[g] and
                    any(prior[i] is not None for i in repeats[g]))
    assert len(groups) == 4
    rotated = {i: j for seq in pairs.values() for i, j in zip(seq, seq[1:] + seq[:1])}

    def loss(i, donor):
        _, x, y, _ = rows[i]
        move = rows[donor][1][5] - x[1]
        return abs(y-x[1]), abs(y-x[1]-.25*move), errors[i][0]

    print("B time_s A SC B_last A_last observed persistence blend neighbor")
    stats = []
    for g in groups:
        ids = repeats[g]
        common = [i for i in ids if prior[i] is not None]

        def gain(sample, rotate=False):
            p, m, _ = np.mean([loss(i, rotated[i] if rotate else i) for i in sample], axis=0)
            return p-m

        for i in ids:
            (_, a, b, t), x, y, counts = rows[i]
            print(b, (t-depths[b][2])/1000, a, counts[0],
                  *("%.4f" % v for v in (x[1], x[5], y, *loss(i, i))))
        print("counts", g, len(ids), len(singles[g]), len(common),
              sum(rotated[i] == i for i in ids))
        stats.append([*np.mean([loss(i, i) for i in ids], axis=0), gain(ids),
                      gain(singles[g]), gain(common), gain([prior[i] for i in common]),
                      gain(ids, True)])

    print("group persistence blend neighbor gain single common earlier rotated")
    for g, values in zip(groups, stats):
        print(g, *("%.6f" % v for v in values))
    print("equal", *("%.6f" % v for v in np.mean(stats, axis=0)))
    for j, g in enumerate(groups):
        p, m, n, *_ = np.mean(np.delete(stats, j, axis=0), axis=0)
        print("omit", g, "%.6f %.6f" % (p-m, n-m))

    # Equal group weights. Absolute error is linear between residual roots.
    terms = [(rows[i][2]-rows[i][1][1], rows[i][1][5]-rows[i][1][1],
              1/(len(groups)*len(repeats[g]))) for g in groups for i in repeats[g]]
    knots = {0., 1.} | {r/d for r, d, _ in terms if d and 0 < r/d < 1}
    best, fraction = min((sum(w*abs(r-f*d) for r, d, w in terms), f) for f in knots)
    print("oracle weight MAE", "%.8f %.8f" % (fraction, best))


if __name__ == "__main__":
    run(sys.argv[1])
