"""Compare both absolute errors directly and account for all target changes."""
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from targets import repair, inputs, exclude, NANO, losses
from exchange import assign


def decompose(rows, listed):
    witness = assign(rows, (HERE/"cycles.txt").read_text(encoding="ascii"))
    other = losses(rows, witness)
    assert listed.keys() == other.keys()
    total = [F()]*4
    count = [0]*4
    print("old shared, new shared, old lost, new added (gain contributions, billionths down)")
    for d, src in listed.items():
        dst = other[d]
        assert len(src) == len(dst)
        overlap = src.keys() & dst.keys()
        pieces = [(src, overlap), (dst, overlap), (src, src.keys()-overlap), (dst, dst.keys()-overlap)]
        for j, (values, use) in enumerate(pieces):
            count[j] += len(use)
            total[j] += sum((values[i][0]-values[i][1] for i in use), F())/(len(listed)*len(src))
    a, b, c, e = total
    assert (a+c)*NANO//1 == 71019697 and (b+e)*NANO//1 == 12208059
    print("counts", *count)
    print("parts", *(q*NANO//1 for q in total))
    print("changes on shared, replaced and all", *(q*NANO//1 for q in (b-a, e-c, b+e-a-c)))


def compare(rows, full=False):
    names = [r.name for r in rows]
    listed = losses(rows, names)
    pooled = losses(rows, [0]*len(rows))
    # A date/type group is always eligible iff the listed set includes the whole group.
    for sure in (False, True):
        print("always eligible" if sure else "all listed targets")
        print("date count listed baseline / tempo, pooled baseline / tempo (billionths down)")
        table, n = [], 0
        for d, src in listed.items():
            ruled_out = {r.kind for i, r in enumerate(rows) if r.day == d and i not in src}
            ids = [i for i in src if not sure or rows[i].kind not in ruled_out]
            if ids:
                row = [mean(z[i][k] for i in ids) for z in (src, pooled[d]) for k in (0, 1)]
                n += len(ids)
                table.append(row)
                print(d, len(ids), *(x*NANO//1 for x in row))
        means = [mean(z) for z in zip(*table)]
        print("all", n, *(x*NANO//1 for x in means))
        print("listed wins losses ties with tempo", sum(r[1] < r[3] for r in table),
              sum(r[1] > r[3] for r in table), sum(r[1] == r[3] for r in table))
        print("listed and pooled gains", *((a-b)*NANO//1 for a, b in (means[:2], means[2:])))
    if full:
        decompose(rows, listed)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data, pairs = inputs(sys.argv[1:])
    rows = repair.panel(data[0], pairs)
    print("full repair")
    compare(rows, True)
    print("without 2015-03-26")
    compare([r for r in rows if r.day != "2015-03-26"])
    print("without shared marks")
    compare(repair.panel(data[0], pairs, exclude()))
