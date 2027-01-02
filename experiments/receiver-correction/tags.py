"""Rebuild cross-tag timing links before opening the audio."""
from collections import Counter
from itertools import product, pairwise
from statistics import median

import xlrd

from recordings import TAGS, flac


def sheet(path):
    table = xlrd.open_workbook(str(path)).sheet_by_index(0)
    calls = {}
    for i in range(1, table.nrows):
        count, role, _, _, *fields = table.row_values(i)
        times = tuple(round(v * 60000) for v in fields if v != '')
        if count == len(times) and role in (0, 1) and all(a < b for a, b in pairwise(times)):
            calls[i + 1] = times
    return calls, table.nrows - 1


def links(calls):
    degrees = Counter()
    matches = []
    left, right = [[(tag, r) for tag in calls if tag[0] == side for r in calls[tag]]
                   for side in 'ab']
    for (a, i), (b, j) in product(left, right):
        x, y = calls[a][i], calls[b][j]
        if len(x) != len(y) or len(x) < 4:
            continue
        delays = [v - u for u, v in zip(x, y)]
        if all(abs(q - p) <= 120 for p, q in pairwise(delays)):
            matches.append((a, i, b, j, delays[0]))
            degrees.update(((a, i), (b, j)))
    for a, b in product(('a15', 'a16'), ('b19', 'b21')):
        rows = [(i, j, t) for u, i, v, j, t in matches if u == a and v == b]
        unique = [(i, j, t) for i, j, t in rows if degrees[a, i] == degrees[b, j] == 1]
        kept = []
        if len(unique) >= 4:
            for i, j, t in unique:
                if abs(t - median(s for k, _, s in unique if k != i)) <= 900:
                    kept.append((i, j))
        yield a, b, len(rows), len(unique), kept


def dominica(folder, log):
    calls, marks = {}, {}
    for tag, stem in TAGS.items():
        calls[tag], n = sheet(folder / (stem + '.xls'))
        marks[tag] = sorted(t for row in calls[tag].values() for t in row)
        log(tag, 'rows/valid/marks', n, len(calls[tag]), len(marks[tag]))
    for a, b, n, u, kept in links(calls):
        log(a, b, 'links/unique/aligned', n, u, len(kept))
        if (a, b) not in [('a15', 'b19'), ('a16', 'b21')]:
            continue
        sound = tuple(flac(folder / (TAGS[k] + '.flac')) for k in (a, b))
        series = [(a, f'{i}/{j}', [(x, y, i) for x, y in zip(calls[a][i], calls[b][j])])
                  for i, j in kept]
        yield a + '-' + b, 60, sound, (marks[a], marks[b]), series
