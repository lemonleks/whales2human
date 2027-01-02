"""Read original pressure directly and check all non-tightening cases."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "deep-coda-gap-attribution"))
import score as parent


def check_membership(rows, name, cases):
    saved = [(x[1], int(x[2])) for x in rows if x[0] == "case"]
    if name == "nominal":
        assert sorted(saved) == sorted(cases), "nominal case roster differs"
        return
    base = {line for day, line in saved}
    actual = {line for day, line in cases}
    removed, = [" ".join(x) for x in rows if x[:2] == [name, "removed"]]
    expected = f"{name} removed {sorted(base - actual)} added {sorted(actual - base)}"
    assert removed == expected, (removed, expected)


def check(csv_path, folder):
    parent.require_pin(csv_path, parent.cfg.S19A)
    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        annotations = dict(enumerate(csv.DictReader(f), 2))
    calls, _ = parent.read_codas(csv_path)
    records = parent.read_records(folder)
    raw = {tag: loadmat(folder / f"{tag}prh10.mat", variable_names=["p"])["p"].ravel()
           for tag in records}
    rows = [x.split() for x in (here / "result.txt").read_text().splitlines()]
    for edge, name in [(0, "nominal"), (-1, "early"), (1, "late")]:
        _, cases = parent.screens(calls, records, edge)
        check_membership(rows, name, cases)
        losses = defaultdict(list)
        for (day, line), window in sorted(cases.items()):
            r = annotations[line]
            _, a, b, offset, span = next(p for p in parent.cfg.PAIRS if p[0] == day)
            c = parent.cfg.csv_tag[r["Tag"]]
            other = b if c == a else a
            t = float(r["TsTo"]) + float(r["Duration"])
            u = t + (offset + span*edge) * (-1 if c == a else 1)
            i, j = int(t*10), int(u*10)
            old, half, now, y = (float(raw[other][j+k]) for k in (-100, -50, 0, 100))
            caller = float(raw[c][i])
            assert caller == window[0].depth[i]
            assert [old, half, now, y] == [window[2].depth[j+k] for k in (-100, -50, 0, 100)]
            d = 1 if caller > now else -1
            gap = Decimal(r["ICI1"]) - Decimal(r["ICI"+str(int(float(r["nClicks"]))-1)])
            sign = (gap > 0) - (gap < 0)
            base = 2*now-old
            forecasts = [base, base+d*sign, base-d*sign, base+d, base-d, 3*now-2*half]
            err = [abs(y-max(z, 0)) for z in forecasts]
            losses[day].append(err)
            if edge == 0:
                row, = [x for x in rows if x[0] == "case" and int(x[2]) == line]
                assert row[1] == day and list(map(int, row[3:5])) == [sign, d]
                assert [f"{z:.6f}" for z in err] == row[5:]
            if gap <= Decimal(".002"):
                print(name, line, "within2ms", abs(gap) <= Decimal(".002"),
                      "sign", sign, "toward", d, "projected, actual",
                      f"{base:.6f}", f"{y:.6f}")
        for k in range(6):
            mae = mean(mean(x[k] for x in group) for group in losses.values())
            row, = [x for x in rows if x[:2] == [name, "mean"]]
            assert f"{mae:.6f}" == row[k+2]
        print(name, len(cases), "checked")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
