"""Rebuild links, tracks and scores. Share the manifest and audio decoders."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocks
import direct
import picks
import recordings
import rotations
import tags
from transfer import encode


def tag_pairs(root):
    calls, clocks = {}, {}
    for code, name in recordings.TAGS.items():
        tab = xlrd.open_workbook(str(root / (name + '.xls'))).sheet_by_index(0)
        clocks[code] = []
        for i in range(1, tab.nrows):
            r = tab.row_values(i)
            samples = np.rint(np.array([t for t in r[4:] if t != '']) * 60000).astype(int)
            if r[1] in (0, 1) and len(samples) == r[0] and np.all(np.diff(samples) > 0):
                calls[code, i + 1] = samples
                clocks[code].extend(samples)
    neighbours = {}
    for key, times in calls.items():
        neighbours[key] = [k for k, s in calls.items() if k[0][0] != key[0][0]
                           and len(s) == len(times) >= 4
                           and np.max(abs(np.diff(times) - np.diff(s))) <= 120]
    for a, b in [('a15', 'b19'), ('a16', 'b21')]:
        unique = [(k, ns[0]) for k, ns in neighbours.items()
                  if k[0] == a and len(ns) == 1 and ns[0][0] == b and neighbours[ns[0]] == [k]]
        offsets = [calls[j][0] - calls[i][0] for i, j in unique]
        rows = []
        for k, (i, j) in enumerate(unique):
            if len(unique) >= 4 and abs(offsets[k] - np.median(np.delete(offsets, k))) <= 900:
                rows.append((a, f'{i[1]}/{j[1]}', [(x, y, i[1]) for x, y in zip(calls[i], calls[j])]))
        yield (clocks[a], clocks[b]), rows


def track_pairs(folder):
    for wav in recordings.FILES:
        with (folder / f'20230504_{wav}_validated_clicks.csv').open() as f:
            table = list(csv.reader(f))[1:]
        marks = [int(np.rint(float(t[3]) * 256000)) for t in table]
        grouped = {}
        for t, r in sorted(zip(marks, table), key=lambda x: (x[0], int(x[1][0]))):
            if r[6] == '1' and r[2] in {'scene3', 'scene4', 'scene8', 'scene9'} and float(r[8] or 0) > 0:
                grouped.setdefault((r[2], float(r[8])), []).append((t, t, int(r[0])))
        rows = []
        for (scene, track), times in sorted(grouped.items()):
            for j, t in enumerate(times):
                if j % 5 == 0:
                    rows.append((scene, f'{track:g}/{1 + j // 5}', []))
                rows[-1][2].append(t)
        yield (marks, marks), rows


def check(panel, rebuilt):
    name, ms, audio, _, series = panel
    clocks, second = rebuilt
    assert series == second
    _, _, observed, cuts = picks.screen(panel)
    statuses = Counter()
    verified = []
    for scene, key, triples in second:
        eligible = []
        for j, (x, y, index) in enumerate(triples, 1):
            status, point = direct.read(audio, clocks, x, y, ms)
            statuses[status] += 1
            if point:
                eligible.append(((x, index), j, *point))
        verified.append((scene, key, eligible))
    assert observed == statuses
    for strict in ([False] if ms == 60 else [False, True]):
        checked = []
        for scene, key, good in verified:
            use = [v for v in good if not strict or v[3] <= 128]
            if len(use) >= 2:
                checked.append((use[0][0], scene, key, tuple(v[1] for v in use),
                                np.stack([v[2] for v in use])))
        chosen = encode(ms, cuts, strict)[0]
        independent = []
        for (order, scene, key, pos, d), ref in zip(sorted(checked), chosen, strict=True):
            assert (order, scene, key, pos) == (ref.order, ref.scene, ref.key, ref.positions)
            np.testing.assert_allclose(d, ref.d, atol=1e-7, rtol=0)
            independent.append(d)
        stats = rotations.estimates(chosen)
        direct.verify_gain(independent, stats)
        if ms == 60:
            n, m, primary, short = {'a15-b19': (7, 33, -.069, 2.133),
                                    'a16-b21': (12, 32, 4.039, 3.743)}[name]
            assert len(second) == (9 if n == 7 else 13)
            assert stats['n'] == n and stats['later'] == m
            np.testing.assert_allclose(stats['medians'][:, 2], [primary, short], atol=.001, rtol=0)
        print(name, 'strict' if strict else 'primary', 'series', len(chosen),
              'later', sum(len(r) - 1 for r in independent), 'verified')


if __name__ == '__main__':
    s04, s130 = recordings.checked(*sys.argv[1:])
    for panels, second in [(tags.dominica(s04, lambda *x: None), tag_pairs(s04)),
                           (blocks.mauritius(s130, lambda *x: None), track_pairs(s130))]:
        for view, check_set in zip(panels, second, strict=True):
            check(view, check_set)
