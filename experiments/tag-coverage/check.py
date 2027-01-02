"""Cross-check on synthetic data without reading any field records."""
from io import StringIO
from itertools import combinations
from pathlib import Path
import random
import runpy

here = Path(__file__).parent
module = runpy.run_path(str(here / "coverage.py"))
summarize = module["summarize"]
header = module["HEADER"] + "\n"


def evaluate(rows):
    return summarize(StringIO(header + "".join(",".join(map(str, row)) + "\n" for row in rows)))


def spans(dep, dev, whale, group="G"):
    return [(group, dep, dev, whale, s, 0, 10, 0) for s in ("attached", "audio", "motion")]


def test_examples():
    with (here / "example.csv").open() as f:
        r = summarize(f)
    assert (r["summed_pair_ms"], r["any_pair_ms"], r["longest_fixed_pair_ms"]) == (21400,11800,6000)
    a, b = spans("A",1,"X"), spans("B",2,"Y")
    assert evaluate(a+b+b)["any_pair_ms"] == 10
    for other in (spans("B",1,"Y"), spans("B",2,"X"), spans("B",2,"?"),
                  spans("B",2,"Y","H"), b[:-1]):
        assert evaluate(a+other)["any_pair_ms"] == 0
    for interval in [(10,20,0),(0,10,"?"),(0,10,5)]:
        assert evaluate(a+b[:-1]+[b[-1][:5]+interval])["any_pair_ms"] == 0
    for bad in ([], a+spans("A",2,"Z"), [a[0][:5]+(0,0,0)], [a[0][:5]+(0,10,-1)]):
        try:
            evaluate(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid input accepted")


def test_unbounded_clock():
    """A copied start looks plausible even when the actual runs only touch."""
    hour = 3_600_000

    def run(dep, start, error):
        return [row[:5] + (start, start + hour, error) for row in spans(dep, dep, dep)]

    first = run("A", 0, 0)
    copied = evaluate(first + run("B", 0, 0))
    unknown = evaluate(first + run("B", 0, "?"))
    corrected = evaluate(first + run("B", hour, 0))
    assert copied["longest_fixed_pair_ms"] == hour
    assert unknown["unknown_rows"] == 3 and unknown["incomplete_deployments"] == 1
    assert corrected["unknown_rows"] == corrected["incomplete_deployments"] == 0
    for result in (unknown, corrected):
        assert result["groups_with_overlap"] == 0
        assert result["longest_fixed_pair_ms"] == result["any_pair_ms"] == result["summed_pair_ms"] == 0


def test_grid():
    rng = random.Random(1062)
    for _ in range(1000):
        rows = []
        active = []
        for i in range(4):
            times = set(range(30))
            for s in ("attached", "audio", "motion"):
                present = set()
                for _ in range(rng.randrange(1,5)):
                    a, b = sorted(rng.sample(range(31), 2))
                    e = rng.randrange(4)
                    rows.append(("G",i,i,i,s,a,b,e))
                    present.update(range(a+e,b-e))
                times &= present
            active.append(times)
        rng.shuffle(rows)
        r = evaluate(rows)
        pairs = [a & b for a,b in combinations(active,2)]
        longest = 0
        for pair in pairs:
            count = 0
            for t in range(30):
                count = count+1 if t in pair else 0
                longest = max(longest,count)
        assert r["any_pair_ms"] == len(set.union(*pairs))
        assert r["summed_pair_ms"] == sum(map(len,pairs))
        assert r["longest_fixed_pair_ms"] == longest
        assert r["groups_with_overlap"] == int(any(pairs))


if __name__ == "__main__":
    test_examples()
    test_unbounded_clock()
    test_grid()
    print("Examples and 1000 synthetic grid checks passed.")
