"""Apply a joint one-second perturbation to pressure features and follow-up."""
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contrast
from influence import evaluate
from votes import panel, paths


def changed(reference, other, attr):
    assert [r.anchor for r in reference] == [r.anchor for r in other]
    return sorted(a.anchor.row for a, b in zip(reference, other) if attr(a) != attr(b))


def report(panels, rejected):
    print('shared clock exclusions', rejected)
    print('offset | n | away | sound | current | earlier | date loss | verdict')
    for delta, rows in sorted(panels.items()):
        print(delta, *contrast.totals(rows, 'speed'), mean(contrast.paired(rows).values()),
              evaluate(rows))
        if delta:
            for name, attr in [('away', lambda r: r.away),
                               ('current vote', lambda r: r.speed[0]),
                               ('earlier vote', lambda r: r.speed[30])]:
                print(name, 'flips', changed(panels[0], rows, attr))


if __name__ == '__main__':
    data = Path(sys.argv[1])
    report(*paths(data, panel.inventory(data), (-10, 0, 10)))
