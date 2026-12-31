"""Test whether dialogue line 3514 vetoes another opening. See link-plan.md."""
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from link_bound import S01, openings, rows


def marks(row, count):
    t = Decimal(row['TsTo'])
    yield t
    for j in range(1, count):
        t += Decimal(row[f'ICI{j}'])
        yield t


def check(path):
    source = rows(path, S01)
    index = 3514 - 2
    disputed = source[index]
    if disputed['REC'][2:6] != '119b' or int(disputed['nClicks']) != 6:
        raise ValueError('Check the S01 line locator')
    # Preserve line numbers and the original source. Limit both passes to 119b.
    tag_rows = [r if r['REC'][2:6] == '119b' else {'REC': ''} for r in source]
    full, old = openings(tag_rows)
    tag_rows[index] = dict(disputed, nClicks='5')
    short, new = openings(tag_rows)
    changed = sorted(k for k in full.keys() | short.keys() if full.get(k) != short.get(k))
    print('119b openings, contested, six-click reading', len(full), len(old))
    print('119b openings, contested, five-click reading', len(short), len(new))
    print('Changed opening records', changed, 'changed vetoes', sorted(old ^ new))

    # Direct decimal scan of the original CSV fields, without the sorted scan.
    extra = list(marks(disputed, 6))[-1]
    distances = {}
    for line, row in enumerate(source, 2):
        if line == 3514 or row['REC'][2:6] != '119b' or int(row['nClicks']) < 5:
            continue
        times = list(marks(row, 5))
        if all(x < y for x, y in zip(times, times[1:])):
            distances[line] = min(abs(extra - t) for t in times)
    if set(distances) != set(full) - {3514}:
        raise ValueError('Candidate set disagreement')
    hits = sorted(k for k, gap in distances.items() if gap < Decimal('0.002'))
    print('Other openings', len(distances), 'nearest gap in seconds', min(distances.values()))
    print('Other openings within strict 2 ms', hits)
    if changed or old != new or hits:
        raise ValueError('Review affected rows before carrying over the timing bounds')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
