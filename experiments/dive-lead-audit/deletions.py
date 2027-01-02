"""Independent of prediction quality, remove two source disputes or one recorder."""
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contrast
from influence import evaluate


def drop(rows):
    panels = {'voice': [r for r in rows if r.anchor.row not in (2100, 2152)]}
    for tag in sorted({r.anchor.tag for r in rows}):
        panels[tag] = [r for r in rows if r.anchor.tag != tag]
    return panels


def report(rows):
    print('removed | dates | n | away | sound | current | earlier | date loss | verdict')
    for key, subset in drop(rows).items():
        effects = contrast.paired(subset)
        print(key, len(effects), *contrast.totals(subset, 'speed'),
              mean(effects.values()), evaluate(subset))


if __name__ == '__main__':
    from votes import paths, panel
    data = Path(sys.argv[1])
    report(paths(data, panel.inventory(data))[0][0])
