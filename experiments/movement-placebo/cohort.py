"""Deployment masks and buzz starts for the movement comparison. See plan.md."""
from pathlib import Path
import hashlib
from itertools import combinations
import sys
import warnings

import numpy as np
import pandas as pd
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'buzz-key'))
from sources import ARCHIVE, OLD, NEW, archive, check

M = 60000
BLOCK = tuple(tuple('sw' + s for s in row.split()) for row in
              ('05_199a 05_199b 05_199c', '17_182a 17_182b', '17_186a 17_186b',
               '19_241a 19_241b', '19_244a 19_245a', '19_254a 19_255b 19_255c',
               '19_259a 19_259b'))
YEAR = np.array([2005, 2017, 2017, 2019, 2019, 2019, 2019])


def inputs(folder):
    with (folder / OLD).open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != (
                '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'):
            raise ValueError(OLD)
    check(folder / NEW, NEW)
    check(folder / ARCHIVE, ARCHIVE)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Missing constructor for R class "POSIX')
        a = rdata.read_rda(folder / OLD)['mtab'].rename(columns={
            'Start_UTC': 'utc', 'nBUZZ': 'flag', 'Tag_ID': 'tag'})
        bundle = rdata.read_rda(folder / NEW)
    b = bundle['mtab'].rename(columns={'datetime': 'utc', 'ind': 'tag', 'BUZZ_pres': 'flag'})
    a['ok'] = a.Session == 'Baseline'
    b['ok'] = np.asarray(bundle['fitBool_baseline'], bool)
    events, _ = archive(folder / ARCHIVE, all_years=True)
    assert (len(a), len(b), len(events)) == (26165, 17710, 53567)
    return a, b, events[events.label == 'BUZZ']


def millis(v):
    x = np.asarray(v, float)
    assert np.isfinite(x).all()
    return np.rint(x * 1000).astype(np.int64)


class Track:
    def __init__(self, ticks, depth, quality, starts):
        self.t, self.z, self.valid = ticks, depth, quality & np.isfinite(depth)
        self.starts = np.sort(starts)
        assert np.all(np.diff(ticks) >= M)

    def buzz(self, ticks):
        return (np.searchsorted(self.starts, ticks + M) > np.searchsorted(self.starts, ticks))


def read(folder):
    a, b, events = inputs(folder)
    tracks = {}
    for block in BLOCK:
        for name in block:
            data = b if name.startswith('sw19') else a
            g = data[data.tag == name].sort_values('utc')
            e = events[events.Deploy == name]
            flag = g.flag.to_numpy(float)
            track = Track(millis(g.utc), g.depth_first.to_numpy(float),
                          np.asarray(g.ok, bool) & np.isfinite(flag), millis(e.GMTtime))
            diff = (track.buzz(track.t) != (flag > 0)) & np.isfinite(flag)
            assert not flag[diff].any()
            assert diff.sum() == {'sw19_244a': 140, 'sw19_255b': 117}.get(name, 0)
            tracks[name] = track
            print(name, 'bins / valid / repaired / valid repairs', len(g), track.valid.sum(),
                  diff.sum(), (diff & track.valid).sum())
    return tracks


def covers(track, t):
    """Cover every millisecond of each requested interval, even off grid."""
    j = np.searchsorted(track.t, t, side='right') - 1
    left = j.clip(min=0)
    right = (left + 1).clip(max=len(track.t)-1)
    exact = track.t[left] == t
    bridge = ((track.t[right] == track.t[left] + M) &
              (t < track.t[right]) & track.valid[right])
    return (j >= 0) & track.valid[left] & (exact | bridge)


def screen(a, b):
    t = b.t[2:-1]
    mask = np.logical_and.reduce([b.valid[j:j+len(t)] &
                                  (b.t[j:j+len(t)] == t + (j-2)*M) for j in range(4)])
    paired = mask & covers(a, t - M)
    full = paired & covers(a, t + M)
    return full, (len(t), int(mask.sum()), int(paired.sum()), int(full.sum()))


def state(z, old, own):
    level = (z >= 100).astype(int) + (z >= 500).astype(int)
    velocity = np.where(z - old <= -10, 0, np.where(z - old >= 10, 2, 1))
    return (3 * level + velocity) * 2 + own.astype(int)


def rows(a, b):
    full, counts = screen(a, b)
    t = b.t[2:-1][full]
    z2, z1, z, znext = (b.z[j:j+len(full)][full] for j in range(4))
    return pd.DataFrame(dict(t=t, rise=z-znext,
                             now=state(z, z1, b.buzz(t - M)),
                             prior=state(z1, z2, b.buzz(t - 2*M)),
                             written=state(z1, z2, b.buzz(t - 2*M) | b.buzz(t - M)),
                             past=a.buzz(t - M).astype(int),
                             lead=a.buzz(t + M).astype(int))), counts


def build(tracks):
    parts = []
    print('block A B candidate B-supported past-supported both-supported')
    for group, names in enumerate(BLOCK):
        for choice, (a, b) in enumerate(combinations(names, 2)):
            for direction, (u, v) in enumerate(((a, b), (b, a))):
                data, counts = rows(tracks[u], tracks[v])
                print(group, u, v, *counts)
                assert len(data) > 0
                parts.append(data.assign(block=group, choice=choice,
                                         direction=direction, recipient=v))
    return pd.concat(parts, ignore_index=True)


def select(d, first=0, sixth=0):
    choice = np.zeros(7, dtype=int)
    choice[[0, 5]] = first, sixth
    panel = d[d.choice == choice[d.block.to_numpy()]].copy()
    assert not panel.duplicated(['recipient', 't']).any()
    assert panel.groupby(['block', 'direction']).ngroups == 14
    return panel.reset_index(drop=True)
