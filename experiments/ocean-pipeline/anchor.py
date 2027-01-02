"""Additional sensitivity. A frozen early threshold versus a changing noise level. MIT."""
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detector import DEN, history, read
from peaks import directional, first
from scenes import ARMS, SEEDS, generate
from spread import train


def detect(g, m, factor):
    a, b = 2176, 2944
    result = {}
    for arm in ARMS:
        x = train(g, arm, m)
        x[:, :, a:] += (factor-1)*g.noise[:, :, a:]
        fixed = history(x, 1024, 1088)["median"]
        values = directional(x, a, b)
        timed = first(DEN*values**2 > 25*fixed, a)
        # Recompute the same cutoff in amplitude units from explicit old blocks.
        blocks = x[:, :, :1024].reshape(24, 2, 16, 64)
        rms = np.sqrt(np.median(np.mean(blocks**2, axis=(1, 3)), axis=1))
        assert np.array_equal(timed >= 0, np.max(values, axis=1) > 5*rms)
        result["early", arm] = timed
        result["rolling", arm] = read(x, a, b)["median"]
    assert np.array_equal(result["early", "soft"], result["early", "loud"])
    return result


def compare(m, factor):
    rows = defaultdict(list)
    truth, times = [], []
    for seed in SEEDS["check"]:
        g = generate(seed)
        absent = replace(g, assignment=np.full(24, 99))
        normal = detect(g, m, factor)
        empty = detect(absent, m, factor)
        truth.append(g.truth("null", "soft"))
        times.append(g.times("null"))
        for key in normal:
            rows[key].append((normal[key], empty[key]))
    planted = np.stack(truth)
    arrival = np.stack(times)
    passed = True
    for method in ("early", "rolling"):
        flags = []
        detail = []
        for arm in ARMS:
            normal, blank = map(np.stack, zip(*rows[method, arm]))
            flags.append(normal >= 0)
            exact = (planted & (normal == arrival)).sum()
            alarms = (blank >= 0).sum()
            detail.extend([exact, f"{exact/planted.sum():.6f}", alarms, f"{alarms/blank.size:.6f}"])
            if method == "early":
                passed &= (10*exact >= 9*planted.sum()) and (100*alarms <= blank.size)
        delta = flags[0].mean()-flags[1].mean()
        print(m, factor, method, planted.sum(), *detail, f"{delta:+.7f}")
    return passed


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print("m factor method plants soft_exact recall empty_hits rate loud_exact recall empty_hits rate D")
    results = [compare(m, factor) for m in (1, 9) for factor in (1, 3)]
    print("early all settings pass", int(all(results)))
