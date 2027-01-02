"""Select one pair per deployment, each way. Plan in pairs-plan.md."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import field
import pairs_check


def panels():
    """Each three-tag group supplies three choices unless omitted."""
    groups = range(len(field.BLOCKS))
    drops = [(), *((i,) for i in groups), *((0, i) for i in groups if i != 0)]
    for omitted in drops:
        choices = []
        for i, block in enumerate(field.BLOCKS):
            choices.append([()] if i in omitted else list(combinations(block.split(), 2)))
        for panel in product(*choices):
            directions = set()
            for pair in panel:
                if pair:
                    a, b = pair
                    directions.update((f"sw{a}/sw{b}", f"sw{b}/sw{a}"))
            names = ["+".join(panel[i]) or "-" for i in (0, 5)]
            yield "+".join(map(str, omitted)) or "none", *names, directions


def main(folder):
    with redirect_stdout(StringIO()):
        data = field.observations(field.inputs(folder))
    assert len(data) == 11082 and data.pair.nunique() == 22
    data["receiver"] = data.pair.str.split("/").str[1]
    assert len(data.drop_duplicates(["receiver", "utc"])) == 8001
    raw = pairs_check.reconstruct(folder, data)
    print("depth omit 2005 2019 rows blocks directions fallback improved U V gain")
    for threshold in (0, 100):
        seen, summaries = set(), {}
        for omitted, early, late, directions in panels():
            key = frozenset(directions)
            assert key not in seen
            seen.add(key)
            d = data[data.pair.isin(directions)]
            assert set(d.pair) == directions
            assert not d.duplicated(["receiver", "utc"]).any()
            assert (d.groupby("group").pair.nunique() == 2).all()
            score = field.score(d, threshold)[:8]
            other = pairs_check.exact(raw, directions, threshold)
            assert score[:5] == other[:5]
            np.testing.assert_allclose(score[5:], other[5:], rtol=0, atol=1e-12)
            summaries.setdefault(omitted, []).append(score[7])
            print(threshold, omitted, early, late, *score[:5],
                  *(f"{v:.12f}" for v in score[5:]))
        assert len(seen) == 76
        print("summary depth omit panels positive minimum maximum")
        for omitted, gains in summaries.items():
            print("summary", threshold, omitted, len(gains),
                  sum(x > 0 for x in gains), f"{min(gains):.12f}", f"{max(gains):.12f}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
