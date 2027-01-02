"""Audit transferred decisions on every original Linux score, including Silent."""
# SPDX-License-Identifier: MIT
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held_transfer as sparse
import support_report as report


def rank(background, e, minimum, budget):
    common = background[..., 0] > e
    remaining = budget - int(common.sum())
    if remaining < 0:
        raise ValueError("Infeasible alarm budget")
    values = np.sort(background[..., 2][~common])[::-1]
    return minimum if remaining >= len(values) else max(minimum, float(values[remaining]))


def tests():
    test = np.array([[2, 0, 100], [1, 0, 8], [0, 0, 8], [0, 0, 5]])
    for limit, expected in ((2, 8), (3, 5), (4, 4)):
        assert rank(test, 1, 4, limit) == expected
        assert sparse.select(dict(enumerate(test)), 1, 4, limit) == expected
    for func, data in ((rank, test), (sparse.select, dict(enumerate(test)))):
        try:
            func(data, 1, 4, 0)
        except ValueError:
            continue
        raise AssertionError("Infeasible budget passed")


def verify(root):
    native, rows, flags = sparse.held_pairs.load(HERE / "held-tails.txt")
    lines = (HERE / "held-cal.txt").read_text().splitlines()
    archived = np.array(next(line for line in lines if line.startswith("cuts ")).split()[-4:],
                        dtype=float)
    e, u, minimum, _ = archived
    for split, start in (("dev", 8710000), ("check", 8720000)):
        values, replaced, quiet = report.read(root, split)
        log = (HERE / ("held-"+split+".txt")).read_text().splitlines()
        for name, a in zip(("scores", "replacement", "silent"), (values, replaced, quiet)):
            assert name+" "+sha256(a.tobytes()).hexdigest() in log
        for array in (values, quiet):
            np.testing.assert_array_equal(array > native, array > archived)
        if split == "dev":
            bg = values[:, :, :, 0]
            cut = rank(bg, e, minimum, 27)
            assert cut == sparse.select(rows["dev"][0], e, minimum, 27)
            def cost(t):
                return np.count_nonzero((bg[..., 0] > e) | (bg[..., 2] > t))
            assert cost(cut) <= 27
            assert cut == minimum or cost(np.nextafter(cut, -np.inf)) > 27
            print("dev rank cutoff", cut, "alarms immediately below and at",
                  cost(np.nextafter(cut, -np.inf)), cost(cut))
        # Never fit a second threshold on check.
        base = (values[..., 0] > e) | (values[..., 1] > u)
        held = (values[..., 0] > e) | (values[..., 2] > cut)
        result = sparse.analyze(rows[split], flags, (e, u, cut))
        np.testing.assert_allclose(sparse.reduction(result, split),
                                   report.interval(base[:, :, ::2, 1], held[:, :, ::2, 1]),
                                   rtol=0, atol=1e-12)

        def keys(mask):
            return {("NV"[p], start+int(i), "FD"[a], int(o))
                    for p, a, i, o in zip(*np.where(mask))}

        for name, votes, rival, j, threshold in (("B", base, held, 1, u), ("H", held, base, 2, cut)):
            bg = votes[:, :, :, 0]
            assert keys(bg) == result[name][0]
            assert keys(bg & ~rival[:, :, :, 0]) == result[name, "background", "extra"]
            for parity, label in enumerate(("weak", "strong")):
                mask = np.arange(bg.shape[2])[None, None, :, None] % 2 == parity
                hits = votes[:, :, :, 1] & mask
                extra = hits & ~rival[:, :, :, 1]
                assert keys(hits) == result[name][parity+1]
                assert keys(extra) == result[name, label, "extra"]
                for status in (0, 1):
                    chosen = extra & (replaced[:, None, :, None] == status)
                    assert (keys(chosen), keys(chosen & ~bg)) == result[name, label, status]
            alarms = (quiet[..., 0] > e) | (quiet[..., j] > threshold)
            for p, panel in enumerate("NV"):
                retained = alarms[p, ~replaced[p, :500]]
                print(split, name, "Silent", panel, *retained.sum(0), "of", len(retained))
        # Descriptive decomposition of any transferred benefit beyond E.
        common = values[..., 0] > e
        for label, x in (("E", common), ("K beyond E", held & ~common)):
            print(split, label, "background weak strong", x[:, :, :, 0].sum(),
                  x[:, :, ::2, 1].sum(), x[:, :, 1::2, 1].sum())
        print(split, base.size, "views per rule verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tests()
    verify(Path(sys.argv[1]))
