"""Preserve original track blocks even when a click later fails QC."""
import csv
from collections import defaultdict

from recordings import FILES, columns


def group(rows):
    groups = defaultdict(list)
    marks = []
    for row in rows:
        t = round(float(row['T_H0']) * 256000)
        marks.append(t)
        if row['is_focal'] != '1' or row['scene_id'] not in ('scene3', 'scene4', 'scene8', 'scene9'):
            continue
        track = float(row['track'] or 0)
        if track > 0:
            groups[row['scene_id'], track].append((t, t, int(row['index'])))
    series = []
    for (scene, track), values in sorted(groups.items()):
        ordered = sorted(values)
        for start in range(0, len(ordered), 5):
            block = ordered[start:start + 5]
            series.append((scene, f'{track:g}/{start // 5 + 1}', block))
    return sorted(marks), series


def mauritius(folder, log):
    for stem in FILES:
        prefix = '20230504_' + stem
        with (folder / (prefix + '_validated_clicks.csv')).open(newline='') as f:
            marks, series = group(csv.DictReader(f))
        log(stem, 'all/selected/blocks', len(marks), sum(len(s) for _, _, s in series), len(series))
        audio = columns(folder / (prefix + 'UTC_V12.wav'))
        yield stem, 256, audio, (marks, marks), series
